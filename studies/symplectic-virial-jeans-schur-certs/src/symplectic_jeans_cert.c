#define _POSIX_C_SOURCE 200809L
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef __int128 Z;
typedef struct { Z x, y; } Pair;
typedef struct { Z a, b, c, d; } Matrix;

static void require(bool ok, const char *what) {
    if (!ok) {
        fprintf(stderr, "failed: %s\n", what);
        exit(EXIT_FAILURE);
    }
}

static Z add(Z x, Z y) {
    Z v;
    require(!__builtin_add_overflow(x, y, &v), "addition overflow");
    return v;
}

static Z sub(Z x, Z y) {
    Z v;
    require(!__builtin_sub_overflow(x, y, &v), "subtraction overflow");
    return v;
}

static Z mul(Z x, Z y) {
    Z v;
    require(!__builtin_mul_overflow(x, y, &v), "product overflow");
    return v;
}

static Z sq(Z x) { return mul(x, x); }

static Pair fraction(Z x, Z y) {
    require(y > 0, "denominator");
    Z a = x < 0 ? sub(0, x) : x, b = y;
    while (b) {
        Z r = a % b;
        a = b;
        b = r;
    }
    return (Pair){x/a, y/a};
}

static void number(Z x) {
    char digits[40];
    unsigned n = 0;
    if (x < 0) putchar('-');
    do {
        int digit = (int)(x % 10);
        digits[n++] = (char)('0' + abs(digit));
        x /= 10;
    } while (x);
    while (n) putchar(digits[--n]);
}

static void array(const Z *xs, unsigned n) {
    putchar('[');
    for (unsigned i = 0; i < n; ++i) {
        if (i) putchar(',');
        number(xs[i]);
    }
    putchar(']');
}

static void pair(Pair f) { array((Z[]){f.x, f.y}, 2); }

/* Expand by the first remaining row, with alternating column signs. */
static Z laplace(const Z *d, const Z *a, unsigned rows, unsigned cols) {
    if (!rows) return 1;
    unsigned i = 0;
    while (!(rows & (1u << i))) ++i;
    Z sum = 0;
    bool minus = false;
    for (unsigned j = 0; j < 4; ++j) {
        if (!(cols & (1u << j))) continue;
        Z entry = sub(i == j ? d[i] : 0, a[j]);
        Z minor = laplace(d, a, rows ^ (1u << i), cols ^ (1u << j));
        Z term = mul(entry, minor);
        sum = minus ? sub(sum, term) : add(sum, term);
        minus = !minus;
    }
    return sum;
}

static Z jeans(unsigned m, Z k, const Z *c, const Z *a, bool emit) {
    require(k > 0 && m >= 2 && m <= 4, "wave");
    Z d[4], minors[15], p = 1, b = 0;
    unsigned full = (1u << m)-1;
    for (unsigned i = 0; i < m; ++i) {
        require(c[i] > 0 && a[i] >= 0, "fluid");
        d[i] = mul(k, c[i]);
        Z next = add(mul(b, d[i]), mul(p, a[i]));
        require((next > mul(b, d[i])) == (a[i] > 0), "threshold increment");
        p = mul(p, d[i]);
        b = next;
    }
    for (unsigned mask = 1; mask <= full; ++mask) {
        Z product = 1;
        for (unsigned i = 0; i < m; ++i)
            if (mask & (1u << i)) product = mul(product, d[i]);
        Z det = product;
        for (unsigned i = 0; i < m; ++i)
            if (mask & (1u << i)) det = sub(det, mul(a[i], product/d[i]));
        minors[mask-1] = laplace(d, a, mask, mask);
        require(minors[mask-1] == det, "principal determinant");
    }
    Z margin = sub(p, b);
    require(minors[full-1] == margin, "Schur determinant");
    Pair witness = fraction(mul(b, margin), sq(p));
    require((witness.x < 0) == (margin < 0), "witness sign");
    /* x_i = (i+1)u_i/d_i. T, L, R are scaled by the common p. */
    Z t = 0, l = 0, residual = 0, z = -3;
    for (unsigned i = 0; i < m; ++i) {
        Z weight = mul(a[i], p/d[i]), r = i+1;
        t = add(t, mul(weight, sq(r)));
        l = add(l, mul(weight, r));
        residual = add(residual, mul(weight, sq(sub(r, z))));
    }
    Z form = sub(mul(p, t), sq(l));
    require(add(form, sq(sub(mul(p, z), l))) ==
            mul(p, add(residual, mul(margin, sq(z)))), "border");
    if (emit) {
        printf("    {\"k2\":"); number(k);
        printf(",\"c2\":"); array(c, m);
        printf(",\"a\":"); array(a, m);
        printf(",\"minors\":"); array(minors, full);
        printf(",\"threshold\":"); pair(fraction(mul(k, b), p));
        printf(",\"margin\":"); pair(fraction(margin, p));
        printf(",\"witness\":"); pair(witness);
        printf(",\"inertia\":"); array((Z[]){m-(margin <= 0), margin == 0, margin < 0}, 3);
        putchar('}');
    }
    return margin;
}

static Matrix mm(Matrix x, Matrix y) {
    return (Matrix){
        add(mul(x.a, y.a), mul(x.b, y.c)), add(mul(x.a, y.b), mul(x.b, y.d)),
        add(mul(x.c, y.a), mul(x.d, y.c)), add(mul(x.c, y.b), mul(x.d, y.d))
    };
}

static bool equal(Matrix x, Matrix y) {
    return x.a == y.a && x.b == y.b && x.c == y.c && x.d == y.d;
}

static Z det(Matrix m) { return sub(mul(m.a, m.d), mul(m.b, m.c)); }

static void canonical(Matrix m, Z n, Z k, Z b) {
    Z f = sq(n);
    require(n > 0 && det(m) == f, "area");
    Matrix tr = {m.a, m.c, m.b, m.d};
    Matrix j = {0, 1, -1, 0}, g = {k, 0, 0, b};
    require(equal(mm(mm(tr, j), m), (Matrix){0, f, sub(0, f), 0}), "symplectic");
    require(equal(mm(mm(tr, g), m), (Matrix){mul(f, k), 0, 0, mul(f, b)}), "energy");
}

static void matrix(Matrix m, Z n) {
    array((Z[]){m.a, m.b, m.c, m.d, n}, 5);
}

static void maps(Z h, Z w) {
    Z z = mul(sq(h), w), hw = mul(h, w), n = add(4, z);
    Matrix kick = {2, 0, sub(0, hw), 2}, drift = {1, h, 0, 1};
    Matrix sv = mm(mm(kick, drift), kick);
    Z k = mul(w, sub(4, z));
    canonical(sv, 4, k, 4);
    Matrix plus = {2, h, sub(0, hw), 2}, minus = {2, sub(0, h), hw, 2};
    Matrix cay = mm(plus, plus);
    require(equal(mm(minus, cay), mm((Matrix){n, 0, 0, n}, plus)), "midpoint");
    canonical(cay, n, w, 1);
    Z area = det((Matrix){1, h, sub(0, hw), 1});
    require(area == add(1, z) && (area > 1) == (hw != 0), "Euler");
    printf("    {\"h\":"); number(h);
    printf(",\"w\":"); number(w);
    printf(",\"verlet\":"); matrix(sv, 4);
    printf(",\"cayley\":"); matrix(cay, n);
    printf(",\"euler\":"); number(area);
    printf(",\"shadow\":"); array((Z[]){k, 4}, 2);
    putchar('}');
}

static void virial(Z t, Z u) {
    Z e = add(t, u), i = mul(2, add(t, e));
    require(i == add(mul(4, t), mul(2, u)), "Lagrange-Jacobi");
    require((i == 0) == (e == sub(0, t)), "stationary");
    if (e == 0 && t > 0) require(i == mul(2, t) && i > 0, "zero energy");
    printf("    {\"t\":"); number(t);
    printf(",\"u\":"); number(u);
    printf(",\"energy\":"); number(e);
    printf(",\"acceleration\":"); number(i);
    putchar('}');
}

static const Z scale = (Z)1 << 54;

/* Nearest multiple of a power of two. Halfway ties go to an even index. */
static Z nearest(Z x, Z unit) {
    Z lower = mul(x/unit, unit), upper = add(lower, unit);
    Z left = sub(x, lower), right = sub(upper, x);
    return left < right || (left == right && (lower/unit)%2 == 0) ? lower : upper;
}

static void trap(Z delta) {
    Z half = scale/2;
    Z term = nearest(add(half, delta), delta < 0 ? 1 : 2);
    Z total = nearest(add(half, term), term < half ? 2 : 4);
    require(total == scale && delta != 0, "lost sign");
    printf("    {\"delta\":"); number(delta);
    printf(",\"exact\":"); pair((Pair){sub(0, delta), scale});
    printf(",\"rounded\":"); pair((Pair){sub(scale, total), scale});
    putchar('}');
}

static void certificate(void) {
    const Z c[] = {1, 4, 9, 16};
    puts("{\n  \"jeans\":[");
    for (unsigned m = 2; m <= 4; ++m) {
        for (unsigned k = m-1; k <= m+1; ++k) {
            jeans(m, k, c, c, true);
            puts(",");
        }
    }
    jeans(3, 3, (Z[]){1,2,7}, (Z[]){3,1,2}, true);
    puts(",");
    jeans(4, 5, (Z[]){2,3,5,7}, (Z[]){1,0,9,2}, true);
    puts(",");
    jeans(2, 2, (Z[]){1,3}, (Z[]){0,0}, true);
    for (int delta = -1; delta <= 1; delta += 2) {
        puts(",");
        Z margin = jeans(2, 1, (Z[]){2,scale}, (Z[]){1,add(scale/2, delta)}, true);
        require(margin == mul(-2, delta), "trap determinant");
    }
    puts("\n  ],\n  \"maps\":[");
    const int hs[] = {-3,-1,0,1,2}, ws[] = {0,1,3,7};
    for (unsigned i = 0; i < 5; ++i) {
        for (unsigned j = 0; j < 4; ++j) {
            if (i || j) puts(",");
            maps(hs[i], ws[j]);
        }
    }
    puts("\n  ],\n  \"virial\":[");
    const int ts[] = {0,1,7,29};
    for (unsigned i = 0; i < 4; ++i) {
        Z t = ts[i], us[] = {sub(mul(-3,t),1), mul(-2,t), sub(0,t), 2};
        for (unsigned j = 0; j < 4; ++j) {
            if (j && us[j] == us[j-1]) continue;
            if (i || j) puts(",");
            virial(t, us[j]);
        }
    }
    puts("\n  ],\n  \"binary64\":[");
    trap(-1);
    puts(",");
    trap(1);
    puts("\n  ]\n}");
}

static Z now(void) {
    struct timespec t;
    require(clock_gettime(CLOCK_MONOTONIC, &t) == 0, "timer");
    return add(mul(t.tv_sec, 1000000000), t.tv_nsec);
}

static void benchmark(void) {
    const unsigned count = 100000;
    const Z c[] = {1,4,9,16};
    Z checksum = 0, start = now();
    for (unsigned i = 0; i < count; ++i) {
        Z a[] = {1, 4, 9, 1+i%37};
        checksum = add(checksum, jeans(4, 1+i%9, c, a, false));
    }
    Z elapsed = sub(now(), start);
    require(elapsed > 0, "elapsed time");
    printf("%u valid four-fluid checks, ", count);
    number(mul(count, 1000000000)/elapsed);
    printf(" checks/s, checksum ");
    number(checksum);
    putchar('\n');
}

int main(int argc, char **argv) {
    if (argc == 1) certificate();
    else if (argc == 2 && strcmp(argv[1], "--bench") == 0) benchmark();
    else return EXIT_FAILURE;
    return fflush(stdout) == 0 && !ferror(stdout) ? EXIT_SUCCESS : EXIT_FAILURE;
}
