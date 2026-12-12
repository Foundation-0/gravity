/* Standalone integer verifier. Read the certificate stream from standard input.
 * Positive fixed-point operations round down/up according to the last argument.
 * Input ranges are checked before products. No floating point or libm. */
#include <stdio.h>
#include <stdlib.h>

typedef __int128 I;
static const I D = 100000000000000000LL, G = 1000000000, A = 100000000;
static const I pi_lo = 314159265358978000LL, pi_hi = 314159265358981000LL;
static const I norm_lo = 250662827463090000LL, norm_hi = 250662827463110000LL;

static void require(int ok, const char *reason) {
    if (!ok) {
        fprintf(stderr, "FAIL %s\n", reason);
        exit(1);
    }
}

static void tag(int ch) {
    require(getchar() == ch && getchar() == ' ', "record");
}

static I read_int(I max, int last) {
    I n = 0;
    int c = getchar();
    require(c >= '0' && c <= '9', "integer");
    do {
        n = 10*n + c-'0';
        require(n <= max, "range");
        c = getchar();
    } while (c >= '0' && c <= '9');
    require(c == (last ? '\n' : ' '), "delimiter");
    return n;
}

static I divr(I n, I d, int up) {
    require(n >= 0 && d > 0, "domain");
    return (n + (up ? d-1 : 0))/d;
}

/* Machin's identity, then bound the Gaussian normalizer by squaring. */
static I atan_inv(int n, int up) {
    I lo = D, hi = D, sum = 0;
    for (int i = 0; i <= 23+up; ++i) {
        int pos = !(i%2);
        I t = divr(pos == up ? hi : lo, n*(2*i+1), pos == up);
        sum += pos ? t : -t;
        lo /= n*n;
        hi = divr(hi,n*n,1);
    }
    return sum;
}

static I sine(int deg, int up) {
    I x = divr(deg*(up ? pi_hi : pi_lo), 180, up), sum = 0;
    I lo = x, hi = x;
    for (int i = 0; i <= 13+up; ++i) {
        sum += i%2 ? -(up ? lo : hi) : (up ? hi : lo);
        I d = D*(2*i+2)*(2*i+3);
        lo = lo*x/D*x/d;
        hi = divr(divr(hi*x,D,1)*x,d,1);
    }
    return sum;
}

static I calibration(int inc, int off, int tenths, int up) {
    I r = divr(sine(inc+off,up)*D, sine(inc,!up), up);
    return divr(r*r*tenths, 10*D, up);
}

/* Integral of exp(-t^2/2) from 0 to z/G, using signed Taylor remainders. */
static I cdf(I z, int up) {
    require(z >= 0 && z <= 3*G, "cdf argument");
    I lo = z*(D/G), hi = lo, sum = 0;
    for (int i = 0; i <= 39+up; ++i) {
        int pos = !(i%2);
        I t = divr(pos == up ? hi : lo, 2*i+1, pos == up);
        sum += pos ? t : -t;
        lo = lo*z*z/(2*(i+1)*G*G);
        hi = divr(hi*z*z, 2*(i+1)*G*G, 1);
    }
    return D/2 + divr(sum*D, up ? norm_lo : norm_hi, up);
}

static void quantile(I z, int n) {
    require(z > G && (D-cdf(z,0))*n < D && (D-cdf(z-1,1))*n > D, "quantiles");
}

/* Powers with a separate binary exponent avoid underflow for u^97. */
typedef struct { I m; int e; } power;

static power raise_to(I x, int n, int up) {
    require(x > 0 && x < D, "power base");
    int shift = 0;
    while (x < D) { x *= 2; --shift; }
    power p = {D, 0};
    while (n--) {
        p.m = divr(p.m*x, D, up);
        p.e += shift;
        while (p.m >= 2*D) { p.m = divr(p.m, 2, up); ++p.e; }
    }
    return p;
}

static int less(power a, power b) {
    return a.e == b.e ? a.m < b.m : a.e < b.e;
}

static I exponential(I u, int up) {
    I lo = D, hi = D, sum = 0;
    for (int i = 0; i <= 15+up; ++i) {
        sum += i%2 ? -(up ? lo : hi) : (up ? hi : lo);
        lo = lo*u/(D*(i+1));
        hi = divr(hi*u, D*(i+1), 1);
    }
    return divr(sum, 10, up);
}

/* Independent fixed catalogue inputs, all in hundredths. a_i = w_i/den. */
typedef struct { I r, gas, disk, bulge, w; } ring;
static const ring ngc[] = {{1865,3165,4042,0,28891350592000},
                           {2608,2526,3382,0,-86252705910925},
                           {3024,3745,3133,0,53164991661075}};
static const ring ugc[] = {{273,779,1230,0,-300}, {819,3362,1475,0,100}};

static I baryon(ring t, int wide, int upper) {
    int gas = wide ? 15 : 5, star = wide ? 40 : 10, s = upper ? 1 : -1;
    return t.gas*t.gas*(100+s*gas) + t.disk*t.disk*(50+s*star/2)
           + t.bulge*t.bulge*(70+s*star*7/10);
}

/* b/(10000*t.r*scale) is the acceleration, u/10^15 the power floor. */
static void power_cell(ring t, int j, I b, int scale, I u) {
    I den = t.r*(j ? 1179 : 1253)*3085677581491367LL;
    I num = b*100000000000LL*(D/scale);
    if (j) {
        /* floor(10^30 b/a0), splitting off the quotient before scaling. */
        I unit = D/10000;
        I z = (num/den)*unit + (num%den)*unit/den;
        require(u*u <= z && z < (u+1)*(u+1), "branch");
    } else {
        require(less(raise_to(u*100,97,1), raise_to(num/den,47,0)) &&
                less(raise_to(divr(num,den,1),47,1), raise_to((u+1)*100,97,0)), "branch");
    }
}

static void speed(ring t, int wide, int j, I sm, I u, I v) {
    I b = baryon(t, wide, t.w < 0);
    power_cell(t,j,b,1,u);
    I low = D/10-exponential(u*100,1), high = D/10-exponential(u*100+100,0);
    I target = sm*b*(D/10);
    I f = v-(t.w < 0);
    require(f > 0 && f*f*high <= target && (f+1)*(f+1)*low >= target, "speed");
}

static I residual(const ring *r, int k, I den, I u, const I *v, I t) {
    I p = -den*u*G;
    for (int i = 0; i < k; ++i) {
        I z = v[i] + (r[i].w < 0 ? t : -t);
        if (z > 0) p += r[i].w*z*z;
    }
    return p;
}

typedef struct { I v[2], u, m; } witness;

static void design(int id, witness *saved) {
    tag('T');
    int k = id ? 2 : 3, inc = id ? 57 : 67, off = id == 2 ? 5 : 3;
    const ring *r = id ? ugc : ngc;
    I den = id ? 819 : 2249470570156924LL;
    require(read_int(2,0) == id, "case");
    I sm = read_int(2000000000000LL,0), sp = read_int(2000000000000LL,0);
    for (int up = 0; up <= 1; ++up)
        require(sm == calibration(inc,-off,9,up)/100000 &&
                sp == divr(calibration(inc,off,11,up),100000,1), "calibration");
    I u = read_int(200*G,0), sum = 0;
    for (int i = 0; i < k; ++i)
        sum += r[i].w*baryon(r[i],id==2,r[i].w>0);
    require(u > 0 && u == divr(sp*sum,den*G,1), "ceiling");
    I q = read_int(3*G,0), q90 = read_int(3*G,0);
    quantile(q,160*k);
    quantile(q90,20*k);
    I table[6];
    for (int i = 0; i < 6; ++i) table[i] = read_int(50000,i==5);
    I m = 5*G;
    for (int j = 0; j < 2; ++j) {
        tag('B');
        require(read_int(1,0) == j, "branch");
        I powers[3], v[3];
        for (int i = 0; i < k; ++i) powers[i] = read_int(300000000000000LL,0);
        for (int i = 0; i < k; ++i) {
            v[i] = read_int(150*G,0);
            speed(r[i],id==2,j,sm,powers[i],v[i]);
        }
        I t = read_int(4*G,1);
        require(t > 0 && residual(r,k,den,u,v,t) > 0 &&
                residual(r,k,den,u,v,t+1) <= 0, "separation");
        if (t < m) m = t;
        if (id == 1 && j == 1) *saved = (witness){{v[0],v[1]},u,m};
    }
    I bias = id == 0 ? 5 : id == 1 ? 50 : 0;
    I noise = id == 0 ? 8 : id == 1 ? 45 : 0;
    I e = bias*G + noise*q;
    I halo = divr(e*100,G,1), law = (100*m-e)*100/G;
    I gap = m-halo*100000;
    if (law*100000 < gap) gap = law*100000;
    I z = noise ? (100*gap-bias*G)/noise : 0;
    I power = noise ? (D-2*k*(D-cdf(z,0)))*10000/D : 10000;
    require(table[0] == m/100000 && table[1] == m*10000/(q+q90) &&
            table[2] == m/200000 && table[3] == halo && table[4] == law &&
            table[5] == power, "outward bounds");
}

static void counterexample(witness w) {
    tag('X');
    I v[2];
    for (int i = 0; i < 2; ++i) v[i] = read_int(100*G,0);
    I bias = read_int(2*G,0), old = read_int(4*G,1);
    require(v[0] == 34405727200LL && v[1] == 72231917900LL &&
            bias == 1626995000 && old == 3254000000LL, "example");
    for (int i = 0; i < 2; ++i)
        require(v[i]-w.v[i]+2 < bias && w.v[i]-v[i]+2 < bias, "true corner");
    require(residual(ugc,2,819,w.u,v,old-bias) < 0 &&
            residual(ugc,2,819,w.u,v,w.m-bias) > 0 &&
            residual(ugc,2,819,w.u,v,bias) < 0, "retention");
}

/* X = r^3. Separate positive scalings of X and Y preserve every sign.
 * X < 3e10 and |Y| < 1e15, including the directed endpoint checks. */
static I cube(I r) { return r*r*r; }

static I probe(I a, I b, I u, I v, I w) {
    I d12 = 4*a*(v-u), d23 = 4*b*(w-v), d13 = 4*(a+b)*(w-u);
    I delta = a*d13 - (a+b)*d12 - b*d13 + (a+b)*d23;
    I defect = b*u-(a+b)*v+a*w;
    require(a > 0 && b > 0 && delta == 4*(a+b)*defect, "balanced probe");
    return defect;
}

static void shell(const I *x, const I *lo, const I *hi, int k, const char *label) {
    for (int i = 1; i <= k; ++i) {
        require(lo[i] >= hi[i-1] && hi[i] >= lo[i], label);
        if (i >= 2)
            require(probe(x[i-1]-x[i-2],x[i]-x[i-1],hi[i-2],lo[i-1],hi[i]) <= 0, label);
    }
}

/* Prefix and chord obstructions for a box of ordinates. */
static void repair(const I *x) {
    tag('E');
    I lo[4] = {0}, hi[4] = {0};
    for (int j = 1; j <= 3; ++j) lo[j] = read_int(1000,0);
    for (int j = 1; j <= 3; ++j) hi[j] = read_int(1000,j==3);
    require(lo[1] == 16 && lo[2] == 25 && lo[3] == 64, "chord repair");
    for (int j = 1; j <= 3; ++j) {
        for (int i = 0; i <= j; ++i) {
            require(lo[i] <= hi[j], "chord repair");
            for (int k = j+1; i < j && k <= 3; ++k)
                require(probe(x[j]-x[i],x[k]-x[j],lo[i],hi[j],lo[k]) <= 0,
                        "chord repair");
        }
    }
}

static void stress(int id) {
    tag('S');
    require(read_int(3,0) == id, "stress identity");
    int k = id < 2 ? 3 : 2;
    const ring *r = k == 3 ? ngc : ugc;
    I sw = read_int(20*A,0), sh = read_int(20*A,0);
    for (int up = 0; up <= 1; ++up) {
        I w = k == 3 ? D : calibration(57,-5,7,up);
        I h0 = k == 3 ? D : calibration(57,5,13,up);
        require(sw == (w+G/2)/G && sh == (h0+G/2)/G, "stress calibration");
    }
    I x[4] = {0}, lo[4] = {0}, hi[4] = {0}, h[3], b[3];
    for (int i = 0; i < k; ++i) {
        I t = r[i].r;
        h[i] = read_int(600*A,0);
        require(h[i] > 0, "stress shell");
        x[i+1] = cube(t);
        lo[i+1] = t*t*(2*h[i]-1)/20000;
        hi[i+1] = divr(t*t*(2*h[i]+1),20000,1);
    }
    shell(x,lo,hi,k,"stress shell");
    if (k == 2) require(h[0] > h[1]+1 && hi[1] < lo[2], "cusp ratio");
    int scale = k == 3 ? 8 : 1;
    I bw[3], exp_lo[3], exp_hi[3];
    for (int i = 0; i < k; ++i) {
        I l = baryon(r[i],1,0), u = baryon(r[i],1,1);
        bw[i] = k == 3 ? 8*l+(u-l)*(i==1 ? 7 : 1) : (i ? l : u);
        I bh = k == 3 ? bw[i] : (i ? u : l);
        I den = 10000*scale*r[i].r;
        b[i] = read_int(200*A,0);
        require(2*bh*A > (2*b[i]-1)*den && 2*bh*A < (2*b[i]+1)*den, "stress map");
    }
    for (int i = 0; i < k; ++i) {
        I u = read_int(300000000000000LL,0);
        power_cell(r[i],id%2,bw[i],scale,u);
        exp_lo[i] = exponential(u*100+100,0);
        exp_hi[i] = exponential(u*100,1);
    }
    for (int i = 0; i < k; ++i) {
        I v = read_int(150*A,i==k-1), t = r[i].r;
        I factor = bw[i]*(2*D*10/scale);
        require(v > 0 && (2*sw-1)*factor < (2*v+1)*(2*v+1)*(D/10-exp_lo[i]) &&
                (2*sw+1)*factor > (2*v-1)*(2*v-1)*(D/10-exp_hi[i]) &&
                (2*sh-1)*t*(b[i]+h[i]-1) < 50*(2*v+1)*(2*v+1) &&
                (2*sh+1)*t*(b[i]+h[i]+1) > 50*(2*v-1)*(2*v-1), "stress speed");
    }
}

static void gas(int id) {
    tag('G');
    require(read_int(23,0) == id, "gas identity");
    I a = read_int(2*A,0), b = read_int(A,0), e = read_int(A,1);
    require(a > A && b > 0 && b < A, "gas ordering");
    require(20*(a-b-1) > a+b && 2*A*(a-b-1) < (2*e+1)*(a+b) &&
            2*A*(a-b+1) > (2*e-1)*(a+b), "gas mismatch");
    I x[3], y[3], z[3] = {2*A-1,2*a+1,2*b-1};
    for (int i = 0; i < 3; ++i) {
        ring t = ngc[i];
        x[i] = cube(t.r);
        y[i] = divr(t.r*t.gas*t.gas*z[i],A,i==1);
    }
    require(probe(x[1]-x[0],x[2]-x[1],y[0],y[1],y[2]) > 0, "gas chord");
}

int main(void) {
    require(16*atan_inv(5,0)-4*atan_inv(239,1) > pi_lo &&
            16*atan_inv(5,1)-4*atan_inv(239,0) < pi_hi &&
            norm_lo*norm_lo < 2*D*pi_lo && norm_hi*norm_hi > 2*D*pi_hi, "pi");
    /* Derive the speed weights from the ring coordinates. */
    I a = cube(ngc[1].r)-cube(ngc[0].r), b = cube(ngc[2].r)-cube(ngc[1].r);
    I scale = (a+b)*ngc[1].r*ngc[1].r;
    const I q[] = {b,-a-b,a};
    for (int i = 0; i < 3; ++i)
        require(ngc[i].w*scale == 2249470570156924LL*q[i]*ngc[i].r*100, "chord weights");
    require(ugc[0].w*ugc[0].r == -81900 && ugc[1].w*ugc[1].r == 81900, "pair weights");
    witness w = {0};
    for (int i = 0; i < 3; ++i) design(i,&w);
    counterexample(w);
    tag('P');
    I x[] = {0,1,8,27}, y[4] = {0};
    for (int i = 1; i <= 3; ++i) y[i] = read_int(1000,i==3);
    shell(x,y,y,3,"shell");
    repair(x);
    for (int i = 0; i < 4; ++i) stress(i);
    for (int i = 0; i < 24; ++i) gas(i);
    require(getchar() == EOF && !ferror(stdin), "trailing data");
    puts("PASS C bounds, false-rejection regression, balanced shells, 4 overlaps, 24 gas shapes");
    return 0;
}
