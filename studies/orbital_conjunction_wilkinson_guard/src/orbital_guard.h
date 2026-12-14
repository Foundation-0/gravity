#ifndef ORBITAL_GUARD_H
#define ORBITAL_GUARD_H

/*
 * Five orbital conjunction screening methods for 2D B-plane Mahalanobis
 * miss-distance gating and 3D Rimon-Boyd / Alfano ellipsoid overlap:
 *
 *   M1: Naive binary64 Cholesky / matrix inversion
 *   M2: Standard binary64 asymmetric FMA adjugate
 *   M3: Dyadic Graded Diagonal Congruence binary64 (D Sigma D)
 *   M4: Dyadic Graded Congruence + Equivariant Dekker fast-path (no exact fallback)
 *   M5: Adaptive Wilkinson-Tube Exact Guard (Dyadic + Equivariant Dekker -> Exact Bareiss/Sturm)
 */

/* Compile with -ffp-contract=off so explicit fma() controls contraction cleanly. */
#if defined(__clang__)
#pragma STDC FP_CONTRACT OFF
#endif

#include <math.h>
#include <stdint.h>
#include <string.h>
#include "exact_bigint.h"

typedef struct {
    int verdict;            /* 1 = ALERT/OVERLAP, 0 = CLEAR/SEPARATED, -1 = NON_PD/BREAKDOWN */
    int tier_used;          /* 1 = Tier1 fast, 2 = Tier2 Dekker, 3 = Tier3 Exact, 0 = N/A */
    int uncertified_exit;   /* always 0 for M5 */
} GuardOutcome;

static inline uint64_t f64_to_bits(double v) {
    uint64_t b = 0;
    memcpy(&b, &v, sizeof(b));
    return b;
}

static inline double bits_to_f64(uint64_t b) {
    double v = 0.0;
    memcpy(&v, &b, sizeof(v));
    return v;
}

/* Fast exact power-of-2 dyadic shift e = -floor(0.5 * floor(log2(diag))) */
static inline int fast_dyadic_shift(double diag) {
    if (!(diag > 0.0) || !isfinite(diag)) {
        return 0;
    }
    uint64_t bits = f64_to_bits(diag);
    int biased = (int)((bits >> 52) & 0x7FFULL);
    int floor_log2;
    if (biased == 0) {
        int exp_i = 0;
        (void)frexp(diag, &exp_i);
        floor_log2 = exp_i - 1;
    } else {
        floor_log2 = biased - 1023;
    }
    int half = (floor_log2 >= 0) ? (floor_log2 / 2) : -((1 - floor_log2) / 2);
    return -half;
}

/* Fast exact power-of-2 scaling in normal range (bit-identical to ldexp). */
static inline double fast_scale_pow2(double v, int shift) {
    if (v == 0.0 || shift == 0) {
        return v;
    }
    uint64_t bits = f64_to_bits(v);
    int biased = (int)((bits >> 52) & 0x7FFULL);
    int nb = biased + shift;
    if (biased > 0 && biased < 2047 && nb >= 64 && nb <= 1980) {
        uint64_t out = (bits & 0x800FFFFFFFFFFFFFULL) | ((uint64_t)nb << 52);
        return bits_to_f64(out);
    }
    return ldexp(v, shift);
}

static inline int in_safe_range(double v, double lo, double hi) {
    if (!isfinite(v)) return 0;
    double av = fabs(v);
    if (av == 0.0) return 1;
    return (av >= lo && av <= hi);
}

/* ================= Double-Double Equivariant Dekker Primitives ================= */

typedef struct {
    double hi;
    double lo;
} DD;

static inline DD dd_from_d(double a) {
    DD r = {a, 0.0};
    return r;
}

static inline DD dd_neg(DD a) {
    DD r = {-a.hi, -a.lo};
    return r;
}

/* Knuth symmetric TwoSum: bit-for-bit commutative and odd! */
static inline DD two_sum(double a, double b) {
    double s = a + b;
    double bv = s - a;
    double av = s - bv;
    double br = b - bv;
    double ar = a - av;
    DD r = {s, ar + br};
    return r;
}

/* Dekker / FMA exact TwoProd: exact in R in normal range, commutative! */
static inline DD two_prod(double a, double b) {
    double p = a * b;
    double e = fma(a, b, -p);
    DD r = {p, e};
    return r;
}

/* Symmetric double-double addition: bit-for-bit commutative (a + b == b + a) and odd! */
static inline DD dd_add(DD a, DD b) {
    DD s = two_sum(a.hi, b.hi);
    DD t = two_sum(a.lo, b.lo);
    DD c = two_sum(s.hi, s.lo + t.hi);
    DD r = two_sum(c.hi, c.lo + t.lo);
    return r;
}

static inline DD dd_sub(DD a, DD b) {
    return dd_add(a, dd_neg(b));
}

/* Symmetric double-double multiplication: bit-for-bit commutative! */
static inline DD dd_mul(DD a, DD b) {
    DD p = two_prod(a.hi, b.hi);
    double cross = a.hi * b.lo + b.hi * a.lo;
    DD r = two_sum(p.hi, p.lo + cross);
    return r;
}

static inline DD dd_mul_d(DD a, double b) {
    DD p = two_prod(a.hi, b);
    DD r = two_sum(p.hi, p.lo + a.lo * b);
    return r;
}

/*
 * Equivariant Dekker det2x2(a, b, c, d) = a*d - b*c.
 * Bit-for-bit antisymmetric under row swap (a,b)<->(c,d) and col swap (a,c)<->(b,d),
 * and bit-for-bit invariant under transpose (a,b,c,d)->(a,c,b,d).
 */
static inline DD dekker_det2x2(double a, double b, double c, double d) {
    DD p1 = two_prod(a, d);
    DD p2 = two_prod(b, c);
    return dd_sub(p1, p2);
}

/* Bit-for-bit S3-invariant sorted 3-sum for double and DD */
static inline void sort3_d(double *a, double *b, double *c) {
    double t;
    if (*a > *b) { t = *a; *a = *b; *b = t; }
    if (*b > *c) { t = *b; *b = *c; *c = t; }
    if (*a > *b) { t = *a; *a = *b; *b = t; }
}

static inline int dd_gt(DD a, DD b) {
    if (a.hi != b.hi) return a.hi > b.hi;
    return a.lo > b.lo;
}

static inline void sort3_dd(DD *a, DD *b, DD *c) {
    DD t;
    if (dd_gt(*a, *b)) { t = *a; *a = *b; *b = t; }
    if (dd_gt(*b, *c)) { t = *b; *b = *c; *c = t; }
    if (dd_gt(*a, *b)) { t = *a; *a = *b; *b = t; }
}

static inline double sum3_sym_d(double a, double b, double c) {
    sort3_d(&a, &b, &c);
    return (a + b) + c;
}

static inline DD sum3_sym_dd(DD a, DD b, DD c) {
    sort3_dd(&a, &b, &c);
    return dd_add(dd_add(a, b), c);
}

/* ================= 2D B-Plane Mahalanobis Methods (M1..M5) ================= */

/* M1: Naive binary64 Cholesky / forward-substitution */
static inline GuardOutcome m1_naive_cholesky_2d(
    double a, double b, double c, double x, double y, double tau2
) {
    GuardOutcome out = {-1, 0, 0};
    if (!(a > 0.0) || !(c > 0.0) || !(tau2 >= 0.0)) return out;
    double l11 = sqrt(a);
    double l21 = b / l11;
    double rem = c - l21 * l21;
    if (!(rem > 0.0) || !isfinite(rem)) {
        /* Cholesky breakdown: returns NON_PD (-1) or false clear in operational pipelines */
        out.verdict = -1;
        return out;
    }
    double l22 = sqrt(rem);
    double u1 = x / l11;
    double u2 = (y - l21 * u1) / l22;
    double dm2 = u1 * u1 + u2 * u2;
    if (!isfinite(dm2)) {
        out.verdict = -1;
        return out;
    }
    out.verdict = (dm2 <= tau2) ? 1 : 0;
    return out;
}

/* M2: Standard binary64 asymmetric FMA adjugate */
static inline GuardOutcome m2_fma_adjugate_2d(
    double a, double b, double c, double x, double y, double tau2
) {
    GuardOutcome out = {-1, 0, 0};
    if (!(a > 0.0) || !(c > 0.0) || !(tau2 >= 0.0)) return out;
    /* Asymmetric FMA contraction (mirrors default compiler -ffp-contract=fast) */
    double det = fma(a, c, -(b * b));
    if (!(det > 0.0) || !isfinite(det)) {
        out.verdict = -1;
        return out;
    }
    double q = fma(c, x * x, fma(-2.0 * b * x, y, a * (y * y)));
    double margin = fma(tau2, det, -q);
    if (!isfinite(margin)) {
        out.verdict = -1;
        return out;
    }
    out.verdict = (margin >= 0.0) ? 1 : 0;
    return out;
}

/* M3: Dyadic Graded Diagonal Congruence binary64 (D Sigma D) */
static inline GuardOutcome m3_dyadic_f64_2d(
    double a, double b, double c, double x, double y, double tau2
) {
    GuardOutcome out = {-1, 0, 0};
    if (!(a > 0.0) || !(c > 0.0) || !(tau2 >= 0.0)) return out;
    int e0 = fast_dyadic_shift(a);
    int e1 = fast_dyadic_shift(c);
    double ta = fast_scale_pow2(a, 2 * e0);
    double tb = fast_scale_pow2(b, e0 + e1);
    double tc = fast_scale_pow2(c, 2 * e1);
    double tx = fast_scale_pow2(x, e0);
    double ty = fast_scale_pow2(y, e1);
    double det = (ta * tc) - (tb * tb);
    if (!(det > 0.0) || !isfinite(det)) {
        out.verdict = -1;
        return out;
    }
    double q = (tc * (tx * tx) + ta * (ty * ty)) - (2.0 * tb) * (tx * ty);
    double margin = tau2 * det - q;
    if (!isfinite(margin)) {
        out.verdict = -1;
        return out;
    }
    out.verdict = (margin >= 0.0) ? 1 : 0;
    return out;
}

/* Helper: Equivariant Dekker double-double evaluation of (det, M) on scaled 2D inputs */
static inline void eval_dekker_2d_dd(
    double ta, double tb, double tc, double tx, double ty, double tau2,
    DD *det_out, DD *margin_out
) {
    DD det_dd = dekker_det2x2(ta, tb, tb, tc);
    DD x2 = two_prod(tx, tx);
    DD y2 = two_prod(ty, ty);
    DD cx2 = dd_mul_d(x2, tc);
    DD ay2 = dd_mul_d(y2, ta);
    DD diag_sum = dd_add(cx2, ay2);
    DD xy = two_prod(tx, ty);
    DD two_bxy = dd_mul_d(xy, 2.0 * tb);
    DD q_dd = dd_sub(diag_sum, two_bxy);
    DD tau_det = dd_mul_d(det_dd, tau2);
    *det_out = det_dd;
    *margin_out = dd_sub(tau_det, q_dd);
}

/* M4: Dyadic Graded Congruence + Equivariant Dekker fast-path (NO exact fallback) */
static inline GuardOutcome m4_dyadic_dekker_2d(
    double a, double b, double c, double x, double y, double tau2
) {
    GuardOutcome out = {-1, 2, 0};
    if (!(a > 0.0) || !(c > 0.0) || !(tau2 >= 0.0)) return out;
    int e0 = fast_dyadic_shift(a);
    int e1 = fast_dyadic_shift(c);
    double ta = fast_scale_pow2(a, 2 * e0);
    double tb = fast_scale_pow2(b, e0 + e1);
    double tc = fast_scale_pow2(c, 2 * e1);
    double tx = fast_scale_pow2(x, e0);
    double ty = fast_scale_pow2(y, e1);
    DD det_dd, m_dd;
    eval_dekker_2d_dd(ta, tb, tc, tx, ty, tau2, &det_dd, &m_dd);
    if (!(det_dd.hi > 0.0 || (det_dd.hi == 0.0 && det_dd.lo > 0.0)) || !isfinite(det_dd.hi)) {
        out.verdict = -1;
        return out;
    }
    if (!isfinite(m_dd.hi)) {
        out.verdict = -1;
        return out;
    }
    int ge0 = (m_dd.hi > 0.0) || (m_dd.hi == 0.0 && m_dd.lo >= 0.0);
    out.verdict = ge0 ? 1 : 0;
    return out;
}

/*
 * M5: Adaptive Wilkinson-Tube Exact Guard (2D B-plane Mahalanobis).
 *   Tier 1a: Ultra-fast direct strict non-FMA binary64 with certified Higham+underflow bound
 *            (zero sqrt, zero div, zero ldexp on well-conditioned routine screening!)
 *   Tier 1b: Dyadic Graded Diagonal Congruence + strict non-FMA binary64 (ultra-anisotropic LEO!)
 *   Tier 2:  Dyadic + Equivariant Dekker double-double with certified error bound
 *   Tier 3:  Zero-float exact Dyadic-Graded BigInt evaluator
 * Zero uncertified exits!
 */
static inline GuardOutcome m5_adaptive_guard_2d(
    double a, double b, double c, double x, double y, double tau2
) {
    GuardOutcome out = {-1, 3, 0};
    const double MAX_ARG  = 1.4272476927059599e+45;  /* 2^+150 */
    const double MAX_SM   = 2.4178516392292583e+138; /* 2^+460 */
    const double UF_PAD   = 1.4996968138956309e-241; /* 2^-800 */
    const double EPS_DET1 = 1.7763568394002505e-15;  /* 2^-49 */
    const double EPS_M1   = 7.105427357601002e-15;   /* 2^-47 */

    /* Tier 1a: Direct sound guard (fast-path for well-conditioned encounters) */
    if (a > 0.0 && c > 0.0 && tau2 >= 0.0 &&
        (a + c + tau2) < MAX_ARG && (fabs(x) + fabs(y)) < MAX_ARG) {
        double p_ac = a * c;
        double p_bb = b * b;
        double det1 = p_ac - p_bb;
        double S_det = p_ac + p_bb;
        if (det1 > EPS_DET1 * S_det + UF_PAD) {
            double x2 = x * x;
            double y2 = y * y;
            double c_x2 = c * x2;
            double a_y2 = a * y2;
            double two_bxy = (2.0 * b) * (x * y);
            double q1 = (c_x2 + a_y2) - two_bxy;
            double S_q = (c_x2 + a_y2) + fabs(two_bxy);
            double m1 = tau2 * det1 - q1;
            double S_m = tau2 * S_det + S_q;
            if (S_m < MAX_SM) {
                double thr = EPS_M1 * S_m + UF_PAD;
                if (m1 > thr) {
                    out.verdict = 1;
                    out.tier_used = 1;
                    return out;
                }
                if (m1 < -thr) {
                    out.verdict = 0;
                    out.tier_used = 1;
                    return out;
                }
            }
        }
    }

    if (a > 0.0 && c > 0.0 && tau2 >= 0.0 && isfinite(a) && isfinite(b) &&
        isfinite(c) && isfinite(x) && isfinite(y) && isfinite(tau2)) {
        int e0 = fast_dyadic_shift(a);
        int e1 = fast_dyadic_shift(c);
        double ta = fast_scale_pow2(a, 2 * e0);
        double tb = fast_scale_pow2(b, e0 + e1);
        double tc = fast_scale_pow2(c, 2 * e1);
        double tx = fast_scale_pow2(x, e0);
        double ty = fast_scale_pow2(y, e1);

        /* Safe normal range [2^-120, 2^120]: guarantees zero subnormals/overflow */
        const double LO = 7.523163845262640e-37; /* 2^-120 */
        const double HI = 1.329227995784916e+36; /* 2^+120 */
        if (in_safe_range(ta, LO, HI) && in_safe_range(tb, LO, HI) &&
            in_safe_range(tc, LO, HI) && in_safe_range(tx, LO, HI) &&
            in_safe_range(ty, LO, HI) && in_safe_range(tau2, LO, HI)) {

            /* Tier 1b: Dyadic-scaled strict non-FMA binary64 */
            double p_ac = ta * tc;
            double p_bb = tb * tb;
            double det1 = p_ac - p_bb;
            double S_det = fabs(p_ac) + fabs(p_bb);

            double tx2 = tx * tx;
            double ty2 = ty * ty;
            double q1 = (tc * tx2 + ta * ty2) - (2.0 * tb) * (tx * ty);
            double S_q = fabs(tc) * tx2 + fabs(ta) * ty2 + 2.0 * fabs(tb) * fabs(tx) * fabs(ty);
            double m1 = tau2 * det1 - q1;
            double S_m = tau2 * S_det + S_q;

            if (det1 > EPS_DET1 * S_det) {
                if (m1 > EPS_M1 * S_m) {
                    out.verdict = 1;
                    out.tier_used = 1;
                    return out;
                }
                if (m1 < -EPS_M1 * S_m) {
                    out.verdict = 0;
                    out.tier_used = 1;
                    return out;
                }
            }

            /* Tier 2: Equivariant Dekker double-double inside Wilkinson tube */
            DD det_dd, m_dd;
            eval_dekker_2d_dd(ta, tb, tc, tx, ty, tau2, &det_dd, &m_dd);
            const double EPS_DET2 = 5.048709793414476e-29; /* 2^-94 */
            const double EPS_M2   = 2.019483917365790e-28; /* 2^-92 */
            if (det_dd.hi > EPS_DET2 * S_det) {
                if (m_dd.hi > EPS_M2 * S_m) {
                    out.verdict = 1;
                    out.tier_used = 2;
                    return out;
                }
                if (m_dd.hi < -EPS_M2 * S_m) {
                    out.verdict = 0;
                    out.tier_used = 2;
                    return out;
                }
            }
        }
    }

    /* Tier 3: Zero-float exact Dyadic-Graded BigInt fallback */
    ExactResult ex = exact_mahalanobis2_bits(
        f64_to_bits(a), f64_to_bits(b), f64_to_bits(c),
        f64_to_bits(x), f64_to_bits(y), f64_to_bits(tau2),
        1
    );
    out.verdict = ex.verdict;
    out.tier_used = 3;
    return out;
}

/* ================= 3D Ellipsoid-Overlap Pencil Methods (M1..M5) ================= */

/* Helper: Naive binary64 3x3 Cholesky solve for r^T A^{-1} r; returns -1.0 on breakdown */
static inline double naive_chol3_quad_inv(const double A[3][3], const double r[3]) {
    if (!(A[0][0] > 0.0)) return -1.0;
    double l00 = sqrt(A[0][0]);
    double l10 = A[1][0] / l00;
    double l20 = A[2][0] / l00;
    double d1 = A[1][1] - l10 * l10;
    if (!(d1 > 0.0) || !isfinite(d1)) return -1.0;
    double l11 = sqrt(d1);
    double l21 = (A[2][1] - l20 * l10) / l11;
    double d2 = A[2][2] - l20 * l20 - l21 * l21;
    if (!(d2 > 0.0) || !isfinite(d2)) return -1.0;
    double l22 = sqrt(d2);

    double u0 = r[0] / l00;
    double u1 = (r[1] - l10 * u0) / l11;
    double u2 = (r[2] - l20 * u0 - l21 * u1) / l22;
    double q = u0 * u0 + u1 * u1 + u2 * u2;
    return isfinite(q) ? q : -1.0;
}

/* M1: Naive binary64 Cholesky + golden-section search on K(lambda) */
static inline GuardOutcome m1_naive_cholesky_3d(
    const double S1[3][3], const double S2[3][3], const double r[3]
) {
    GuardOutcome out = {-1, 0, 0};
    double zero[3] = {0.0, 0.0, 0.0};
    if (naive_chol3_quad_inv(S1, zero) < 0.0 || naive_chol3_quad_inv(S2, zero) < 0.0) {
        out.verdict = -1;
        return out;
    }
    const double phi = 0.6180339887498948482;
    double lo = 1e-12, hi = 1.0 - 1e-12;
    double c = hi - phi * (hi - lo);
    double d = lo + phi * (hi - lo);

    double P[3][3];
    double fc, fd;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = c * S1[i][j] + (1.0 - c) * S2[i][j];
    double qc = naive_chol3_quad_inv(P, r);
    if (qc < 0.0) { out.verdict = -1; return out; }
    fc = c * (1.0 - c) * qc;

    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = d * S1[i][j] + (1.0 - d) * S2[i][j];
    double qd = naive_chol3_quad_inv(P, r);
    if (qd < 0.0) { out.verdict = -1; return out; }
    fd = d * (1.0 - d) * qd;

    for (int it = 0; it < 55; it++) {
        if (fc < fd) {
            lo = c;
            c = d;
            fc = fd;
            d = lo + phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = d * S1[i][j] + (1.0 - d) * S2[i][j];
            qd = naive_chol3_quad_inv(P, r);
            if (qd < 0.0) { out.verdict = -1; return out; }
            fd = d * (1.0 - d) * qd;
        } else {
            hi = d;
            d = c;
            fd = fc;
            c = hi - phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = c * S1[i][j] + (1.0 - c) * S2[i][j];
            qc = naive_chol3_quad_inv(P, r);
            if (qc < 0.0) { out.verdict = -1; return out; }
            fc = c * (1.0 - c) * qc;
        }
    }
    double best = (fc > fd) ? fc : fd;
    /* Separate (0 = CLEAR) iff max K(lambda) > 1.0 */
    out.verdict = (best > 1.0) ? 0 : 1;
    return out;
}

/* Asymmetric FMA 3x3 cofactor/det/quad helper for M2 */
static inline void fma_sym3_det_adjq(
    const double M[3][3], const double r[3], double *det_out, double *q_out
) {
    double c00 = fma(M[1][1], M[2][2], -(M[1][2] * M[1][2]));
    double c11 = fma(M[0][0], M[2][2], -(M[0][2] * M[0][2]));
    double c22 = fma(M[0][0], M[1][1], -(M[0][1] * M[0][1]));
    double c01 = fma(M[0][2], M[1][2], -(M[0][1] * M[2][2]));
    double c02 = fma(M[0][1], M[1][2], -(M[0][2] * M[1][1]));
    double c12 = fma(M[0][1], M[0][2], -(M[0][0] * M[1][2]));
    *det_out = fma(M[0][0], c00, fma(M[0][1], c01, M[0][2] * c02));
    double qd = fma(r[0] * r[0], c00, fma(r[1] * r[1], c11, r[2] * r[2] * c22));
    double qo = fma(r[0] * r[1], c01, fma(r[0] * r[2], c02, r[1] * r[2] * c12));
    *q_out = fma(2.0, qo, qd);
}

static inline int fma_sym3_pd(const double M[3][3]) {
    if (!(M[0][0] > 0.0)) return 0;
    double m2 = fma(M[0][0], M[1][1], -(M[0][1] * M[0][1]));
    if (!(m2 > 0.0)) return 0;
    double d, q;
    double z[3] = {0.0, 0.0, 0.0};
    fma_sym3_det_adjq(M, z, &d, &q);
    return (d > 0.0 && isfinite(d));
}

/* M2: Standard binary64 asymmetric FMA adjugate + golden-section search on K(lambda) */
static inline GuardOutcome m2_fma_adjugate_3d(
    const double S1[3][3], const double S2[3][3], const double r[3]
) {
    GuardOutcome out = {-1, 0, 0};
    if (!fma_sym3_pd(S1) || !fma_sym3_pd(S2)) {
        out.verdict = -1;
        return out;
    }
    const double phi = 0.6180339887498948482;
    double lo = 1e-12, hi = 1.0 - 1e-12;
    double c = hi - phi * (hi - lo);
    double d = lo + phi * (hi - lo);
    double P[3][3], det, q;

    double fc, fd;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = fma(c, S1[i][j], (1.0 - c) * S2[i][j]);
    fma_sym3_det_adjq(P, r, &det, &q);
    if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
    fc = c * (1.0 - c) * (q / det);

    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = fma(d, S1[i][j], (1.0 - d) * S2[i][j]);
    fma_sym3_det_adjq(P, r, &det, &q);
    if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
    fd = d * (1.0 - d) * (q / det);

    for (int it = 0; it < 55; it++) {
        if (fc < fd) {
            lo = c; c = d; fc = fd;
            d = lo + phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = fma(d, S1[i][j], (1.0 - d) * S2[i][j]);
            fma_sym3_det_adjq(P, r, &det, &q);
            if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
            fd = d * (1.0 - d) * (q / det);
        } else {
            hi = d; d = c; fd = fc;
            c = hi - phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = fma(c, S1[i][j], (1.0 - c) * S2[i][j]);
            fma_sym3_det_adjq(P, r, &det, &q);
            if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
            fc = c * (1.0 - c) * (q / det);
        }
    }
    double lam_best = (fc > fd) ? c : d;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = fma(lam_best, S1[i][j], (1.0 - lam_best) * S2[i][j]);
    fma_sym3_det_adjq(P, r, &det, &q);
    double F_val = fma(lam_best * (1.0 - lam_best), q, -det);
    out.verdict = (F_val > 0.0) ? 0 : 1;
    return out;
}

/* S3-equivariant Dyadic scaling of (S1, S2, r) from S1 + S2 */
static inline void dyadic_scale_3d(
    const double S1[3][3], const double S2[3][3], const double r[3],
    double T1[3][3], double T2[3][3], double tr[3]
) {
    int e[3];
    for (int i = 0; i < 3; i++) {
        e[i] = fast_dyadic_shift(S1[i][i] + S2[i][i]);
    }
    for (int i = 0; i < 3; i++) {
        tr[i] = fast_scale_pow2(r[i], e[i]);
        for (int j = 0; j < 3; j++) {
            T1[i][j] = fast_scale_pow2(S1[i][j], e[i] + e[j]);
            T2[i][j] = fast_scale_pow2(S2[i][j], e[i] + e[j]);
        }
    }
}

/* Plain non-FMA binary64 symmetric 3x3 det and r^T adj(M) r (for M3 consistency with 2D M3) */
static inline void plain_sym3_det_adjq(
    const double M[3][3], const double r[3], double *det_out, double *q_out
) {
    double c00 = M[1][1] * M[2][2] - M[1][2] * M[1][2];
    double c11 = M[0][0] * M[2][2] - M[0][2] * M[0][2];
    double c22 = M[0][0] * M[1][1] - M[0][1] * M[0][1];
    double c01 = M[0][2] * M[1][2] - M[0][1] * M[2][2];
    double c02 = M[0][1] * M[1][2] - M[0][2] * M[1][1];
    double c12 = M[0][1] * M[0][2] - M[0][0] * M[1][2];
    *det_out = (M[0][0] * c00 + M[0][1] * c01) + M[0][2] * c02;
    double qd = ((r[0] * r[0]) * c00 + (r[1] * r[1]) * c11) + (r[2] * r[2]) * c22;
    double qo = 2.0 * (((r[0] * r[1]) * c01 + (r[0] * r[2]) * c02) + (r[1] * r[2]) * c12);
    *q_out = qd + qo;
}

static inline int plain_sym3_pd(const double M[3][3]) {
    if (!(M[0][0] > 0.0 && M[1][1] > 0.0 && M[2][2] > 0.0)) return 0;
    double m2 = M[0][0] * M[1][1] - M[0][1] * M[0][1];
    if (!(m2 > 0.0) || !isfinite(m2)) return 0;
    double det, q;
    double z[3] = {0.0, 0.0, 0.0};
    plain_sym3_det_adjq(M, z, &det, &q);
    return (det > 0.0 && isfinite(det)) ? 1 : 0;
}

/* M3: Dyadic Graded Diagonal Congruence + plain non-FMA binary64 (D Sigma D) */
static inline GuardOutcome m3_dyadic_f64_3d(
    const double S1[3][3], const double S2[3][3], const double r[3]
) {
    GuardOutcome out = {-1, 0, 0};
    double T1[3][3], T2[3][3], tr[3];
    dyadic_scale_3d(S1, S2, r, T1, T2, tr);
    if (!plain_sym3_pd(T1) || !plain_sym3_pd(T2)) {
        out.verdict = -1;
        return out;
    }
    const double phi = 0.6180339887498948482;
    double lo = 1e-12, hi = 1.0 - 1e-12;
    double c = hi - phi * (hi - lo);
    double d = lo + phi * (hi - lo);
    double P[3][3], det, q;

    double fc, fd;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = c * T1[i][j] + (1.0 - c) * T2[i][j];
    plain_sym3_det_adjq(P, tr, &det, &q);
    if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
    fc = c * (1.0 - c) * (q / det);

    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = d * T1[i][j] + (1.0 - d) * T2[i][j];
    plain_sym3_det_adjq(P, tr, &det, &q);
    if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
    fd = d * (1.0 - d) * (q / det);

    for (int it = 0; it < 55; it++) {
        if (fc < fd) {
            lo = c; c = d; fc = fd;
            d = lo + phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = d * T1[i][j] + (1.0 - d) * T2[i][j];
            plain_sym3_det_adjq(P, tr, &det, &q);
            if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
            fd = d * (1.0 - d) * (q / det);
        } else {
            hi = d; d = c; fd = fc;
            c = hi - phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = c * T1[i][j] + (1.0 - c) * T2[i][j];
            plain_sym3_det_adjq(P, tr, &det, &q);
            if (!(det > 0.0) || !isfinite(det)) { out.verdict = -1; return out; }
            fc = c * (1.0 - c) * (q / det);
        }
    }
    double lam_best = (fc > fd) ? c : d;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = lam_best * T1[i][j] + (1.0 - lam_best) * T2[i][j];
    plain_sym3_det_adjq(P, tr, &det, &q);
    double F_val = lam_best * (1.0 - lam_best) * q - det;
    out.verdict = (F_val > 0.0) ? 0 : 1;
    return out;
}

/*
 * S3-equivariant double-double symmetric 3x3 determinant, cofactors, r^T adj(M) r,
 * and rigorous upper-bound scales (S_det, S_adj) for certified Wilkinson-tube gating!
 * Bit-for-bit identical under ALL 6 coordinate permutations in S3!
 */
typedef struct {
    DD c00, c11, c22, c01, c02, c12;
    DD det;
    DD q;
    double S_m00, S_m11, S_m22;
    double S_det;
    double S_adj;
} Sym3DD;

static inline void sym3_eval_dekker_s3(
    const double M[3][3], const double r[3], Sym3DD *out
) {
    /* Principal 2x2 minors via Equivariant Dekker det2x2 (each swap-invariant!) */
    out->c00 = dekker_det2x2(M[1][1], M[1][2], M[1][2], M[2][2]);
    out->c11 = dekker_det2x2(M[0][0], M[0][2], M[0][2], M[2][2]);
    out->c22 = dekker_det2x2(M[0][0], M[0][1], M[0][1], M[1][1]);

    /* Off-diagonal cofactors via Equivariant Dekker det2x2 (each symmetric in i<->j!) */
    out->c01 = dekker_det2x2(M[0][2], M[0][1], M[2][2], M[1][2]); /* M02*M12 - M01*M22 */
    out->c02 = dekker_det2x2(M[0][1], M[0][2], M[1][1], M[1][2]); /* M01*M12 - M02*M11 */
    out->c12 = dekker_det2x2(M[0][1], M[0][0], M[1][2], M[0][2]); /* M01*M02 - M00*M12 */

    /* S3-invariant det(M) = a00*a11*a22 + 2*a01*a12*a02 - (a00*a12^2 + a11*a02^2 + a22*a01^2) */
    double d0 = M[0][0], d1 = M[1][1], d2 = M[2][2];
    sort3_d(&d0, &d1, &d2);
    DD diag_prod = dd_mul_d(two_prod(d0, d1), d2);

    double o0 = M[0][1], o1 = M[0][2], o2 = M[1][2];
    sort3_d(&o0, &o1, &o2);
    DD off_prod = dd_mul_d(two_prod(o0, o1), 2.0 * o2);

    DD ch0 = dd_mul_d(two_prod(M[1][2], M[1][2]), M[0][0]);
    DD ch1 = dd_mul_d(two_prod(M[0][2], M[0][2]), M[1][1]);
    DD ch2 = dd_mul_d(two_prod(M[0][1], M[0][1]), M[2][2]);
    DD chord_sum = sum3_sym_dd(ch0, ch1, ch2);

    out->det = dd_sub(dd_add(diag_prod, off_prod), chord_sum);

    /* S3-invariant quadratic form Q = r^T adj(M) r */
    DD qd0 = dd_mul(two_prod(r[0], r[0]), out->c00);
    DD qd1 = dd_mul(two_prod(r[1], r[1]), out->c11);
    DD qd2 = dd_mul(two_prod(r[2], r[2]), out->c22);
    DD q_diag = sum3_sym_dd(qd0, qd1, qd2);

    DD qo0 = dd_mul(two_prod(2.0 * r[0], r[1]), out->c01);
    DD qo1 = dd_mul(two_prod(2.0 * r[0], r[2]), out->c02);
    DD qo2 = dd_mul(two_prod(2.0 * r[1], r[2]), out->c12);
    DD q_off = sum3_sym_dd(qo0, qo1, qo2);
    out->q = dd_add(q_diag, q_off);

    /* Rigorous S3-invariant error scales */
    out->S_m00 = fabs(M[1][1] * M[2][2]) + M[1][2] * M[1][2];
    out->S_m11 = fabs(M[0][0] * M[2][2]) + M[0][2] * M[0][2];
    out->S_m22 = fabs(M[0][0] * M[1][1]) + M[0][1] * M[0][1];

    double ad_prod = fabs(d0) * fabs(d1) * fabs(d2);
    double ao_prod = 2.0 * fabs(o0) * fabs(o1) * fabs(o2);
    double ach = sum3_sym_d(
        fabs(M[0][0]) * (M[1][2] * M[1][2]),
        fabs(M[1][1]) * (M[0][2] * M[0][2]),
        fabs(M[2][2]) * (M[0][1] * M[0][1])
    );
    out->S_det = (ad_prod + ao_prod) + ach;

    double sq_d = sum3_sym_d(
        (r[0] * r[0]) * out->S_m00,
        (r[1] * r[1]) * out->S_m11,
        (r[2] * r[2]) * out->S_m22
    );
    double sq_o = sum3_sym_d(
        2.0 * fabs(r[0] * r[1]) * (fabs(M[0][2] * M[1][2]) + fabs(M[0][1] * M[2][2])),
        2.0 * fabs(r[0] * r[2]) * (fabs(M[0][1] * M[1][2]) + fabs(M[0][2] * M[1][1])),
        2.0 * fabs(r[1] * r[2]) * (fabs(M[0][1] * M[0][2]) + fabs(M[0][0] * M[1][2]))
    );
    out->S_adj = sq_d + sq_o;
}

static inline int sym3_dd_certified_pd(const double M[3][3], const Sym3DD *ev, double eps_m2, double eps_det) {
    if (!(M[0][0] > 0.0 && M[1][1] > 0.0 && M[2][2] > 0.0)) return 0;
    if (!(ev->c00.hi > eps_m2 * ev->S_m00)) return 0;
    if (!(ev->c11.hi > eps_m2 * ev->S_m11)) return 0;
    if (!(ev->c22.hi > eps_m2 * ev->S_m22)) return 0;
    if (!(ev->det.hi > eps_det * ev->S_det)) return 0;
    return 1;
}

/* S3-equivariant golden-section search in double-double to find candidate lambda* */
static inline double find_lambda_star_s3(
    const double T1[3][3], const double T2[3][3], const double tr[3], int iters
) {
    const double phi = 0.6180339887498948482;
    double lo = 1e-9, hi = 1.0 - 1e-9;
    double c = hi - phi * (hi - lo);
    double d = lo + phi * (hi - lo);
    double P[3][3];
    Sym3DD ev;

    double fc, fd;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = c * T1[i][j] + (1.0 - c) * T2[i][j];
    sym3_eval_dekker_s3(P, tr, &ev);
    fc = (ev.det.hi > 0.0) ? (c * (1.0 - c) * (ev.q.hi / ev.det.hi)) : -1.0;

    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = d * T1[i][j] + (1.0 - d) * T2[i][j];
    sym3_eval_dekker_s3(P, tr, &ev);
    fd = (ev.det.hi > 0.0) ? (d * (1.0 - d) * (ev.q.hi / ev.det.hi)) : -1.0;

    for (int it = 0; it < iters; it++) {
        if (fc < fd) {
            lo = c; c = d; fc = fd;
            d = lo + phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = d * T1[i][j] + (1.0 - d) * T2[i][j];
            sym3_eval_dekker_s3(P, tr, &ev);
            fd = (ev.det.hi > 0.0) ? (d * (1.0 - d) * (ev.q.hi / ev.det.hi)) : -1.0;
        } else {
            hi = d; d = c; fd = fc;
            c = hi - phi * (hi - lo);
            for (int i = 0; i < 3; i++)
                for (int j = 0; j < 3; j++)
                    P[i][j] = c * T1[i][j] + (1.0 - c) * T2[i][j];
            sym3_eval_dekker_s3(P, tr, &ev);
            fc = (ev.det.hi > 0.0) ? (c * (1.0 - c) * (ev.q.hi / ev.det.hi)) : -1.0;
        }
    }
    return (fc > fd) ? c : d;
}

/* M4: Dyadic Graded Congruence + Equivariant Dekker fast-path (3D, NO exact fallback) */
static inline GuardOutcome m4_dyadic_dekker_3d(
    const double S1[3][3], const double S2[3][3], const double r[3]
) {
    GuardOutcome out = {-1, 2, 0};
    double T1[3][3], T2[3][3], tr[3];
    dyadic_scale_3d(S1, S2, r, T1, T2, tr);

    double zero[3] = {0.0, 0.0, 0.0};
    Sym3DD ev1, ev2;
    sym3_eval_dekker_s3(T1, zero, &ev1);
    sym3_eval_dekker_s3(T2, zero, &ev2);
    if (!sym3_dd_certified_pd(T1, &ev1, 0.0, 0.0) ||
        !sym3_dd_certified_pd(T2, &ev2, 0.0, 0.0)) {
        out.verdict = -1;
        return out;
    }
    double lam = find_lambda_star_s3(T1, T2, tr, 55);
    double P[3][3];
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++)
            P[i][j] = lam * T1[i][j] + (1.0 - lam) * T2[i][j];
    Sym3DD evP;
    sym3_eval_dekker_s3(P, tr, &evP);
    if (!(evP.det.hi > 0.0) || !isfinite(evP.det.hi)) {
        out.verdict = -1;
        return out;
    }
    DD lam_oml = two_prod(lam, 1.0 - lam);
    DD F = dd_sub(dd_mul(lam_oml, evP.q), evP.det);
    int gt0 = (F.hi > 0.0) || (F.hi == 0.0 && F.lo > 0.0);
    out.verdict = gt0 ? 0 : 1;
    return out;
}

/*
 * M5: Adaptive Wilkinson-Tube Exact Guard (3D Rimon-Boyd / Alfano Ellipsoid Overlap).
 *   Tier 2 Fast-Path: S3-equivariant Dyadic + Dekker Primal-Dual Certificates!
 *     - Dual certificate (CLEAR = 0): certified F(lam) > err_F at exact dyadic lam in (0, 1)
 *       (choose lam = k / 2^16 nearest lam* so lam and 1-lam are EXACT binary64 dyadics!)
 *     - Primal certificate (ALERT = 1): certified point z_hat in E1 intersect E2!
 *   Tier 3 Exact Fallback: Zero-float exact Dyadic-Graded Bareiss + Quartic Sturm on (0, 1)!
 * Zero uncertified exits!
 */
static inline GuardOutcome m5_adaptive_guard_3d(
    const double S1[3][3], const double S2[3][3], const double r[3]
) {
    GuardOutcome out = {-1, 3, 0};
    double T1[3][3], T2[3][3], tr[3];
    dyadic_scale_3d(S1, S2, r, T1, T2, tr);

    /* Safe range [2^-80, 2^80] guarantees zero subnormals/overflow in all 5-factor products */
    const double LO = 8.271806125530277e-25; /* 2^-80 */
    const double HI = 1.208925819614629e+24; /* 2^+80 */
    int safe = 1;
    for (int i = 0; i < 3; i++) {
        if (!in_safe_range(tr[i], LO, HI)) safe = 0;
        for (int j = 0; j < 3; j++) {
            if (!in_safe_range(T1[i][j], LO, HI) || !in_safe_range(T2[i][j], LO, HI)) {
                safe = 0;
            }
        }
    }

    if (safe) {
        double zero[3] = {0.0, 0.0, 0.0};
        Sym3DD ev1, ev2;
        sym3_eval_dekker_s3(T1, zero, &ev1);
        sym3_eval_dekker_s3(T2, zero, &ev2);
        const double EPS_M2  = 5.048709793414476e-29; /* 2^-94 */
        const double EPS_DET = 8.077935669463161e-28; /* 2^-90 */
        const double EPS_F   = 3.231174267785264e-27; /* 2^-88 */

        if (sym3_dd_certified_pd(T1, &ev1, EPS_M2, EPS_DET) &&
            sym3_dd_certified_pd(T2, &ev2, EPS_M2, EPS_DET)) {

            /* Snap candidate lam* to exact binary dyadic k / 2^16 in (0, 1) so
             * lam, (1 - lam), and P(lam) = lam*T1 + (1-lam)*T2 are computed cleanly! */
            double lam_raw = find_lambda_star_s3(T1, T2, tr, 20);
            int k = (int)(lam_raw * 65536.0 + 0.5);
            if (k < 1) k = 1;
            if (k > 65535) k = 65535;
            double lam = (double)k * (1.0 / 65536.0);
            double oml = (double)(65536 - k) * (1.0 / 65536.0);

            /*
             * Evaluate P(lam) = lam*T1 + oml*T2 in exact double-double, then bound
             * the binary64 rounding perturbation dP <= u * (lam*|T1| + oml*|T2|)
             * conservatively when checking the Dual certificate!
             */
            double P[3][3];
            double M_abs[3][3];
            double max_abs_M = 0.0;
            for (int i = 0; i < 3; i++) {
                for (int j = 0; j < 3; j++) {
                    P[i][j] = lam * T1[i][j] + oml * T2[i][j];
                    M_abs[i][j] = lam * fabs(T1[i][j]) + oml * fabs(T2[i][j]);
                    if (M_abs[i][j] > max_abs_M) max_abs_M = M_abs[i][j];
                }
            }
            if (max_abs_M > 0.0 && max_abs_M < HI) {
                Sym3DD evP, evM;
                sym3_eval_dekker_s3(P, tr, &evP);
                sym3_eval_dekker_s3(M_abs, tr, &evM);
                /*
                 * Account for binary64 rounding in forming P[i][j] using pre-cancellation
                 * upper-bound matrix M_abs[i][j] = lam*|T1[i][j]| + oml*|T2[i][j]|,
                 * ensuring strict soundness even if T1 and T2 cancel in P[i][j]!
                 */
                const double EPS_DUAL_P = 2.2737367544323206e-13; /* 2^-42 */
                int P_pd = (P[0][0] > EPS_DUAL_P * M_abs[0][0]) &&
                           (P[1][1] > EPS_DUAL_P * M_abs[1][1]) &&
                           (P[2][2] > EPS_DUAL_P * M_abs[2][2]) &&
                           (evP.c00.hi > EPS_DUAL_P * evM.S_m00) &&
                           (evP.c11.hi > EPS_DUAL_P * evM.S_m11) &&
                           (evP.c22.hi > EPS_DUAL_P * evM.S_m22) &&
                           (evP.det.hi > EPS_DUAL_P * evM.S_det);
                if (P_pd) {
                    DD lam_oml = two_prod(lam, oml);
                    DD F = dd_sub(dd_mul(lam_oml, evP.q), evP.det);
                    double S_F = (lam * oml) * evM.S_adj + evM.S_det;
                    if (F.hi > EPS_DUAL_P * S_F) {
                        /* Certified Dual Separation Witness: CLEAR (0)! */
                        out.verdict = 0;
                        out.tier_used = 2;
                        return out;
                    }

                    /*
                     * Try Certified Primal Overlap Witness z_hat = lam * T1 * adj(P) * tr / det(P)!
                     * Notice: z_hat is verified directly against exact binary64 T1, T2, tr
                     * with ZERO perturbation in T1, T2 (only Dekker double-double err 2^-88)!
                     */
                    double v[3];
                    v[0] = (evP.c00.hi * tr[0] + evP.c01.hi * tr[1] + evP.c02.hi * tr[2]) / evP.det.hi;
                    v[1] = (evP.c01.hi * tr[0] + evP.c11.hi * tr[1] + evP.c12.hi * tr[2]) / evP.det.hi;
                    v[2] = (evP.c02.hi * tr[0] + evP.c12.hi * tr[1] + evP.c22.hi * tr[2]) / evP.det.hi;
                    double z[3];
                    int z_safe = 1;
                    for (int i = 0; i < 3; i++) {
                        z[i] = lam * (T1[i][0] * v[0] + T1[i][1] * v[1] + T1[i][2] * v[2]);
                        if (!in_safe_range(z[i], LO, HI)) z_safe = 0;
                    }
                    if (z_safe) {
                        /* Check z inside E1: det(T1) - z^T adj(T1) z > EPS_F * (S_det1 + S_adj1) */
                        Sym3DD chk1;
                        sym3_eval_dekker_s3(T1, z, &chk1);
                        DD m1 = dd_sub(chk1.det, chk1.q);
                        double s1 = chk1.S_det + chk1.S_adj;

                        /* Check (z - tr) inside E2: exact two_sum for dz = z - tr! */
                        DD dz[3];
                        double dz_hi[3];
                        double max_dz_lo = 0.0;
                        int dz_safe = 1;
                        for (int i = 0; i < 3; i++) {
                            dz[i] = two_sum(z[i], -tr[i]);
                            dz_hi[i] = dz[i].hi;
                            if (!in_safe_range(dz_hi[i], LO, HI)) dz_safe = 0;
                            double alo = fabs(dz[i].lo);
                            if (alo > max_dz_lo) max_dz_lo = alo;
                        }
                        if (dz_safe) {
                            /* Include exact perturbation from dz.lo <= 2^-53*(|z|+|tr|):
                             * conservatively use 2^-44 * (S_det2 + S_adj2_zr) if any dz.lo != 0,
                             * or 2^-88 if dz is exact! */
                            Sym3DD chk2;
                            sym3_eval_dekker_s3(T2, dz_hi, &chk2);
                            DD m2 = dd_sub(chk2.det, chk2.q);
                            double s2 = chk2.S_det + chk2.S_adj;
                            /* Extra margin for exact dz.lo rounding in z - tr */
                            double eps2 = (max_dz_lo == 0.0) ? EPS_F : 5.684341886080802e-14; /* 2^-44 */
                            double extra2 = 0.0;
                            if (max_dz_lo > 0.0) {
                                /* Bound |q(dz) - q(dz_hi)| using |z_i|+|tr_i| scale */
                                double zr_abs[3];
                                for (int i = 0; i < 3; i++) zr_abs[i] = fabs(z[i]) + fabs(tr[i]);
                                Sym3DD chk2_scale;
                                sym3_eval_dekker_s3(T2, zr_abs, &chk2_scale);
                                extra2 = eps2 * chk2_scale.S_adj;
                            }
                            if (m1.hi > EPS_F * s1 && m2.hi > EPS_F * s2 + extra2) {
                                /* Certified Primal Overlap Witness: ALERT (1)! */
                                out.verdict = 1;
                                out.tier_used = 2;
                                return out;
                            }
                        }
                    }
                }
            }
        }
    }

    /* Tier 3: Zero-float exact Dyadic-Graded Bareiss + Quartic Sturm on (0, 1) */
    uint64_t S1b[3][3], S2b[3][3], rb[3];
    for (int i = 0; i < 3; i++) {
        rb[i] = f64_to_bits(r[i]);
        for (int j = 0; j < 3; j++) {
            S1b[i][j] = f64_to_bits(S1[i][j]);
            S2b[i][j] = f64_to_bits(S2[i][j]);
        }
    }
    ExactResult ex = exact_ellipsoid3_bits(S1b, S2b, rb, 1);
    out.verdict = ex.verdict;
    out.tier_used = 3;
    return out;
}

#endif /* ORBITAL_GUARD_H */
