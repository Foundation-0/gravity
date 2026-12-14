#ifndef ORBITAL_EXACT_BIGINT_H
#define ORBITAL_EXACT_BIGINT_H

/*
 * Zero-float ISO C11 arbitrary-precision signed integer arithmetic,
 * exact IEEE-754 binary64 bit-pattern dyadic decomposition,
 * exact division-free 2x2 / 3x3 Bareiss PSD & Mahalanobis evaluators,
 * and exact degree-<=4 Sturm root counter for 3D ellipsoid separation.
 *
 * ZERO floating-point types or operations appear anywhere in this header.
 */

#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>

#define BI_MAX_LIMBS 512

typedef struct {
    int sign; /* -1, 0, +1 */
    int len;  /* number of active 64-bit limbs, 0 iff sign == 0 */
    uint64_t limbs[BI_MAX_LIMBS];
} BigInt;

typedef struct {
    int ok;
    int verdict;          /* 1 = ALERT/OVERLAP, 0 = CLEAR/SEPARATED, -1 = NON_PD */
    int max_pivot_bits;   /* peak bit-width of Bareiss pivots / intermediate ints */
    int sturm_roots;      /* for 3D ellipsoid: distinct roots in (0, 1) */
} ExactResult;

static inline void bi_fail_overflow(void) {
    abort();
}

static inline void bi_zero(BigInt *a) {
    a->sign = 0;
    a->len = 0;
}

static inline void bi_norm(BigInt *a) {
    while (a->len > 0 && a->limbs[a->len - 1] == 0) {
        a->len--;
    }
    if (a->len == 0) {
        a->sign = 0;
    }
}

static inline void bi_from_i64(BigInt *a, int64_t v) {
    if (v == 0) {
        bi_zero(a);
        return;
    }
    if (v < 0) {
        a->sign = -1;
        a->limbs[0] = (uint64_t)(-(v + 1)) + 1ULL;
    } else {
        a->sign = 1;
        a->limbs[0] = (uint64_t)v;
    }
    a->len = 1;
}

static inline void bi_from_u64(BigInt *a, uint64_t v) {
    if (v == 0) {
        bi_zero(a);
        return;
    }
    a->sign = 1;
    a->len = 1;
    a->limbs[0] = v;
}

static inline void bi_copy(BigInt *dst, const BigInt *src) {
    dst->sign = src->sign;
    dst->len = src->len;
    if (src->len > 0) {
        memcpy(dst->limbs, src->limbs, (size_t)src->len * sizeof(uint64_t));
    }
}

static inline void bi_neg_inplace(BigInt *a) {
    a->sign = -a->sign;
}

static inline int bi_is_zero(const BigInt *a) {
    return a->sign == 0;
}

static inline int bi_bitlen(const BigInt *a) {
    if (a->len <= 0) {
        return 0;
    }
    uint64_t top = a->limbs[a->len - 1];
    int b = 0;
    while (top > 0) {
        top >>= 1;
        b++;
    }
    return (a->len - 1) * 64 + b;
}

static inline int bi_ctz(const BigInt *a) {
    if (a->len == 0) {
        return 0;
    }
    int tz = 0;
    for (int i = 0; i < a->len; i++) {
        uint64_t w = a->limbs[i];
        if (w == 0) {
            tz += 64;
        } else {
            while ((w & 1ULL) == 0) {
                w >>= 1;
                tz++;
            }
            break;
        }
    }
    return tz;
}

static inline int bi_cmp_abs(const BigInt *a, const BigInt *b) {
    if (a->len != b->len) {
        return (a->len < b->len) ? -1 : 1;
    }
    for (int i = a->len - 1; i >= 0; i--) {
        if (a->limbs[i] != b->limbs[i]) {
            return (a->limbs[i] < b->limbs[i]) ? -1 : 1;
        }
    }
    return 0;
}

static inline int bi_cmp(const BigInt *a, const BigInt *b) {
    if (a->sign != b->sign) {
        return (a->sign < b->sign) ? -1 : 1;
    }
    if (a->sign == 0) {
        return 0;
    }
    int c = bi_cmp_abs(a, b);
    return (a->sign > 0) ? c : -c;
}

static inline void bi_add_abs(BigInt *out, const BigInt *a, const BigInt *b) {
    int n = (a->len > b->len) ? a->len : b->len;
    if (n + 1 > BI_MAX_LIMBS) {
        bi_fail_overflow();
    }
    uint64_t carry = 0;
    for (int i = 0; i < n; i++) {
        __uint128_t sum = (__uint128_t)carry;
        if (i < a->len) sum += a->limbs[i];
        if (i < b->len) sum += b->limbs[i];
        out->limbs[i] = (uint64_t)sum;
        carry = (uint64_t)(sum >> 64);
    }
    if (carry) {
        out->limbs[n] = carry;
        out->len = n + 1;
    } else {
        out->len = n;
    }
    out->sign = (out->len > 0) ? 1 : 0;
}

/* Requires |a| >= |b| */
static inline void bi_sub_abs(BigInt *out, const BigInt *a, const BigInt *b) {
    uint64_t borrow = 0;
    for (int i = 0; i < a->len; i++) {
        uint64_t av = a->limbs[i];
        uint64_t bv = (i < b->len) ? b->limbs[i] : 0ULL;
        __uint128_t sub = (__uint128_t)bv + borrow;
        if ((__uint128_t)av >= sub) {
            out->limbs[i] = (uint64_t)((__uint128_t)av - sub);
            borrow = 0;
        } else {
            out->limbs[i] = (uint64_t)((((__uint128_t)1 << 64) + av) - sub);
            borrow = 1;
        }
    }
    out->len = a->len;
    out->sign = 1;
    bi_norm(out);
}

static inline void bi_add(BigInt *out, const BigInt *a, const BigInt *b) {
    if (a->sign == 0) {
        bi_copy(out, b);
        return;
    }
    if (b->sign == 0) {
        bi_copy(out, a);
        return;
    }
    BigInt tmp;
    if (a->sign == b->sign) {
        bi_add_abs(&tmp, a, b);
        tmp.sign = a->sign;
    } else {
        int c = bi_cmp_abs(a, b);
        if (c == 0) {
            bi_zero(&tmp);
        } else if (c > 0) {
            bi_sub_abs(&tmp, a, b);
            tmp.sign = a->sign;
        } else {
            bi_sub_abs(&tmp, b, a);
            tmp.sign = b->sign;
        }
    }
    bi_copy(out, &tmp);
}

static inline void bi_sub(BigInt *out, const BigInt *a, const BigInt *b) {
    BigInt nb;
    bi_copy(&nb, b);
    nb.sign = -nb.sign;
    bi_add(out, a, &nb);
}

static inline void bi_shl(BigInt *out, const BigInt *a, int shift) {
    if (a->sign == 0 || shift == 0) {
        bi_copy(out, a);
        return;
    }
    int word_shift = shift / 64;
    int bit_shift = shift % 64;
    int new_len = a->len + word_shift + (bit_shift ? 1 : 0);
    if (new_len > BI_MAX_LIMBS) {
        bi_fail_overflow();
    }
    BigInt tmp;
    tmp.sign = a->sign;
    for (int i = 0; i < word_shift; i++) {
        tmp.limbs[i] = 0;
    }
    if (bit_shift == 0) {
        for (int i = 0; i < a->len; i++) {
            tmp.limbs[i + word_shift] = a->limbs[i];
        }
        tmp.len = a->len + word_shift;
    } else {
        uint64_t carry = 0;
        for (int i = 0; i < a->len; i++) {
            uint64_t w = a->limbs[i];
            tmp.limbs[i + word_shift] = (w << bit_shift) | carry;
            carry = w >> (64 - bit_shift);
        }
        tmp.limbs[a->len + word_shift] = carry;
        tmp.len = a->len + word_shift + 1;
    }
    bi_norm(&tmp);
    bi_copy(out, &tmp);
}

static inline void bi_shr(BigInt *out, const BigInt *a, int shift) {
    if (a->sign == 0 || shift == 0) {
        bi_copy(out, a);
        return;
    }
    int word_shift = shift / 64;
    int bit_shift = shift % 64;
    if (word_shift >= a->len) {
        bi_zero(out);
        return;
    }
    BigInt tmp;
    tmp.sign = a->sign;
    int n = a->len - word_shift;
    if (bit_shift == 0) {
        for (int i = 0; i < n; i++) {
            tmp.limbs[i] = a->limbs[i + word_shift];
        }
    } else {
        for (int i = 0; i < n; i++) {
            uint64_t lo = a->limbs[i + word_shift] >> bit_shift;
            uint64_t hi = (i + word_shift + 1 < a->len)
                              ? (a->limbs[i + word_shift + 1] << (64 - bit_shift))
                              : 0ULL;
            tmp.limbs[i] = lo | hi;
        }
    }
    tmp.len = n;
    bi_norm(&tmp);
    bi_copy(out, &tmp);
}

static inline void bi_mul(BigInt *out, const BigInt *a, const BigInt *b) {
    if (a->sign == 0 || b->sign == 0) {
        bi_zero(out);
        return;
    }
    if (a->len == 1 && b->len == 1) {
        __uint128_t prod = (__uint128_t)a->limbs[0] * (__uint128_t)b->limbs[0];
        out->sign = a->sign * b->sign;
        out->limbs[0] = (uint64_t)prod;
        uint64_t hi = (uint64_t)(prod >> 64);
        if (hi) {
            out->limbs[1] = hi;
            out->len = 2;
        } else {
            out->len = 1;
        }
        return;
    }
    int n = a->len + b->len;
    if (n > BI_MAX_LIMBS) {
        bi_fail_overflow();
    }
    BigInt tmp;
    tmp.sign = a->sign * b->sign;
    tmp.len = n;
    memset(tmp.limbs, 0, (size_t)n * sizeof(uint64_t));
    for (int i = 0; i < a->len; i++) {
        uint64_t carry = 0;
        uint64_t ai = a->limbs[i];
        for (int j = 0; j < b->len; j++) {
            __uint128_t cur = (__uint128_t)ai * (__uint128_t)b->limbs[j]
                              + tmp.limbs[i + j] + carry;
            tmp.limbs[i + j] = (uint64_t)cur;
            carry = (uint64_t)(cur >> 64);
        }
        tmp.limbs[i + b->len] += carry;
    }
    bi_norm(&tmp);
    bi_copy(out, &tmp);
}

/* Unsigned division: |a| = q * |b| + r, 0 <= r < |b|. Signs applied after. */
static inline void bi_divmod_abs(BigInt *q_out, BigInt *r_out,
                                 const BigInt *a, const BigInt *b) {
    if (b->sign == 0) {
        bi_fail_overflow();
    }
    int c = bi_cmp_abs(a, b);
    if (c < 0) {
        if (q_out) bi_zero(q_out);
        if (r_out) {
            bi_copy(r_out, a);
            if (r_out->len > 0) r_out->sign = 1;
        }
        return;
    }
    if (c == 0) {
        if (q_out) bi_from_u64(q_out, 1ULL);
        if (r_out) bi_zero(r_out);
        return;
    }
    if (b->len == 1) {
        uint64_t d = b->limbs[0];
        BigInt q;
        q.len = a->len;
        q.sign = 1;
        __uint128_t rem = 0;
        for (int i = a->len - 1; i >= 0; i--) {
            __uint128_t cur = (rem << 64) | a->limbs[i];
            q.limbs[i] = (uint64_t)(cur / d);
            rem = cur % d;
        }
        bi_norm(&q);
        if (q_out) bi_copy(q_out, &q);
        if (r_out) bi_from_u64(r_out, (uint64_t)rem);
        return;
    }
    /* Knuth-style bit-aligned shift-subtract (exact, simple, fast for <= 512 limbs). */
    BigInt rem, q;
    bi_zero(&rem);
    bi_copy(&rem, a);
    rem.sign = 1;
    bi_zero(&q);
    int abits = bi_bitlen(&rem);
    int bbits = bi_bitlen(b);
    int shift = abits - bbits;
    BigInt dshift;
    bi_shl(&dshift, b, shift);
    dshift.sign = 1;
    int qlen = (shift / 64) + 1;
    if (qlen > BI_MAX_LIMBS) {
        bi_fail_overflow();
    }
    memset(q.limbs, 0, (size_t)qlen * sizeof(uint64_t));
    q.len = qlen;
    q.sign = 1;
    for (int k = shift; k >= 0; k--) {
        if (bi_cmp_abs(&rem, &dshift) >= 0) {
            bi_sub_abs(&rem, &rem, &dshift);
            q.limbs[k / 64] |= (1ULL << (k % 64));
        }
        if (k > 0) {
            /* Right-shift dshift by 1 bit in place */
            uint64_t carry = 0;
            for (int i = dshift.len - 1; i >= 0; i--) {
                uint64_t w = dshift.limbs[i];
                dshift.limbs[i] = (w >> 1) | carry;
                carry = (w & 1ULL) << 63;
            }
            bi_norm(&dshift);
        }
    }
    bi_norm(&q);
    if (q_out) bi_copy(q_out, &q);
    if (r_out) bi_copy(r_out, &rem);
}

static inline void bi_div_exact(BigInt *q_out, const BigInt *a, const BigInt *b) {
    if (a->sign == 0) {
        bi_zero(q_out);
        return;
    }
    BigInt q, r;
    bi_divmod_abs(&q, &r, a, b);
    if (r.sign != 0) {
        bi_fail_overflow();
    }
    q.sign = a->sign * b->sign;
    bi_norm(&q);
    bi_copy(q_out, &q);
}

static inline void bi_gcd_abs(BigInt *out, const BigInt *a_in, const BigInt *b_in) {
    if (a_in->sign == 0) {
        bi_copy(out, b_in);
        if (out->sign < 0) out->sign = 1;
        return;
    }
    if (b_in->sign == 0) {
        bi_copy(out, a_in);
        if (out->sign < 0) out->sign = 1;
        return;
    }
    BigInt u, v;
    bi_copy(&u, a_in);
    bi_copy(&v, b_in);
    u.sign = 1;
    v.sign = 1;
    int uz = bi_ctz(&u);
    int vz = bi_ctz(&v);
    int k = (uz < vz) ? uz : vz;
    if (uz > 0) bi_shr(&u, &u, uz);
    if (vz > 0) bi_shr(&v, &v, vz);
    while (v.sign != 0) {
        BigInt r;
        bi_divmod_abs(NULL, &r, &u, &v);
        bi_copy(&u, &v);
        bi_copy(&v, &r);
        if (v.sign != 0) {
            int rz = bi_ctz(&v);
            if (rz > 0) bi_shr(&v, &v, rz);
        }
    }
    if (k > 0) {
        bi_shl(out, &u, k);
    } else {
        bi_copy(out, &u);
    }
    if (out->len > 0) out->sign = 1;
}

/*
 * Exact IEEE-754 binary64 bit-pattern unpack:
 * Represents finite value as exact dyadic rational mant * 2^exp.
 * Returns 1 if finite, 0 if NaN or Inf. Zero floating-point ops!
 */
typedef struct {
    int64_t mant;
    int exp;
} ExactDyadic;

static inline int unpack_f64_bits(uint64_t bits, ExactDyadic *out) {
    int neg = (int)((bits >> 63) & 1ULL);
    int biased_exp = (int)((bits >> 52) & 0x7FFULL);
    uint64_t frac = bits & ((1ULL << 52) - 1ULL);
    if (biased_exp == 0x7FF) {
        return 0; /* Inf or NaN */
    }
    if (biased_exp == 0) {
        if (frac == 0) {
            out->mant = 0;
            out->exp = 0;
            return 1;
        }
        /* Subnormal: frac * 2^(-1074) */
        int e = -1074;
        while ((frac & 1ULL) == 0) {
            frac >>= 1;
            e++;
        }
        out->mant = neg ? -(int64_t)frac : (int64_t)frac;
        out->exp = e;
        return 1;
    }
    uint64_t sig = (1ULL << 52) | frac;
    int e = biased_exp - 1023 - 52;
    while ((sig & 1ULL) == 0) {
        sig >>= 1;
        e++;
    }
    out->mant = neg ? -(int64_t)sig : (int64_t)sig;
    out->exp = e;
    return 1;
}

/* Compute exact dyadic diagonal shift e_i = -floor(0.5 * floor(log2(diag))) from raw bits. */
static inline int dyadic_shift_from_f64_bits(uint64_t bits) {
    ExactDyadic d;
    if (!unpack_f64_bits(bits, &d) || d.mant <= 0) {
        return 0;
    }
    uint64_t m = (uint64_t)d.mant;
    int top = 0;
    while ((m >> 1) > 0) {
        m >>= 1;
        top++;
    }
    int floor_log2 = d.exp + top;
    /* floor(floor_log2 / 2) for signed integers */
    int half = (floor_log2 >= 0) ? (floor_log2 / 2) : -((1 - floor_log2) / 2);
    return -half;
}

static inline void bi_from_dyadic_scaled(BigInt *out, ExactDyadic d, int add_exp) {
    if (d.mant == 0) {
        bi_zero(out);
        return;
    }
    int total_shift = d.exp + add_exp;
    if (total_shift < 0) {
        bi_fail_overflow();
    }
    bi_from_i64(out, d.mant);
    if (total_shift > 0) {
        bi_shl(out, out, total_shift);
    }
}

static inline int bi_max_int(int a, int b) {
    return (a > b) ? a : b;
}

/*
 * Exact zero-float 2D B-plane Mahalanobis gate from IEEE-754 binary64 bit patterns.
 * If use_dyadic != 0, applies exact Dyadic Graded Diagonal Congruence D = diag(2^e0, 2^e1)
 * BEFORE clearing binary exponents to integers.
 */
static inline ExactResult exact_mahalanobis2_bits(
    uint64_t a_bits, uint64_t b_bits, uint64_t c_bits,
    uint64_t x_bits, uint64_t y_bits, uint64_t tau2_bits,
    int use_dyadic
) {
    ExactResult res = {0, -1, 0, 0};
    ExactDyadic da, db, dc, dx, dy, dtau2;
    if (!unpack_f64_bits(a_bits, &da) || !unpack_f64_bits(b_bits, &db) ||
        !unpack_f64_bits(c_bits, &dc) || !unpack_f64_bits(x_bits, &dx) ||
        !unpack_f64_bits(y_bits, &dy) || !unpack_f64_bits(tau2_bits, &dtau2)) {
        return res;
    }
    res.ok = 1;
    if (da.mant <= 0 || dc.mant <= 0 || dtau2.mant < 0) {
        res.verdict = -1;
        return res;
    }
    int e0 = 0, e1 = 0;
    if (use_dyadic) {
        e0 = dyadic_shift_from_f64_bits(a_bits);
        e1 = dyadic_shift_from_f64_bits(c_bits);
    }
    /* Apply congruence exponents directly (zero arithmetic!) */
    if (da.mant != 0) da.exp += 2 * e0;
    if (db.mant != 0) db.exp += (e0 + e1);
    if (dc.mant != 0) dc.exp += 2 * e1;
    if (dx.mant != 0) dx.exp += e0;
    if (dy.mant != 0) dy.exp += e1;

    /* Common exponent for matrix entries (a, b, c) */
    int min_m_exp = da.exp;
    if (db.mant != 0 && db.exp < min_m_exp) min_m_exp = db.exp;
    if (dc.mant != 0 && dc.exp < min_m_exp) min_m_exp = dc.exp;
    int m_shift = -min_m_exp;

    BigInt A, B, C;
    bi_from_dyadic_scaled(&A, da, m_shift);
    bi_from_dyadic_scaled(&B, db, m_shift);
    bi_from_dyadic_scaled(&C, dc, m_shift);

    /* det = A * C - B * B (scaled by 2^(2 * m_shift)) */
    BigInt AC, BB, Det;
    bi_mul(&AC, &A, &C);
    bi_mul(&BB, &B, &B);
    bi_sub(&Det, &AC, &BB);

    int peak = bi_bitlen(&A);
    peak = bi_max_int(peak, bi_bitlen(&C));
    peak = bi_max_int(peak, bi_bitlen(&Det));
    res.max_pivot_bits = peak;

    if (Det.sign <= 0) {
        res.verdict = -1;
        return res;
    }
    if (dx.mant == 0 && dy.mant == 0) {
        res.verdict = 1; /* zero miss distance is always inside threshold >= 0 */
        return res;
    }

    /* Common exponent for vector entries (x, y) */
    int min_r_exp = (dx.mant != 0) ? dx.exp : dy.exp;
    if (dy.mant != 0 && dy.exp < min_r_exp) min_r_exp = dy.exp;
    int r_shift = -min_r_exp;

    BigInt X, Y;
    bi_from_dyadic_scaled(&X, dx, r_shift);
    bi_from_dyadic_scaled(&Y, dy, r_shift);

    /* Q = C*X^2 - 2*B*X*Y + A*Y^2 (scaled by 2^(m_shift + 2*r_shift)) */
    BigInt X2, Y2, XY, t1, t2, t3, Q;
    bi_mul(&X2, &X, &X);
    bi_mul(&Y2, &Y, &Y);
    bi_mul(&XY, &X, &Y);
    bi_mul(&t1, &C, &X2);
    bi_mul(&t2, &A, &Y2);
    bi_mul(&t3, &B, &XY);
    bi_shl(&t3, &t3, 1);
    bi_add(&Q, &t1, &t2);
    bi_sub(&Q, &Q, &t3);

    /*
     * True inequality: tau2 * det_true - Q_true >= 0
     * tau2_true = dtau2.mant * 2^(dtau2.exp)
     * det_true  = Det * 2^(-2 * m_shift)
     * Q_true    = Q   * 2^(-m_shift - 2 * r_shift)
     * So LHS has exponent E_L = dtau2.exp - 2 * m_shift
     * and RHS has exponent E_R = -m_shift - 2 * r_shift.
     */
    BigInt TauM, LHS, RHS;
    bi_from_i64(&TauM, dtau2.mant);
    bi_mul(&LHS, &TauM, &Det);
    bi_copy(&RHS, &Q);

    int E_L = dtau2.exp - 2 * m_shift;
    int E_R = -m_shift - 2 * r_shift;
    if (E_L > E_R) {
        bi_shl(&LHS, &LHS, E_L - E_R);
    } else if (E_R > E_L) {
        bi_shl(&RHS, &RHS, E_R - E_L);
    }
    int cmp = bi_cmp(&LHS, &RHS);
    res.verdict = (cmp >= 0) ? 1 : 0;
    return res;
}

/*
 * Exact 3x3 Bareiss Sylvester PSD check on BigInt matrix M[3][3] (symmetric).
 * Returns 1 if strictly PD (all 3 leading principal minors > 0), else 0.
 * Writes exact det(M) to det_out and updates peak_bits.
 */
static inline int exact_bareiss3_psd(const BigInt M[3][3], BigInt *det_out, int *peak_bits) {
    /* Pivot 1: a00 */
    int pk = bi_bitlen(&M[0][0]);
    if (M[0][0].sign <= 0) {
        if (det_out) bi_zero(det_out);
        if (peak_bits) *peak_bits = bi_max_int(*peak_bits, pk);
        return 0;
    }
    /* Bareiss step 1: 2x2 submatrix B[i][j] = M[0][0]*M[i][j] - M[i][0]*M[0][j] */
    BigInt B11, B12, B22, p1, p2;
    bi_mul(&p1, &M[0][0], &M[1][1]);
    bi_mul(&p2, &M[0][1], &M[0][1]);
    bi_sub(&B11, &p1, &p2);
    pk = bi_max_int(pk, bi_bitlen(&B11));

    bi_mul(&p1, &M[0][0], &M[1][2]);
    bi_mul(&p2, &M[0][1], &M[0][2]);
    bi_sub(&B12, &p1, &p2);
    pk = bi_max_int(pk, bi_bitlen(&B12));

    bi_mul(&p1, &M[0][0], &M[2][2]);
    bi_mul(&p2, &M[0][2], &M[0][2]);
    bi_sub(&B22, &p1, &p2);
    pk = bi_max_int(pk, bi_bitlen(&B22));

    /* Bareiss step 2: det3 = (B11 * B22 - B12^2) / M[0][0] (EXACT division!) */
    BigInt num, t1, t2, det3;
    bi_mul(&t1, &B11, &B22);
    bi_mul(&t2, &B12, &B12);
    bi_sub(&num, &t1, &t2);
    pk = bi_max_int(pk, bi_bitlen(&num));
    bi_div_exact(&det3, &num, &M[0][0]);
    pk = bi_max_int(pk, bi_bitlen(&det3));

    if (det_out) bi_copy(det_out, &det3);
    if (peak_bits) *peak_bits = bi_max_int(*peak_bits, pk);
    return (B11.sign > 0 && det3.sign > 0) ? 1 : 0;
}

/*
 * Standalone zero-float exact 3x3 Bareiss Sylvester PSD check from IEEE-754 bits.
 * Compares unscaled (use_dyadic=0) vs Dyadic-Graded Diagonal Congruence (use_dyadic=1).
 */
static inline ExactResult exact_bareiss3_psd_bits(
    const uint64_t S_bits[3][3],
    int use_dyadic
) {
    ExactResult res = {0, -1, 0, 0};
    ExactDyadic dS[3][3];
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            if (!unpack_f64_bits(S_bits[i][j], &dS[i][j])) return res;
        }
    }
    res.ok = 1;
    int e[3] = {0, 0, 0};
    if (use_dyadic) {
        for (int i = 0; i < 3; i++) {
            if (dS[i][i].mant <= 0) {
                res.verdict = 0;
                return res;
            }
            e[i] = dyadic_shift_from_f64_bits(S_bits[i][i]);
        }
    }
    int has_m = 0;
    int min_m_exp = 0;
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            if (dS[i][j].mant != 0) {
                dS[i][j].exp += (e[i] + e[j]);
                if (!has_m || dS[i][j].exp < min_m_exp) {
                    min_m_exp = dS[i][j].exp;
                    has_m = 1;
                }
            }
        }
    }
    if (!has_m) {
        res.verdict = 0;
        return res;
    }
    int m_shift = -min_m_exp;
    BigInt M[3][3];
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            bi_from_dyadic_scaled(&M[i][j], dS[i][j], m_shift);
        }
    }
    int peak = 0;
    BigInt det;
    res.verdict = exact_bareiss3_psd(M, &det, &peak);
    res.max_pivot_bits = peak;
    return res;
}

/* Exact 3x3 symmetric determinant & r^T adj(M) r in BigInt */
static inline void exact_sym3_det_and_adjquad(
    const BigInt M[3][3], const BigInt r[3],
    BigInt *det_out, BigInt *q_out
) {
    BigInt m00, m11, m22, m01, m02, m12, t1, t2;
    /* Cofactors of symmetric 3x3 matrix M:
     * C00 = M11*M22 - M12^2
     * C11 = M00*M22 - M02^2
     * C22 = M00*M11 - M01^2
     * C01 = M02*M12 - M01*M22
     * C02 = M01*M12 - M02*M11
     * C12 = M01*M02 - M00*M12
     */
    bi_mul(&t1, &M[1][1], &M[2][2]); bi_mul(&t2, &M[1][2], &M[1][2]); bi_sub(&m00, &t1, &t2);
    bi_mul(&t1, &M[0][0], &M[2][2]); bi_mul(&t2, &M[0][2], &M[0][2]); bi_sub(&m11, &t1, &t2);
    bi_mul(&t1, &M[0][0], &M[1][1]); bi_mul(&t2, &M[0][1], &M[0][1]); bi_sub(&m22, &t1, &t2);
    bi_mul(&t1, &M[0][2], &M[1][2]); bi_mul(&t2, &M[0][1], &M[2][2]); bi_sub(&m01, &t1, &t2);
    bi_mul(&t1, &M[0][1], &M[1][2]); bi_mul(&t2, &M[0][2], &M[1][1]); bi_sub(&m02, &t1, &t2);
    bi_mul(&t1, &M[0][1], &M[0][2]); bi_mul(&t2, &M[0][0], &M[1][2]); bi_sub(&m12, &t1, &t2);

    /* det = M00*C00 + M01*C01 + M02*C02 */
    BigInt d0, d1, d2, dsum;
    bi_mul(&d0, &M[0][0], &m00);
    bi_mul(&d1, &M[0][1], &m01);
    bi_mul(&d2, &M[0][2], &m02);
    bi_add(&dsum, &d0, &d1);
    bi_add(det_out, &dsum, &d2);

    /* Q = r0^2*C00 + r1^2*C11 + r2^2*C22 + 2*(r0*r1*C01 + r0*r2*C02 + r1*r2*C12) */
    BigInt r00, r11, r22, r01, r02, r12, qacc, term;
    bi_mul(&r00, &r[0], &r[0]); bi_mul(&r11, &r[1], &r[1]); bi_mul(&r22, &r[2], &r[2]);
    bi_mul(&r01, &r[0], &r[1]); bi_mul(&r02, &r[0], &r[2]); bi_mul(&r12, &r[1], &r[2]);

    bi_zero(&qacc);
    bi_mul(&term, &r00, &m00); bi_add(&qacc, &qacc, &term);
    bi_mul(&term, &r11, &m11); bi_add(&qacc, &qacc, &term);
    bi_mul(&term, &r22, &m22); bi_add(&qacc, &qacc, &term);

    BigInt off;
    bi_zero(&off);
    bi_mul(&term, &r01, &m01); bi_add(&off, &off, &term);
    bi_mul(&term, &r02, &m02); bi_add(&off, &off, &term);
    bi_mul(&term, &r12, &m12); bi_add(&off, &off, &term);
    bi_shl(&off, &off, 1);
    bi_add(q_out, &qacc, &off);
}

/* Degree-<=4 exact BigInt polynomial for Sturm root counting on (0, 1) */
typedef struct {
    int deg; /* -1 for zero poly, else 0..4 */
    BigInt c[5];
} Poly4;

static inline void poly4_norm(Poly4 *p) {
    while (p->deg >= 0 && bi_is_zero(&p->c[p->deg])) {
        p->deg--;
    }
}

static inline void poly4_prim(Poly4 *p) {
    poly4_norm(p);
    if (p->deg < 0) return;
    BigInt g;
    bi_zero(&g);
    for (int i = 0; i <= p->deg; i++) {
        if (!bi_is_zero(&p->c[i])) {
            bi_gcd_abs(&g, &g, &p->c[i]);
        }
    }
    if (g.sign > 0 && !(g.len == 1 && g.limbs[0] == 1ULL)) {
        for (int i = 0; i <= p->deg; i++) {
            if (!bi_is_zero(&p->c[i])) {
                bi_div_exact(&p->c[i], &p->c[i], &g);
            }
        }
    }
}

static inline int poly4_sign_at_0(const Poly4 *p) {
    if (p->deg < 0) return 0;
    return p->c[0].sign;
}

static inline int poly4_sign_at_1(const Poly4 *p) {
    if (p->deg < 0) return 0;
    BigInt acc;
    bi_zero(&acc);
    for (int i = 0; i <= p->deg; i++) {
        bi_add(&acc, &acc, &p->c[i]);
    }
    return acc.sign;
}

/* Positive-multiplier pseudo-remainder R of A mod B (deg(A) >= deg(B) >= 1) */
static inline void poly4_neg_prem_pos(Poly4 *out, const Poly4 *A, const Poly4 *B) {
    Poly4 rem;
    rem.deg = A->deg;
    for (int i = 0; i <= A->deg; i++) bi_copy(&rem.c[i], &A->c[i]);

    BigInt b_lc_abs;
    bi_copy(&b_lc_abs, &B->c[B->deg]);
    int b_sign = b_lc_abs.sign;
    b_lc_abs.sign = 1; /* strictly positive multiplier! */

    while (rem.deg >= B->deg && rem.deg >= 0) {
        int shift = rem.deg - B->deg;
        BigInt lead;
        bi_copy(&lead, &rem.c[rem.deg]);
        if (b_sign < 0) bi_neg_inplace(&lead);
        /* rem = b_lc_abs * rem - lead * x^shift * B */
        for (int i = 0; i <= rem.deg; i++) {
            BigInt prod;
            bi_mul(&prod, &rem.c[i], &b_lc_abs);
            bi_copy(&rem.c[i], &prod);
        }
        for (int j = 0; j <= B->deg; j++) {
            BigInt subterm;
            bi_mul(&subterm, &lead, &B->c[j]);
            bi_sub(&rem.c[j + shift], &rem.c[j + shift], &subterm);
        }
        poly4_norm(&rem);
    }
    /* Negate for Sturm sequence and take primitive part */
    for (int i = 0; i <= rem.deg; i++) {
        bi_neg_inplace(&rem.c[i]);
    }
    poly4_prim(&rem);
    out->deg = rem.deg;
    for (int i = 0; i <= rem.deg; i++) bi_copy(&out->c[i], &rem.c[i]);
}

static inline int count_sign_changes(const int *signs, int n) {
    int prev = 0;
    int changes = 0;
    for (int i = 0; i < n; i++) {
        if (signs[i] == 0) continue;
        if (prev != 0 && signs[i] != prev) {
            changes++;
        }
        prev = signs[i];
    }
    return changes;
}

static inline int sturm_roots_01(const Poly4 *F_in) {
    Poly4 chain[6];
    chain[0].deg = F_in->deg;
    for (int i = 0; i <= F_in->deg; i++) bi_copy(&chain[0].c[i], &F_in->c[i]);
    poly4_prim(&chain[0]);
    if (chain[0].deg <= 0) {
        return 0;
    }
    /* Derivative S1 = F' */
    chain[1].deg = chain[0].deg - 1;
    for (int i = 1; i <= chain[0].deg; i++) {
        BigInt factor;
        bi_from_i64(&factor, (int64_t)i);
        bi_mul(&chain[1].c[i - 1], &chain[0].c[i], &factor);
    }
    poly4_prim(&chain[1]);
    int n_chain = 2;
    while (chain[n_chain - 1].deg > 0 && n_chain < 6) {
        poly4_neg_prem_pos(&chain[n_chain], &chain[n_chain - 2], &chain[n_chain - 1]);
        if (chain[n_chain].deg < 0) {
            break;
        }
        n_chain++;
    }
    int s0[6], s1[6];
    for (int i = 0; i < n_chain; i++) {
        s0[i] = poly4_sign_at_0(&chain[i]);
        s1[i] = poly4_sign_at_1(&chain[i]);
    }
    return count_sign_changes(s0, n_chain) - count_sign_changes(s1, n_chain);
}

/*
 * Exact zero-float 3D Rimon-Boyd / Alfano Ellipsoid-Overlap Certificate from IEEE-754 bits.
 * S1[3][3], S2[3][3] symmetric 3x3 covariances; r[3] separation vector.
 * If use_dyadic != 0, applies S3-equivariant Dyadic Graded Diagonal Congruence from S1 + S2
 * BEFORE clearing binary exponents to integers.
 *
 * Returns verdict:
 *   -1 = NON_PD (either S1 or S2 fails exact 3x3 Sylvester/Bareiss PD)
 *    1 = OVERLAP / TANGENT (ALERT: max_{lambda in (0,1)} K(lambda) <= 1, i.e., Sturm roots <= 1)
 *    0 = STRICTLY SEPARATED (CLEAR: max_{lambda in (0,1)} K(lambda) > 1, i.e., Sturm roots == 2)
 */
static inline ExactResult exact_ellipsoid3_bits(
    const uint64_t S1_bits[3][3],
    const uint64_t S2_bits[3][3],
    const uint64_t r_bits[3],
    int use_dyadic
) {
    ExactResult res = {0, -1, 0, 0};
    ExactDyadic dS1[3][3], dS2[3][3], dr[3];
    for (int i = 0; i < 3; i++) {
        if (!unpack_f64_bits(r_bits[i], &dr[i])) return res;
        for (int j = 0; j < 3; j++) {
            if (!unpack_f64_bits(S1_bits[i][j], &dS1[i][j])) return res;
            if (!unpack_f64_bits(S2_bits[i][j], &dS2[i][j])) return res;
        }
    }
    res.ok = 1;
    int e[3] = {0, 0, 0};
    if (use_dyadic) {
        for (int i = 0; i < 3; i++) {
            /* Compute exact floor(log2(S1[i][i] + S2[i][i])) without floats */
            if (dS1[i][i].mant <= 0 || dS2[i][i].mant <= 0) {
                res.verdict = -1;
                return res;
            }
            int min_e = (dS1[i][i].exp < dS2[i][i].exp) ? dS1[i][i].exp : dS2[i][i].exp;
            BigInt v1, v2, vsum;
            bi_from_dyadic_scaled(&v1, dS1[i][i], -min_e);
            bi_from_dyadic_scaled(&v2, dS2[i][i], -min_e);
            bi_add(&vsum, &v1, &v2);
            int floor_log2 = min_e + bi_bitlen(&vsum) - 1;
            int half = (floor_log2 >= 0) ? (floor_log2 / 2) : -((1 - floor_log2) / 2);
            e[i] = -half;
        }
    }
    /* Apply diagonal congruence D = diag(2^e0, 2^e1, 2^e2) */
    int has_m = 0;
    int min_m_exp = 0;
    for (int i = 0; i < 3; i++) {
        if (dr[i].mant != 0) dr[i].exp += e[i];
        for (int j = 0; j < 3; j++) {
            if (dS1[i][j].mant != 0) {
                dS1[i][j].exp += (e[i] + e[j]);
                if (!has_m || dS1[i][j].exp < min_m_exp) {
                    min_m_exp = dS1[i][j].exp;
                    has_m = 1;
                }
            }
            if (dS2[i][j].mant != 0) {
                dS2[i][j].exp += (e[i] + e[j]);
                if (!has_m || dS2[i][j].exp < min_m_exp) {
                    min_m_exp = dS2[i][j].exp;
                    has_m = 1;
                }
            }
        }
    }
    if (!has_m) {
        res.verdict = -1;
        return res;
    }
    int m_shift = -min_m_exp;
    BigInt M1[3][3], M2[3][3];
    for (int i = 0; i < 3; i++) {
        for (int j = 0; j < 3; j++) {
            bi_from_dyadic_scaled(&M1[i][j], dS1[i][j], m_shift);
            bi_from_dyadic_scaled(&M2[i][j], dS2[i][j], m_shift);
        }
    }
    /* Step 1: Exact 3x3 Bareiss Sylvester PSD check on M1 and M2 */
    int peak_bits = 0;
    BigInt det1, det2;
    int pd1 = exact_bareiss3_psd(M1, &det1, &peak_bits);
    int pd2 = exact_bareiss3_psd(M2, &det2, &peak_bits);
    res.max_pivot_bits = peak_bits;
    if (!pd1 || !pd2) {
        res.verdict = -1;
        return res;
    }
    /* Check r == 0 -> trivial overlap (origin in both ellipsoids) */
    if (dr[0].mant == 0 && dr[1].mant == 0 && dr[2].mant == 0) {
        res.verdict = 1;
        res.sturm_roots = 0;
        return res;
    }
    int has_r = 0;
    int min_r_exp = 0;
    for (int i = 0; i < 3; i++) {
        if (dr[i].mant != 0 && (!has_r || dr[i].exp < min_r_exp)) {
            min_r_exp = dr[i].exp;
            has_r = 1;
        }
    }
    int r_shift = -min_r_exp;
    BigInt R[3];
    for (int i = 0; i < 3; i++) {
        bi_from_dyadic_scaled(&R[i], dr[i], r_shift);
    }

    /*
     * Build exact degree-<=4 polynomial:
     *   F(lam) = lam*(1-lam) * R^T adj(P(lam)) R * 2^(E_Q) - det(P(lam)) * 2^(E_D)
     * where P(lam) = lam*M1 + (1-lam)*M2 = M2 + lam*(M1 - M2).
     * Note:
     *   true P(lam) = 2^(-m_shift) * P_int(lam)
     *   true R      = 2^(-r_shift) * R_int
     *   true r^T adj(P) r = 2^(-2*m_shift - 2*r_shift) * Q_int(lam)
     *   true det(P)       = 2^(-3*m_shift) * D_int(lam)
     * So we scale Q_int by 2^(m_shift - 2*r_shift) relative to D_int!
     *
     * Compute exact polynomial coefficients via exact integer evaluation at
     * lam in {-2, -1, 0, 1, 2} and exact integer divided-difference / Vandermonde inversion
     * (denominator is 24 -> multiply values by 24 first or divide cleanly at end; all exact!).
     */
    const int64_t pts[5] = {-2, -1, 0, 1, 2};
    BigInt vals[5];
    int rel_exp = m_shift - 2 * r_shift; /* Q_int gets * 2^rel_exp vs D_int */

    for (int p = 0; p < 5; p++) {
        int64_t lam = pts[p];
        int64_t oml = 1 - lam;
        BigInt Blam, Boml;
        bi_from_i64(&Blam, lam);
        bi_from_i64(&Boml, oml);
        BigInt Pmat[3][3];
        for (int i = 0; i < 3; i++) {
            for (int j = 0; j < 3; j++) {
                BigInt t1, t2;
                bi_mul(&t1, &Blam, &M1[i][j]);
                bi_mul(&t2, &Boml, &M2[i][j]);
                bi_add(&Pmat[i][j], &t1, &t2);
            }
        }
        BigInt Dval, Qval;
        exact_sym3_det_and_adjquad(Pmat, R, &Dval, &Qval);
        BigInt lam_oml, qterm;
        bi_from_i64(&lam_oml, lam * oml);
        bi_mul(&qterm, &lam_oml, &Qval);
        if (rel_exp > 0) {
            bi_shl(&qterm, &qterm, rel_exp);
        } else if (rel_exp < 0) {
            bi_shl(&Dval, &Dval, -rel_exp);
        }
        bi_sub(&vals[p], &qterm, &Dval);
    }

    /*
     * Exact closed-form Vandermonde inverse at {-2, -1, 0, 1, 2} (scaled by 24 > 0):
     * Let v_m2 = vals[0], v_m1 = vals[1], v_0 = vals[2], v_1 = vals[3], v_2 = vals[4].
     * 24*c0 = 24*v_0
     * 24*c1 = 2*v_m2 - 16*v_m1 + 16*v_1 - 2*v_2
     * 24*c2 = -v_m2 + 16*v_m1 - 30*v_0 + 16*v_1 - v_2
     * 24*c3 = -2*v_m2 + 4*v_m1 - 4*v_1 + 2*v_2
     * 24*c4 = v_m2 - 4*v_m1 + 6*v_0 - 4*v_1 + v_2
     * (Check: multiplying F by +24 preserves all signs & roots identically!)
     */
    const int64_t W[5][5] = {
        {  0,   0,  24,   0,  0},
        {  2, -16,   0,  16, -2},
        { -1,  16, -30,  16, -1},
        { -2,   4,   0,  -4,  2},
        {  1,  -4,   6,  -4,  1}
    };
    Poly4 Fpoly;
    Fpoly.deg = 4;
    for (int k = 0; k < 5; k++) {
        bi_zero(&Fpoly.c[k]);
        for (int p = 0; p < 5; p++) {
            if (W[k][p] == 0) continue;
            BigInt w, prod;
            bi_from_i64(&w, W[k][p]);
            bi_mul(&prod, &w, &vals[p]);
            bi_add(&Fpoly.c[k], &Fpoly.c[k], &prod);
        }
    }
    poly4_norm(&Fpoly);
    int n_roots = sturm_roots_01(&Fpoly);
    res.sturm_roots = n_roots;
    /* Strictly separated iff 2 distinct roots in (0, 1); overlap/tangent iff <= 1 */
    res.verdict = (n_roots == 2) ? 0 : 1;
    return res;
}

#endif /* ORBITAL_EXACT_BIGINT_H */
