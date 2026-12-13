/* EXACT-Q. Principal-minor tests for the reduced systems in THEORY.md.
 * Every comparison below clears only factors positive on valid_box(). */
#include <gmp.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum model { AEST, FLRW, COUPLED, WAVE10, WAVE11 };
enum axis { K, Z, B, LAMBDA, DIM };
enum result {
    UNKNOWN, STABLE, GRADIENT, SUPERLUMINAL, TACHYON, MARGINAL, BINDING, GROWTH, JEANS, KINETIC
};
static const char *const labels[] = {
    "unknown", "stable", "gradient", "superluminal", "tachyon",
    "marginal", "binding", "growth", "jeans", "kinetic"
};

typedef struct { mpq_t lo, hi; } interval;
typedef struct { interval x[DIM]; } box;

static void init(interval *x)
{
    mpq_inits(x->lo, x->hi, NULL);
}

static void clear(interval *x)
{
    mpq_clears(x->lo, x->hi, NULL);
}

static void constant(interval *x, long n, unsigned long d)
{
    mpq_set_si(x->lo, n, d);
    mpq_canonicalize(x->lo);
    mpq_set(x->hi, x->lo);
}

/* Arithmetic destinations must be distinct from both inputs. */
static void add(interval *out, const interval *x, const interval *y)
{
    mpq_add(out->lo, x->lo, y->lo);
    mpq_add(out->hi, x->hi, y->hi);
}

static void sub(interval *out, const interval *x, const interval *y)
{
    mpq_sub(out->lo, x->lo, y->hi);
    mpq_sub(out->hi, x->hi, y->lo);
}

static void mul(interval *out, const interval *x, const interval *y)
{
    mpq_srcptr u[] = { x->lo, x->hi }, v[] = { y->lo, y->hi };
    mpq_t q;
    mpq_init(q);
    mpq_mul(out->lo, x->lo, y->lo);
    mpq_set(out->hi, out->lo);
    for (int i = 1; i < 4; ++i) {
        mpq_mul(q, u[i / 2], v[i % 2]);
        if (mpq_cmp(q, out->lo) < 0) mpq_set(out->lo, q);
        if (mpq_cmp(q, out->hi) > 0) mpq_set(out->hi, q);
    }
    mpq_clear(q);
}

static int valid_box(enum model m, const box *cell)
{
    const interval *x = cell->x;
    for (int i = 0; i < DIM; ++i)
        if (mpq_cmp(x[i].lo, x[i].hi) > 0) return 0;
    if (mpq_sgn(x[K].lo) <= 0 || mpq_cmp_si(x[Z].lo, -1, 1) <= 0 ||
        mpq_sgn(x[B].lo) <= 0 || mpq_cmp_si(x[B].hi, 2, 1) >= 0)
        return 0;
    if (m == AEST) return 1;
    if (m == FLRW)
        return mpq_cmp_si(x[Z].lo, -1, 2) >= 0 && mpq_sgn(x[Z].hi) <= 0;
    if (mpq_cmp_si(x[B].lo, 1, 1) || mpq_cmp_si(x[B].hi, 1, 1)) return 0;
    if (m == COUPLED)
        return mpq_cmp_si(x[Z].lo, -1, 2) >= 0 && mpq_sgn(x[Z].hi) <= 0 &&
               mpq_cmp_si(x[LAMBDA].lo, -1, 2) >= 0;
    if (m == WAVE11)
        return !mpq_cmp_si(x[K].lo, 1, 1) && !mpq_cmp_si(x[K].hi, 1, 1) &&
               !mpq_sgn(x[Z].lo) && !mpq_sgn(x[Z].hi);
    return !mpq_cmp_si(x[LAMBDA].lo, 1, 1) && !mpq_cmp_si(x[LAMBDA].hi, 1, 1);
}

/* Each helper can prove uniform strict signs. For a mixed cell
 * UNKNOWN forces exact point probes and, where needed, subdivision. */
static enum result scalar_test(enum model model, const interval *k2,
                               const interval *u, const interval *lam)
{
    interval first, second, residual, coeff, source;
    init(&first);
    init(&second);
    init(&residual);
    init(&coeff);
    init(&source);
    if (model == WAVE10) {
        constant(&coeff, 185L * 185L, 1);
        constant(&source, 42903, 20); /* 15000 * 0.14301 */
        mul(&first, k2, &coeff);
        mul(&second, u, &source);
    } else {
        /* Sign of P_QQ in the homogeneous Wave 11 scalar sector alone.
         * The fourth coordinate now denotes Q/Q0. */
        constant(&coeff, 3, 1);
        mul(&source, lam, lam);
        mul(&first, &coeff, &source);
        constant(&second, 1, 1);
    }
    sub(&residual, &first, &second);
    enum result verdict = UNKNOWN;
    if (mpq_sgn(residual.lo) > 0) verdict = STABLE;
    else if (mpq_sgn(residual.hi) < 0) verdict = model == WAVE10 ? JEANS : KINETIC;
    else if (!mpq_sgn(residual.lo) && !mpq_sgn(residual.hi)) verdict = MARGINAL;
    clear(&first);
    clear(&second);
    clear(&residual);
    clear(&coeff);
    clear(&source);
    return verdict;
}

static enum result evaluate(enum model m, const box *cell)
{
    const interval *k = &cell->x[K], *z = &cell->x[Z];
    const interval *kb = &cell->x[B], *lam = &cell->x[LAMBDA];
    interval one, two, four, u, k2, u2, r, offset, scaled;
    interval *base[] = {&one, &two, &four, &u, &k2, &u2, &r, &offset, &scaled};
    const size_t nbase = sizeof base / sizeof base[0];
    for (size_t i = 0; i < nbase; ++i) init(base[i]);
    constant(&one, 1, 1);
    constant(&two, 2, 1);
    constant(&four, 4, 1);
    add(&u, &one, z);
    mul(&k2, k, k);
    mul(&u2, &u, &u);
    mul(&r, &k2, &u2);
    add(&offset, &one, lam);
    mul(&scaled, &four, &offset);
    enum result verdict = UNKNOWN;

    if (m == WAVE10 || m == WAVE11) {
        verdict = scalar_test(m, &k2, &u, lam);
    } else if (m == COUPLED) {
        /* Density-weighted growth matrix has determinant
         * (R_b R_A)^2 / 4 * [-2(1+lambda) r / D].
         * R_b,R_A > 0 since q_i=1/10000 and 0<f_b=313/2000<1. */
        interval qi, tmp, q, Q, Q2, mass, slope, term, den, gain;
        interval *vars[] = {&qi, &tmp, &q, &Q, &Q2, &mass, &slope, &term, &den, &gain};
        const size_t count = sizeof vars / sizeof vars[0];
        for (size_t i = 0; i < count; ++i) init(vars[i]);
        constant(&qi, 1, 10000);
        mul(&tmp, &qi, &u);
        mul(&q, &tmp, &u2);
        add(&Q, &one, &q);
        mul(&Q2, &Q, &Q);
        mul(&mass, &Q2, &scaled);
        add(&slope, &two, lam);
        mul(&term, &slope, &r);
        add(&den, &mass, &term);
        mul(&gain, &offset, &r);
        if (mpq_sgn(den.lo) > 0 && mpq_sgn(gain.lo) > 0) verdict = GROWTH;
        for (size_t i = 0; i < count; ++i) clear(vars[i]);
    } else {
        /* The two scalar branches share the principal speed. In flat
         * gauge the FLRW kinetic minors 8/u³ and 16 B k²/u⁴ are positive
         * by valid_box(). Only the vacuum case also tests Hpp and the
         * energy minors, with Hpp=1/8+1/(2 B r)>0 on the domain. */
        interval b, prod, slope, speed, bound, term, fast, coeff, slow, full;
        interval *vars[] = {
            &b, &prod, &slope, &speed, &bound, &term, &fast, &coeff, &slow, &full
        };
        const size_t count = sizeof vars / sizeof vars[0];
        for (size_t i = 0; i < count; ++i) init(vars[i]);
        sub(&b, &two, kb);
        mul(&prod, kb, lam);
        add(&slope, &two, &prod);
        mul(&speed, &b, &slope);   /* 4 B c² */
        mul(&bound, &four, kb);
        if (m == AEST) {
            mul(&term, &r, &slope);
            add(&fast, &term, &scaled); /* 4 B delta2 / (2-B) */
            mul(&coeff, &b, lam);
            mul(&slow, &coeff, &r);
            sub(&full, &slow, &scaled); /* 16 B r delta3 / (2-B) */
        }
        if (mpq_sgn(speed.hi) < 0) verdict = GRADIENT;
        else if (mpq_cmp(speed.lo, bound.hi) > 0) verdict = SUPERLUMINAL;
        else if (mpq_sgn(speed.lo) >= 0 && mpq_cmp(speed.hi, bound.lo) <= 0) {
            if (m == FLRW) verdict = STABLE;
            else if (mpq_sgn(fast.hi) < 0) verdict = TACHYON;
            else if (!mpq_sgn(fast.lo) && !mpq_sgn(fast.hi)) verdict = MARGINAL;
            else if (mpq_sgn(fast.lo) > 0) {
                if (mpq_sgn(full.hi) < 0) verdict = BINDING;
                else if (!mpq_sgn(full.lo) && !mpq_sgn(full.hi)) verdict = MARGINAL;
                else if (mpq_sgn(full.lo) > 0 && mpq_sgn(speed.lo) > 0) verdict = STABLE;
            }
        }
        for (size_t i = 0; i < count; ++i) clear(vars[i]);
    }
    for (size_t i = 0; i < nbase; ++i) clear(base[i]);
    return verdict;
}

static void midpoint(mpq_t q, const interval *x)
{
    mpq_add(q, x->lo, x->hi);
    mpq_div_2exp(q, q, 1);
}

/* A non-stable point refutes a universal claim. Only interval tests
 * can prove one. The cell is restored before returning to its parent. */
static enum result search(enum model model, box *cell, unsigned depth,
                          unsigned *cells, box *witness)
{
    if (*cells >= 32768U) return UNKNOWN;
    ++*cells;
    enum result status = evaluate(model, cell);
    if (status == STABLE) return STABLE;
    for (int mask = -1; mask < (1 << DIM); ++mask) {
        for (int i = 0; i < DIM; ++i) {
            const interval *x = &cell->x[i];
            interval *point = &witness->x[i];
            if (mask == -1) midpoint(point->lo, x);
            else mpq_set(point->lo, mask & (1 << i) ? x->hi : x->lo);
            mpq_set(point->hi, point->lo);
        }
        enum result result = evaluate(model, witness);
        if (result != STABLE && result != UNKNOWN) return result;
    }
    if (!depth) return UNKNOWN;

    mpq_t width, largest, mid, saved;
    mpq_inits(width, largest, mid, saved, NULL);
    interval *split = NULL;
    for (int i = 0; i < DIM; ++i) {
        interval *x = &cell->x[i];
        mpq_sub(width, x->hi, x->lo);
        if (mpq_cmp(width, largest) > 0) {
            mpq_set(largest, width);
            split = x;
        }
    }
    if (split) {
        midpoint(mid, split);
        mpq_set(saved, split->hi);
        mpq_set(split->hi, mid);
        status = search(model, cell, depth - 1, cells, witness);
        mpq_set(split->hi, saved);
        if (status == STABLE || status == UNKNOWN) {
            mpq_set(saved, split->lo);
            mpq_set(split->lo, mid);
            enum result right = search(model, cell, depth - 1, cells, witness);
            mpq_set(split->lo, saved);
            if (right != STABLE) status = right;
        }
    }
    mpq_clears(width, largest, mid, saved, NULL);
    return status;
}

static int parse_q(mpq_t q, const char *s)
{
    const char *p = s;
    if (strlen(s) > 512) return 0;
    if (*p == '-') ++p;
    const char *digits = "0123456789";
    size_t n = strspn(p, digits);
    if (!n) return 0;
    p += n;
    if (*p == '/') {
        ++p;
        n = strspn(p, digits);
        if (!n) return 0;
        p += n;
    }
    if (*p || mpq_set_str(q, s, 10) || mpz_sgn(mpq_denref(q)) <= 0) return 0;
    mpq_canonicalize(q);
    return 1;
}

static unsigned long peak_kib(void)
{
    /* Optional Linux high-water mark. Zero means unavailable. */
    unsigned long peak = 0;
    FILE *fp = fopen("/proc/self/status", "r");
    if (fp) {
        char line[256];
        while (fgets(line, sizeof line, fp))
            if (sscanf(line, "VmHWM: %lu kB", &peak) == 1) break;
        fclose(fp);
    }
    return peak;
}

static int number(const char *s, unsigned *out)
{
    if (!*s || strlen(s) > 6 || s[strspn(s, "0123456789")]) return 0;
    *out = (unsigned)strtoul(s, NULL, 10);
    return 1;
}

int main(int argc, char **argv)
{
    unsigned depth, repeats;
    if (argc != 12 || !number(argv[2], &depth) || depth > 64 ||
        !number(argv[3], &repeats) || repeats < 1 || repeats > 100000) {
        fputs("usage: certify {aest|flrw|coupled|wave10|wave11} depth repeats k0 k1 z0 z1 B0 B1 L0 L1\n", stderr);
        return 2;
    }
    enum model m;
    if (!strcmp(argv[1], "aest")) m = AEST;
    else if (!strcmp(argv[1], "flrw")) m = FLRW;
    else if (!strcmp(argv[1], "coupled")) m = COUPLED;
    else if (!strcmp(argv[1], "wave10")) m = WAVE10;
    else if (!strcmp(argv[1], "wave11")) m = WAVE11;
    else return 2;
    box cell, witness;
    int ok = 1;
    for (int i = 0; i < DIM; ++i) {
        init(&cell.x[i]);
        init(&witness.x[i]);
        ok = ok && parse_q(cell.x[i].lo, argv[4 + 2*i]) &&
             parse_q(cell.x[i].hi, argv[5 + 2*i]);
    }
    ok = ok && valid_box(m, &cell);
    if (ok) {
        unsigned long long total = 0;
        enum result status = UNKNOWN;
        for (unsigned n = 0; n < repeats; ++n) {
            unsigned cells = 0;
            status = search(m, &cell, depth, &cells, &witness);
            total += cells;
        }
        printf("%s %llu %lu", labels[status], total, peak_kib());
        if (status != STABLE && status != UNKNOWN)
            for (int i = 0; i < DIM; ++i) gmp_printf(" %Qd", witness.x[i].lo);
        putchar('\n');
    }
    for (int i = 0; i < DIM; ++i) {
        clear(&cell.x[i]);
        clear(&witness.x[i]);
    }
    return ok ? 0 : 2;
}
