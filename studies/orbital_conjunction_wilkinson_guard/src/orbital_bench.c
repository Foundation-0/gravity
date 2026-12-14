/*
 * Standalone ISO C11 benchmark, 5-method verifier, Bareiss bit-width/speedup harness,
 * and deterministic parity emitter for LEO orbital conjunction screening.
 *
 * Build modes:
 *   gcc -std=c11 -O2 -Wall -Wextra -Werror -o orbital_bench src/orbital_bench.c -lm
 *   gcc -std=c11 -O1 -g -fsanitize=address,undefined -fno-omit-frame-pointer \
 *       -Wall -Wextra -Werror -o orbital_bench_asan src/orbital_bench.c -lm
 */

/* Compile with -ffp-contract=off so explicit fma() controls contraction cleanly. */
#if defined(__clang__)
#pragma STDC FP_CONTRACT OFF
#endif
#define _POSIX_C_SOURCE 200809L

#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "exact_bigint.h"
#include "orbital_guard.h"

#define BASE_SEED 2026121401ULL
#define N_BUCKET 1000

/* ================= Deterministic SplitMix64 (bit-identical in Python) ================= */

static inline uint64_t sm64_next(uint64_t *st) {
    uint64_t z = (*st += 0x9e3779b97f4a7c15ULL);
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);
}

static inline double sm64_u01(uint64_t *st) {
    return (double)(sm64_next(st) >> 11) * (1.0 / 9007199254740992.0);
}

/* ================= Minimal SHA-256 (self-contained, zero external deps) ================= */

typedef struct {
    uint32_t h[8];
    uint64_t bitlen;
    uint8_t buf[64];
    size_t buflen;
} Sha256Ctx;

static const uint32_t SHA256_K[64] = {
    0x428a2f98u, 0x71374491u, 0xb5c0fbcfu, 0xe9b5dba5u, 0x3956c25bu, 0x59f111f1u, 0x923f82a4u, 0xab1c5ed5u,
    0xd807aa98u, 0x12835b01u, 0x243185beu, 0x550c7dc3u, 0x72be5d74u, 0x80deb1feu, 0x9bdc06a7u, 0xc19bf174u,
    0xe49b69c1u, 0xefbe4786u, 0x0fc19dc6u, 0x240ca1ccu, 0x2de92c6fu, 0x4a7484aau, 0x5cb0a9dcu, 0x76f988dau,
    0x983e5152u, 0xa831c66du, 0xb00327c8u, 0xbf597fc7u, 0xc6e00bf3u, 0xd5a79147u, 0x06ca6351u, 0x14292967u,
    0x27b70a85u, 0x2e1b2138u, 0x4d2c6dfcu, 0x53380d13u, 0x650a7354u, 0x766a0abbu, 0x81c2c92eu, 0x92722c85u,
    0xa2bfe8a1u, 0xa81a664bu, 0xc24b8b70u, 0xc76c51a3u, 0xd192e819u, 0xd6990624u, 0xf40e3585u, 0x106aa070u,
    0x19a4c116u, 0x1e376c08u, 0x2748774cu, 0x34b0bcb5u, 0x391c0cb3u, 0x4ed8aa4au, 0x5b9cca4fu, 0x682e6ff3u,
    0x748f82eeu, 0x78a5636fu, 0x84c87814u, 0x8cc70208u, 0x90befffau, 0xa4506cebu, 0xbef9a3f7u, 0xc67178f2u
};

static inline uint32_t rotr32(uint32_t x, uint32_t n) {
    return (x >> n) | (x << (32u - n));
}

static void sha256_compress(Sha256Ctx *ctx, const uint8_t block[64]) {
    uint32_t w[64];
    for (int i = 0; i < 16; i++) {
        w[i] = ((uint32_t)block[4 * i] << 24) |
               ((uint32_t)block[4 * i + 1] << 16) |
               ((uint32_t)block[4 * i + 2] << 8) |
               ((uint32_t)block[4 * i + 3]);
    }
    for (int i = 16; i < 64; i++) {
        uint32_t s0 = rotr32(w[i - 15], 7) ^ rotr32(w[i - 15], 18) ^ (w[i - 15] >> 3);
        uint32_t s1 = rotr32(w[i - 2], 17) ^ rotr32(w[i - 2], 19) ^ (w[i - 2] >> 10);
        w[i] = w[i - 16] + s0 + w[i - 7] + s1;
    }
    uint32_t a = ctx->h[0], b = ctx->h[1], c = ctx->h[2], d = ctx->h[3];
    uint32_t e = ctx->h[4], f = ctx->h[5], g = ctx->h[6], h = ctx->h[7];
    for (int i = 0; i < 64; i++) {
        uint32_t S1 = rotr32(e, 6) ^ rotr32(e, 11) ^ rotr32(e, 25);
        uint32_t ch = (e & f) ^ ((~e) & g);
        uint32_t t1 = h + S1 + ch + SHA256_K[i] + w[i];
        uint32_t S0 = rotr32(a, 2) ^ rotr32(a, 13) ^ rotr32(a, 22);
        uint32_t maj = (a & b) ^ (a & c) ^ (b & c);
        uint32_t t2 = S0 + maj;
        h = g; g = f; f = e; e = d + t1;
        d = c; c = b; b = a; a = t1 + t2;
    }
    ctx->h[0] += a; ctx->h[1] += b; ctx->h[2] += c; ctx->h[3] += d;
    ctx->h[4] += e; ctx->h[5] += f; ctx->h[6] += g; ctx->h[7] += h;
}

static void sha256_init(Sha256Ctx *ctx) {
    ctx->h[0] = 0x6a09e667u; ctx->h[1] = 0xbb67ae85u;
    ctx->h[2] = 0x3c6ef372u; ctx->h[3] = 0xa54ff53au;
    ctx->h[4] = 0x510e527fu; ctx->h[5] = 0x9b05688cu;
    ctx->h[6] = 0x1f83d9abu; ctx->h[7] = 0x5be0cd19u;
    ctx->bitlen = 0;
    ctx->buflen = 0;
}

static void sha256_update(Sha256Ctx *ctx, const void *data, size_t len) {
    const uint8_t *p = (const uint8_t *)data;
    for (size_t i = 0; i < len; i++) {
        ctx->buf[ctx->buflen++] = p[i];
        if (ctx->buflen == 64) {
            sha256_compress(ctx, ctx->buf);
            ctx->bitlen += 512;
            ctx->buflen = 0;
        }
    }
}

static void sha256_final_hex(Sha256Ctx *ctx, char hex_out[65]) {
    uint64_t total_bits = ctx->bitlen + (uint64_t)ctx->buflen * 8ULL;
    ctx->buf[ctx->buflen++] = 0x80;
    if (ctx->buflen > 56) {
        while (ctx->buflen < 64) ctx->buf[ctx->buflen++] = 0;
        sha256_compress(ctx, ctx->buf);
        ctx->buflen = 0;
    }
    while (ctx->buflen < 56) ctx->buf[ctx->buflen++] = 0;
    for (int i = 7; i >= 0; i--) {
        ctx->buf[ctx->buflen++] = (uint8_t)((total_bits >> (8 * i)) & 0xFFu);
    }
    sha256_compress(ctx, ctx->buf);
    static const char HEX[] = "0123456789abcdef";
    for (int i = 0; i < 8; i++) {
        for (int j = 7; j >= 0; j--) {
            hex_out[i * 8 + (7 - j)] = HEX[(ctx->h[i] >> (4 * j)) & 0xFu];
        }
    }
    hex_out[64] = '\0';
}

/* ================= Encounter Structures & Generators ================= */

typedef struct {
    double a, b, c, x, y, tau2;
} Case2D;

typedef struct {
    double S1[3][3];
    double S2[3][3];
    double r[3];
} Case3D;

static void hash_f64(Sha256Ctx *ctx, double v) {
    uint64_t bits = f64_to_bits(v);
    uint8_t le[8];
    for (int i = 0; i < 8; i++) le[i] = (uint8_t)((bits >> (8 * i)) & 0xFFu);
    sha256_update(ctx, le, 8);
}

/* Bucket A: Ultra-anisotropic LEO B-plane near-threshold grazing (kappa in [1e10, 1e16]) */
static void gen_bucket_A(Case2D out[N_BUCKET]) {
    uint64_t st = BASE_SEED + 101ULL;
    for (int i = 0; i < N_BUCKET; i++) {
        int exp_T = 17 + (int)(sm64_next(&st) % 10ULL); /* 2^17..2^26 => kappa ~ 1e10..1e16 */
        double mT = 1.0 + sm64_u01(&st);
        double mR = 1.0 + sm64_u01(&st);
        double sT = ldexp(mT, exp_T);
        double sR = mR;
        double rho = -0.95 + 1.90 * sm64_u01(&st);
        double a = sT * sT;
        double c = sR * sR;
        double b = rho * sT * sR;
        double tau2 = (double)(1 + (int)(sm64_next(&st) % 16ULL));

        /* Place miss vector right at grazing Mahalanobis boundary (delta in [2^-53, 2^-47]) */
        double u_ang = -0.98 + 1.96 * sm64_u01(&st);
        double s_orth = sqrt(1.0 - rho * rho);
        double v_ang = sqrt(1.0 - u_ang * u_ang);
        if (sm64_next(&st) & 1ULL) v_ang = -v_ang;

        int exp_del = 48 + (int)(sm64_next(&st) % 6ULL); /* delta in [2^-53, 2^-48] */
        double delta = ldexp(1.0 + sm64_u01(&st), -exp_del);
        double scale_r = sqrt(tau2) * ((i & 1) ? (1.0 + delta) : (1.0 - delta));
        double u = scale_r * u_ang;
        double v = scale_r * v_ang;

        double x = sT * u;
        double y = sR * (rho * u + s_orth * v);

        /* Half swapped so axis orientation is balanced */
        if (i & 2) {
            out[i].a = c; out[i].b = b; out[i].c = a;
            out[i].x = y; out[i].y = x; out[i].tau2 = tau2;
        } else {
            out[i].a = a; out[i].b = b; out[i].c = c;
            out[i].x = x; out[i].y = y; out[i].tau2 = tau2;
        }
    }
}

/* Bucket B: Near-collinear / near-singular rotated B-plane covariance (Cholesky breakdown / FN regime) */
static void gen_bucket_B(Case2D out[N_BUCKET]) {
    uint64_t st = BASE_SEED + 202ULL;
    for (int i = 0; i < N_BUCKET; i++) {
        /* Rational Pythagorean rotation with slope t = p/q in [0.3, 0.85] */
        int q_i = 100 + (int)(sm64_next(&st) % 200ULL);
        int p_i = (q_i * (30 + (int)(sm64_next(&st) % 55ULL))) / 100;
        double dp = (double)p_i, dq = (double)q_i;
        double denom = dq * dq + dp * dp;
        double ct = (dq * dq - dp * dp) / denom;
        double st_s = (2.0 * dp * dq) / denom;
        if (sm64_next(&st) & 1ULL) st_s = -st_s;

        /* Ultra-anisotropic rotated covariance: lam1 in [2^49, 2^55] (~5.6e14..3.6e16), lam2 in [0.5, 2.0] */
        int exp_l1 = 49 + (int)(sm64_next(&st) % 7ULL);
        double lam1 = ldexp(1.0 + sm64_u01(&st), exp_l1);
        double lam2 = 0.5 + 1.5 * sm64_u01(&st);

        double a = lam1 * (ct * ct) + lam2 * (st_s * st_s);
        double c = lam1 * (st_s * st_s) + lam2 * (ct * ct);
        double b = (lam1 - lam2) * ct * st_s;

        /* Guarantee strict exact PD in binary64 (bump c by minimal ULPs if rounded <= 0) */
        for (int tries = 0; tries < 32; tries++) {
            ExactResult chk = exact_mahalanobis2_bits(
                f64_to_bits(a), f64_to_bits(b), f64_to_bits(c),
                f64_to_bits(0.0), f64_to_bits(0.0), f64_to_bits(1.0), 1
            );
            if (chk.verdict >= 0) break;
            c = nextafter(c, INFINITY);
        }

        double tau2 = (double)(1 + (int)(sm64_next(&st) % 9ULL));
        /* Place miss vector along major + minor axes: 60% inside (true collision!), 40% outside */
        double s1 = sqrt(lam1);
        double s2 = sqrt(lam2);
        double target_norm = (i % 5 < 3) ? (0.4 + 0.55 * sm64_u01(&st))
                                         : (1.05 + 0.60 * sm64_u01(&st));
        double u_ang = -0.95 + 1.90 * sm64_u01(&st);
        double v_ang = sqrt(1.0 - u_ang * u_ang);
        if (sm64_next(&st) & 1ULL) v_ang = -v_ang;
        double u1 = sqrt(tau2) * target_norm * u_ang * s1;
        double u2 = sqrt(tau2) * target_norm * v_ang * s2;

        double x = ct * u1 - st_s * u2;
        double y = st_s * u1 + ct * u2;

        out[i].a = a; out[i].b = b; out[i].c = c;
        out[i].x = x; out[i].y = y; out[i].tau2 = tau2;
    }
}

/* Helper: exact rational unit-quaternion rotation Q in SO(3) */
static void make_rat_so3(uint64_t *st, double Q[3][3], int small_tilt) {
    double w, x, y, z;
    if (small_tilt) {
        w = 256.0;
        x = (double)((int)(sm64_next(st) % 11ULL) - 5);
        y = (double)((int)(sm64_next(st) % 11ULL) - 5);
        z = (double)((int)(sm64_next(st) % 11ULL) - 5);
    } else {
        w = (double)(1 + (int)(sm64_next(st) % 9ULL));
        x = (double)((int)(sm64_next(st) % 17ULL) - 8);
        y = (double)((int)(sm64_next(st) % 17ULL) - 8);
        z = (double)((int)(sm64_next(st) % 17ULL) - 8);
    }
    double n = w * w + x * x + y * y + z * z;
    Q[0][0] = (w * w + x * x - y * y - z * z) / n;
    Q[0][1] = (2.0 * (x * y - w * z)) / n;
    Q[0][2] = (2.0 * (x * z + w * y)) / n;
    Q[1][0] = (2.0 * (x * y + w * z)) / n;
    Q[1][1] = (w * w - x * x + y * y - z * z) / n;
    Q[1][2] = (2.0 * (y * z - w * x)) / n;
    Q[2][0] = (2.0 * (x * z - w * y)) / n;
    Q[2][1] = (2.0 * (y * z + w * x)) / n;
    Q[2][2] = (w * w - x * x - y * y + z * z) / n;
}

static void make_cov3(const double Q[3][3], const double lams[3], double S[3][3]) {
    for (int i = 0; i < 3; i++) {
        for (int j = i; j < 3; j++) {
            double acc = 0.0;
            for (int k = 0; k < 3; k++) {
                acc += lams[k] * Q[i][k] * Q[j][k];
            }
            S[i][j] = acc;
            S[j][i] = acc;
        }
    }
}

/* Bucket C: 3D rotated high-eccentricity ellipsoid-overlap pencil (S3 invariance) */
static void gen_bucket_C(Case3D out[N_BUCKET]) {
    uint64_t st = BASE_SEED + 303ULL;
    for (int i = 0; i < N_BUCKET; i++) {
        int sub_ric = (i < N_BUCKET / 2);
        double Q1[3][3], Q2[3][3];
        double l1[3], l2[3];
        if (sub_ric) {
            /* Sub-bucket C1: LEO RIC-oriented ultra-anisotropic (kappa ~ 1e10..1e15) */
            /* Diagonal axis alignment + realistic small off-axis correlation (rho_ij) */
            int eT1 = 17 + (int)(sm64_next(&st) % 7ULL); /* 2^17..2^23 => var ~ 1.7e10..7e13 */
            int eC1 = 5 + (int)(sm64_next(&st) % 5ULL);  /* 2^5..2^9 */
            double sT1 = ldexp(1.0 + sm64_u01(&st), eT1);
            double sC1 = ldexp(1.0 + sm64_u01(&st), eC1);
            double sR1 = 1.0 + sm64_u01(&st);
            double r01 = -0.5 + sm64_u01(&st);
            double r02 = -0.4 + 0.8 * sm64_u01(&st);
            double r12 = -0.4 + 0.8 * sm64_u01(&st);
            out[i].S1[0][0] = sT1 * sT1;
            out[i].S1[1][1] = sC1 * sC1;
            out[i].S1[2][2] = sR1 * sR1;
            out[i].S1[0][1] = out[i].S1[1][0] = r01 * sT1 * sC1;
            out[i].S1[0][2] = out[i].S1[2][0] = r02 * sT1 * sR1;
            out[i].S1[1][2] = out[i].S1[2][1] = r12 * sC1 * sR1;

            int eT2 = 17 + (int)(sm64_next(&st) % 7ULL);
            int eC2 = 5 + (int)(sm64_next(&st) % 5ULL);
            double sT2 = ldexp(1.0 + sm64_u01(&st), eT2);
            double sC2 = ldexp(1.0 + sm64_u01(&st), eC2);
            double sR2 = 1.0 + sm64_u01(&st);
            double q01 = -0.5 + sm64_u01(&st);
            double q02 = -0.4 + 0.8 * sm64_u01(&st);
            double q12 = -0.4 + 0.8 * sm64_u01(&st);
            out[i].S2[0][0] = sT2 * sT2;
            out[i].S2[1][1] = sC2 * sC2;
            out[i].S2[2][2] = sR2 * sR2;
            out[i].S2[0][1] = out[i].S2[1][0] = q01 * sT2 * sC2;
            out[i].S2[0][2] = out[i].S2[2][0] = q02 * sT2 * sR2;
            out[i].S2[1][2] = out[i].S2[2][1] = q12 * sC2 * sR2;
        } else {
            /* Sub-bucket C2: Obliquely rotated 3D high-eccentricity (kappa ~ 1e10..1e15) */
            make_rat_so3(&st, Q1, 0);
            make_rat_so3(&st, Q2, 0);
            int e1 = 36 + (int)(sm64_next(&st) % 13ULL); /* 2^36..2^48 (~6.8e10..2.8e14) */
            int e2 = 36 + (int)(sm64_next(&st) % 13ULL);
            l1[0] = ldexp(1.0 + sm64_u01(&st), e1);
            l1[1] = ldexp(1.0 + sm64_u01(&st), 8 + (int)(sm64_next(&st) % 8ULL));
            l1[2] = 1.0 + sm64_u01(&st);
            l2[0] = ldexp(1.0 + sm64_u01(&st), e2);
            l2[1] = ldexp(1.0 + sm64_u01(&st), 8 + (int)(sm64_next(&st) % 8ULL));
            l2[2] = 1.0 + sm64_u01(&st);
            make_cov3(Q1, l1, out[i].S1);
            make_cov3(Q2, l2, out[i].S2);
        }

        /* Ensure strict exact 3x3 PD (nudge diagonals cleanly if needed) */
        for (int tries = 0; tries < 16; tries++) {
            uint64_t b1[3][3], b2[3][3], br[3] = {0, 0, 0};
            for (int a = 0; a < 3; a++)
                for (int b = 0; b < 3; b++) {
                    b1[a][b] = f64_to_bits(out[i].S1[a][b]);
                    b2[a][b] = f64_to_bits(out[i].S2[a][b]);
                }
            ExactResult chk = exact_ellipsoid3_bits(b1, b2, br, 1);
            if (chk.verdict >= 0) break;
            for (int d = 0; d < 3; d++) {
                out[i].S1[d][d] = out[i].S1[d][d] * (1.0 + ldexp(1.0, -40 + tries)) + 1.0;
                out[i].S2[d][d] = out[i].S2[d][d] * (1.0 + ldexp(1.0, -40 + tries)) + 1.0;
            }
        }

        /* Place separation vector r near 3D ellipsoid tangency manifold (K* ~ 1 +/- delta) */
        double dir[3];
        for (int d = 0; d < 3; d++) {
            double s_d = sqrt(out[i].S1[d][d] + out[i].S2[d][d]);
            dir[d] = (-1.0 + 2.0 * sm64_u01(&st)) * s_d;
        }
        if (dir[0] == 0.0 && dir[1] == 0.0 && dir[2] == 0.0) dir[0] = 1.0;

        /* Estimate K*(dir) via S3-equivariant Dekker search so r lands right near tangency */
        double T1[3][3], T2[3][3], tdir[3];
        dyadic_scale_3d(out[i].S1, out[i].S2, dir, T1, T2, tdir);
        double lam = find_lambda_star_s3(T1, T2, tdir, 30);
        double P[3][3];
        for (int a = 0; a < 3; a++)
            for (int b = 0; b < 3; b++)
                P[a][b] = lam * T1[a][b] + (1.0 - lam) * T2[a][b];
        Sym3DD evP;
        sym3_eval_dekker_s3(P, tdir, &evP);
        double k_est = (evP.det.hi > 0.0 && evP.q.hi > 0.0)
                           ? (lam * (1.0 - lam) * (evP.q.hi / evP.det.hi))
                           : 1.0;
        if (!(k_est > 0.0) || !isfinite(k_est)) k_est = 1.0;
        /* Tight margin near tangency: delta in [2^-34, 2^-20] (~6e-11..1e-6) */
        int exp_d = 20 + (int)(sm64_next(&st) % 15ULL);
        double delta = ldexp(1.0 + sm64_u01(&st), -exp_d);
        double target = (i & 1) ? (1.0 + delta) : (1.0 - delta);
        double scale = sqrt(target / k_est);
        for (int d = 0; d < 3; d++) {
            out[i].r[d] = dir[d] * scale;
        }
    }
}

/* Bucket D: Near-miss HBR Mahalanobis boundary (|d_M^2 - tau^2| <= 1e-12 * tau^2) */
static void gen_bucket_D(Case2D out[N_BUCKET]) {
    uint64_t st = BASE_SEED + 404ULL;
    for (int i = 0; i < N_BUCKET; i++) {
        if (i < 200) {
            /* Exact algebraic boundary: det = 2^(2p), d_M^2 == tau^2 identically in Q! */
            int p = 10 + (int)(sm64_next(&st) % 11ULL); /* p in [10, 20] => kappa up to 1e12 */
            uint64_t mb = 1ULL + (sm64_next(&st) % ((1ULL << p) - 1ULL));
            if (sm64_next(&st) & 1ULL) {
                double b = -(double)(mb << p);
                double a = ldexp(1.0, 2 * p);
                double c = (double)(mb * mb + 1ULL);
                int xi = 1 + (int)(sm64_next(&st) % 63ULL);
                int yi = 1 + (int)(sm64_next(&st) % 63ULL);
                if (sm64_next(&st) & 1ULL) xi = -xi;
                if (sm64_next(&st) & 1ULL) yi = -yi;
                double x = (double)xi;
                double y = (double)yi;
                /* Exact integer Q = c*x^2 - 2*b*x*y + a*y^2 (fits exactly in 53 bits? Check!) */
                /* Keep mb <= 2^16, p <= 16 so Q <= 2^46 fits 100% EXACTLY in binary64! */
                int ps = 8 + (int)(sm64_next(&st) % 9ULL); /* 8..16 */
                uint64_t mbs = 1ULL + (sm64_next(&st) % ((1ULL << ps) - 1ULL));
                a = ldexp(1.0, 2 * ps);
                b = -ldexp((double)mbs, ps);
                c = (double)(mbs * mbs + 1ULL);
                double q_exact = c * (x * x) - 2.0 * b * x * y + a * (y * y);
                double tau2 = ldexp(q_exact, -2 * ps);
                out[i].a = a; out[i].b = b; out[i].c = c;
                out[i].x = x; out[i].y = y; out[i].tau2 = tau2;
            } else {
                int ps = 8 + (int)(sm64_next(&st) % 9ULL); /* 8..16 */
                uint64_t mbs = 1ULL + (sm64_next(&st) % ((1ULL << ps) - 1ULL));
                double a = ldexp(1.0, 2 * ps);
                double b = ldexp((double)mbs, ps);
                double c = (double)(mbs * mbs + 1ULL);
                int xi = 1 + (int)(sm64_next(&st) % 63ULL);
                int yi = 1 + (int)(sm64_next(&st) % 63ULL);
                if (sm64_next(&st) & 1ULL) xi = -xi;
                double x = (double)xi;
                double y = (double)yi;
                double q_exact = c * (x * x) - 2.0 * b * x * y + a * (y * y);
                double tau2 = ldexp(q_exact, -2 * ps);
                out[i].a = a; out[i].b = b; out[i].c = c;
                out[i].x = x; out[i].y = y; out[i].tau2 = tau2;
            }
        } else {
            /* Razor-thin inside (400) / outside (400): |d_M^2 - tau^2| / tau^2 in [2^-52, 2^-40] */
            int ps = 8 + (int)(sm64_next(&st) % 14ULL); /* kappa in [1e4, 1e13] */
            uint64_t mask = (ps <= 18) ? ((1ULL << ps) - 1ULL) : ((1ULL << 18) - 1ULL);
            uint64_t mbs = 1ULL + (sm64_next(&st) % mask);
            double a = ldexp(1.0, 2 * ps);
            double b = ldexp((double)mbs, ps);
            if (sm64_next(&st) & 1ULL) b = -b;
            double c = (double)(mbs * mbs) + ldexp(1.0, (ps > 16) ? (2 * (ps - 16)) : 0);
            /* Apply rational rotation on half of them */
            if (i & 2) {
                int q_i = 50 + (int)(sm64_next(&st) % 100ULL);
                int p_i = (q_i * (20 + (int)(sm64_next(&st) % 60ULL))) / 100;
                double dp = (double)p_i, dq = (double)q_i;
                double den = dq * dq + dp * dp;
                double ct = (dq * dq - dp * dp) / den;
                double st_s = (2.0 * dp * dq) / den;
                double na = ct * ct * a + 2.0 * ct * st_s * b + st_s * st_s * c;
                double nc = st_s * st_s * a - 2.0 * ct * st_s * b + ct * ct * c;
                double nb = -ct * st_s * a + (ct * ct - st_s * st_s) * b + ct * st_s * c;
                a = na; b = nb; c = nc;
            }
            for (int tries = 0; tries < 16; tries++) {
                ExactResult chk = exact_mahalanobis2_bits(
                    f64_to_bits(a), f64_to_bits(b), f64_to_bits(c),
                    f64_to_bits(0.0), f64_to_bits(0.0), f64_to_bits(1.0), 1
                );
                if (chk.verdict >= 0) break;
                c = nextafter(c, INFINITY);
            }
            double x = (-1.0 + 2.0 * sm64_u01(&st)) * sqrt(a);
            double y = (-1.0 + 2.0 * sm64_u01(&st)) * sqrt(c);
            /* Compute accurate d_M^2 via Dyadic Dekker to place tau2 within 2^-52..2^-40 */
            int e0 = fast_dyadic_shift(a), e1 = fast_dyadic_shift(c);
            double ta = fast_scale_pow2(a, 2 * e0);
            double tb = fast_scale_pow2(b, e0 + e1);
            double tc = fast_scale_pow2(c, 2 * e1);
            double tx = fast_scale_pow2(x, e0);
            double ty = fast_scale_pow2(y, e1);
            DD det_dd, q_neg;
            eval_dekker_2d_dd(ta, tb, tc, tx, ty, 0.0, &det_dd, &q_neg);
            double dm2_est = (-q_neg.hi) / det_dd.hi;
            if (!(dm2_est > 0.0) || !isfinite(dm2_est)) dm2_est = 1.0;

            int exp_del = 40 + (int)(sm64_next(&st) % 13ULL); /* 2^-52..2^-40 (<= 1e-12) */
            double delta = ldexp(1.0 + sm64_u01(&st), -exp_del);
            double tau2 = (i & 1) ? dm2_est * (1.0 - delta) : dm2_est * (1.0 + delta);
            out[i].a = a; out[i].b = b; out[i].c = c;
            out[i].x = x; out[i].y = y; out[i].tau2 = tau2;
        }
    }
}

/* Bucket E: Well-conditioned isotropic null controls (kappa <= 1e2) */
static void gen_bucket_E(Case2D out[N_BUCKET]) {
    uint64_t st = BASE_SEED + 505ULL;
    for (int i = 0; i < N_BUCKET; i++) {
        double s1 = 10.0 + 30.0 * sm64_u01(&st); /* [10, 40] */
        double s2 = 10.0 + 30.0 * sm64_u01(&st); /* [10, 40] => ratio <= 4 => kappa <= ~50 */
        double rho = -0.6 + 1.2 * sm64_u01(&st);
        double a = s1 * s1;
        double c = s2 * s2;
        double b = rho * s1 * s2;
        double tau2 = 1.0 + 8.0 * sm64_u01(&st);

        double u_ang = -1.0 + 2.0 * sm64_u01(&st);
        double v_ang = sqrt(1.0 - u_ang * u_ang);
        if (sm64_next(&st) & 1ULL) v_ang = -v_ang;
        double s_orth = sqrt(1.0 - rho * rho);

        /* Well separated from boundary: margin in [0.15, 0.80] */
        double scale_r = sqrt(tau2) * ((i & 1) ? (1.15 + 0.65 * sm64_u01(&st))
                                               : (0.20 + 0.65 * sm64_u01(&st)));
        double u = scale_r * u_ang;
        double v = scale_r * v_ang;
        out[i].a = a; out[i].b = b; out[i].c = c;
        out[i].x = s1 * u;
        out[i].y = s2 * (rho * u + s_orth * v);
        out[i].tau2 = tau2;
    }
}

/* ================= Evaluation & Timing Helpers ================= */

typedef struct {
    int total;
    int wrong;
    int fn_miss;      /* true == 1 (ALERT/OVERLAP), predicted != 1 (CLEAR or breakdown!) */
    int fp_alert;     /* true == 0 (CLEAR), predicted == 1 (ALERT) */
    int breakdowns;   /* predicted == -1 (NON_PD / Cholesky breakdown) */
    int chirality_breaks;
    int tier1;
    int tier2;
    int tier3;
    int uncertified;
} MethodStats;

static void record_outcome(MethodStats *ms, int truth, GuardOutcome go) {
    ms->total++;
    if (go.verdict != truth) {
        ms->wrong++;
        if (truth == 1 && go.verdict != 1) ms->fn_miss++;
        if (truth == 0 && go.verdict == 1) ms->fp_alert++;
    }
    if (go.verdict == -1) ms->breakdowns++;
    if (go.tier_used == 1) ms->tier1++;
    else if (go.tier_used == 2) ms->tier2++;
    else if (go.tier_used == 3) ms->tier3++;
    ms->uncertified += go.uncertified_exit;
}

static GuardOutcome eval_2d_method(int m, Case2D c) {
    switch (m) {
        case 0: return m1_naive_cholesky_2d(c.a, c.b, c.c, c.x, c.y, c.tau2);
        case 1: return m2_fma_adjugate_2d(c.a, c.b, c.c, c.x, c.y, c.tau2);
        case 2: return m3_dyadic_f64_2d(c.a, c.b, c.c, c.x, c.y, c.tau2);
        case 3: return m4_dyadic_dekker_2d(c.a, c.b, c.c, c.x, c.y, c.tau2);
        default: return m5_adaptive_guard_2d(c.a, c.b, c.c, c.x, c.y, c.tau2);
    }
}

static GuardOutcome eval_3d_method(int m, const double S1[3][3], const double S2[3][3], const double r[3]) {
    switch (m) {
        case 0: return m1_naive_cholesky_3d(S1, S2, r);
        case 1: return m2_fma_adjugate_3d(S1, S2, r);
        case 2: return m3_dyadic_f64_3d(S1, S2, r);
        case 3: return m4_dyadic_dekker_3d(S1, S2, r);
        default: return m5_adaptive_guard_3d(S1, S2, r);
    }
}

static double now_sec(void) {
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + (double)ts.tv_nsec * 1e-9;
}

static const int PERMS6[6][3] = {
    {0, 1, 2}, {0, 2, 1}, {1, 0, 2},
    {1, 2, 0}, {2, 0, 1}, {2, 1, 0}
};

static void permute_3d(const Case3D *in, int p_idx, double S1p[3][3], double S2p[3][3], double rp[3]) {
    const int *p = PERMS6[p_idx];
    for (int i = 0; i < 3; i++) {
        rp[i] = in->r[p[i]];
        for (int j = 0; j < 3; j++) {
            S1p[i][j] = in->S1[p[i]][p[j]];
            S2p[i][j] = in->S2[p[i]][p[j]];
        }
    }
}

static void eval_2d_bucket(
    const Case2D cases[N_BUCKET],
    MethodStats stats[5],
    Sha256Ctx *input_hash,
    Sha256Ctx *verdict_hash,
    int *true_alerts_out,
    int *max_bits_unscaled_out,
    int *max_bits_dyadic_out,
    int *sum_bits_unscaled_out,
    int *sum_bits_dyadic_out
) {
    memset(stats, 0, 5 * sizeof(MethodStats));
    int alerts = 0;
    int mu = 0, md = 0, su = 0, sd = 0;
    for (int i = 0; i < N_BUCKET; i++) {
        hash_f64(input_hash, cases[i].a);
        hash_f64(input_hash, cases[i].b);
        hash_f64(input_hash, cases[i].c);
        hash_f64(input_hash, cases[i].x);
        hash_f64(input_hash, cases[i].y);
        hash_f64(input_hash, cases[i].tau2);

        ExactResult ex_d = exact_mahalanobis2_bits(
            f64_to_bits(cases[i].a), f64_to_bits(cases[i].b), f64_to_bits(cases[i].c),
            f64_to_bits(cases[i].x), f64_to_bits(cases[i].y), f64_to_bits(cases[i].tau2), 1
        );
        ExactResult ex_u = exact_mahalanobis2_bits(
            f64_to_bits(cases[i].a), f64_to_bits(cases[i].b), f64_to_bits(cases[i].c),
            f64_to_bits(cases[i].x), f64_to_bits(cases[i].y), f64_to_bits(cases[i].tau2), 0
        );
        if (!ex_d.ok || !ex_u.ok || ex_d.verdict != ex_u.verdict || ex_d.verdict < 0) {
            fprintf(stderr, "FATAL: exact 2D oracle mismatch or non-PD at i=%d\n", i);
            exit(2);
        }
        int truth = ex_d.verdict;
        if (truth == 1) alerts++;
        if (ex_u.max_pivot_bits > mu) mu = ex_u.max_pivot_bits;
        if (ex_d.max_pivot_bits > md) md = ex_d.max_pivot_bits;
        su += ex_u.max_pivot_bits;
        sd += ex_d.max_pivot_bits;

        Case2D swapped = {cases[i].c, cases[i].b, cases[i].a, cases[i].y, cases[i].x, cases[i].tau2};
        uint8_t row[11];
        row[0] = (uint8_t)(truth + 2);
        for (int m = 0; m < 5; m++) {
            GuardOutcome g0 = eval_2d_method(m, cases[i]);
            GuardOutcome g1 = eval_2d_method(m, swapped);
            record_outcome(&stats[m], truth, g0);
            if (g0.verdict != g1.verdict) {
                stats[m].chirality_breaks++;
            }
            row[1 + 2 * m] = (uint8_t)(g0.verdict + 2);
            row[2 + 2 * m] = (uint8_t)(g1.verdict + 2);
        }
        sha256_update(verdict_hash, row, sizeof(row));
    }
    *true_alerts_out = alerts;
    *max_bits_unscaled_out = mu;
    *max_bits_dyadic_out = md;
    *sum_bits_unscaled_out = su;
    *sum_bits_dyadic_out = sd;
}

static void eval_3d_bucket(
    const Case3D cases[N_BUCKET],
    MethodStats stats[5],
    Sha256Ctx *input_hash,
    Sha256Ctx *verdict_hash,
    int *true_alerts_out,
    int *max_bits_unscaled_out,
    int *max_bits_dyadic_out,
    int *sum_bits_unscaled_out,
    int *sum_bits_dyadic_out
) {
    memset(stats, 0, 5 * sizeof(MethodStats));
    int alerts = 0;
    int mu = 0, md = 0, su = 0, sd = 0;
    for (int i = 0; i < N_BUCKET; i++) {
        for (int a = 0; a < 3; a++) {
            hash_f64(input_hash, cases[i].r[a]);
            for (int b = 0; b < 3; b++) {
                hash_f64(input_hash, cases[i].S1[a][b]);
                hash_f64(input_hash, cases[i].S2[a][b]);
            }
        }
        uint64_t b1[3][3], b2[3][3], br[3];
        for (int a = 0; a < 3; a++) {
            br[a] = f64_to_bits(cases[i].r[a]);
            for (int b = 0; b < 3; b++) {
                b1[a][b] = f64_to_bits(cases[i].S1[a][b]);
                b2[a][b] = f64_to_bits(cases[i].S2[a][b]);
            }
        }
        ExactResult ex_d = exact_ellipsoid3_bits(b1, b2, br, 1);
        ExactResult ex_u = exact_ellipsoid3_bits(b1, b2, br, 0);
        if (!ex_d.ok || !ex_u.ok || ex_d.verdict != ex_u.verdict || ex_d.verdict < 0) {
            fprintf(stderr, "FATAL: exact 3D oracle mismatch or non-PD at i=%d\n", i);
            exit(2);
        }
        int truth = ex_d.verdict;
        if (truth == 1) alerts++;
        if (ex_u.max_pivot_bits > mu) mu = ex_u.max_pivot_bits;
        if (ex_d.max_pivot_bits > md) md = ex_d.max_pivot_bits;
        su += ex_u.max_pivot_bits;
        sd += ex_d.max_pivot_bits;

        uint8_t row[31];
        row[0] = (uint8_t)(truth + 2);
        for (int m = 0; m < 5; m++) {
            int v0 = -99;
            int broke = 0;
            for (int p = 0; p < 6; p++) {
                double S1p[3][3], S2p[3][3], rp[3];
                permute_3d(&cases[i], p, S1p, S2p, rp);
                GuardOutcome gp = eval_3d_method(m, S1p, S2p, rp);
                if (p == 0) {
                    record_outcome(&stats[m], truth, gp);
                    v0 = gp.verdict;
                } else if (gp.verdict != v0) {
                    broke = 1;
                }
                row[1 + 6 * m + p] = (uint8_t)(gp.verdict + 2);
            }
            if (broke) stats[m].chirality_breaks++;
        }
        sha256_update(verdict_hash, row, sizeof(row));
    }
    *true_alerts_out = alerts;
    *max_bits_unscaled_out = mu;
    *max_bits_dyadic_out = md;
    *sum_bits_unscaled_out = su;
    *sum_bits_dyadic_out = sd;
}

static void print_method_stats_json(const char *indent, const MethodStats *s, int trailing_comma) {
    printf("%s{\"total\": %d, \"wrong\": %d, \"fn_miss\": %d, \"fp_alert\": %d, "
           "\"breakdowns\": %d, \"chirality_breaks\": %d, "
           "\"tier1\": %d, \"tier2\": %d, \"tier3\": %d, \"uncertified\": %d}%s\n",
           indent, s->total, s->wrong, s->fn_miss, s->fp_alert,
           s->breakdowns, s->chirality_breaks,
           s->tier1, s->tier2, s->tier3, s->uncertified,
           trailing_comma ? "," : "");
}

static void write_f64_le(double v) {
    uint64_t bits = f64_to_bits(v);
    uint8_t le[8];
    for (int i = 0; i < 8; i++) le[i] = (uint8_t)((bits >> (8 * i)) & 0xFFu);
    if (fwrite(le, 1, 8, stdout) != 8) {
        fprintf(stderr, "FATAL: short write in --dump-cases\n");
        exit(3);
    }
}

int main(int argc, char **argv) {
    int parity_only = 0;
    int dump_truths = 0;
    int dump_cases = 0;
    int dump_verdicts = 0;
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--parity-only") == 0) parity_only = 1;
        else if (strcmp(argv[i], "--dump-truths") == 0) dump_truths = 1;
        else if (strcmp(argv[i], "--dump-cases") == 0) dump_cases = 1;
        else if (strcmp(argv[i], "--dump-verdicts") == 0) dump_verdicts = 1;
    }

    static Case2D bA[N_BUCKET], bB[N_BUCKET], bD[N_BUCKET], bE[N_BUCKET];
    static Case3D bC[N_BUCKET];
    gen_bucket_A(bA);
    gen_bucket_B(bB);
    gen_bucket_C(bC);
    gen_bucket_D(bD);
    gen_bucket_E(bE);

    if (dump_cases) {
        /* Raw little-endian IEEE-754 bytes matching input_sha256 byte-for-byte */
        const Case2D *b2d_first[2] = {bA, bB};
        for (int k = 0; k < 2; k++) {
            for (int i = 0; i < N_BUCKET; i++) {
                write_f64_le(b2d_first[k][i].a);
                write_f64_le(b2d_first[k][i].b);
                write_f64_le(b2d_first[k][i].c);
                write_f64_le(b2d_first[k][i].x);
                write_f64_le(b2d_first[k][i].y);
                write_f64_le(b2d_first[k][i].tau2);
            }
        }
        for (int i = 0; i < N_BUCKET; i++) {
            for (int a = 0; a < 3; a++) {
                write_f64_le(bC[i].r[a]);
                for (int b = 0; b < 3; b++) {
                    write_f64_le(bC[i].S1[a][b]);
                    write_f64_le(bC[i].S2[a][b]);
                }
            }
        }
        const Case2D *b2d_last[2] = {bD, bE};
        for (int k = 0; k < 2; k++) {
            for (int i = 0; i < N_BUCKET; i++) {
                write_f64_le(b2d_last[k][i].a);
                write_f64_le(b2d_last[k][i].b);
                write_f64_le(b2d_last[k][i].c);
                write_f64_le(b2d_last[k][i].x);
                write_f64_le(b2d_last[k][i].y);
                write_f64_le(b2d_last[k][i].tau2);
            }
        }
        return 0;
    }

    if (dump_verdicts) {
        /* Exact verdict matrix (5,000 lines: bucket,idx,truth,m1,m2,m3,m4,m5) for McNemar/Fisher */
        const Case2D *b2d[4] = {bA, bB, bD, bE};
        const char b2d_ch[4] = {'A', 'B', 'D', 'E'};
        for (int k = 0; k < 2; k++) {
            for (int i = 0; i < N_BUCKET; i++) {
                ExactResult tr = exact_mahalanobis2_bits(
                    f64_to_bits(b2d[k][i].a), f64_to_bits(b2d[k][i].b), f64_to_bits(b2d[k][i].c),
                    f64_to_bits(b2d[k][i].x), f64_to_bits(b2d[k][i].y), f64_to_bits(b2d[k][i].tau2), 1);
                printf("%c,%d,%d", b2d_ch[k], i, tr.verdict);
                for (int m = 0; m < 5; m++) {
                    printf(",%d", eval_2d_method(m, b2d[k][i]).verdict);
                }
                putchar('\n');
            }
        }
        for (int i = 0; i < N_BUCKET; i++) {
            uint64_t s1[3][3], s2[3][3], rr[3];
            for (int a = 0; a < 3; a++) {
                rr[a] = f64_to_bits(bC[i].r[a]);
                for (int b = 0; b < 3; b++) {
                    s1[a][b] = f64_to_bits(bC[i].S1[a][b]);
                    s2[a][b] = f64_to_bits(bC[i].S2[a][b]);
                }
            }
            ExactResult tr = exact_ellipsoid3_bits(s1, s2, rr, 1);
            printf("C,%d,%d", i, tr.verdict);
            for (int m = 0; m < 5; m++) {
                printf(",%d", eval_3d_method(m, bC[i].S1, bC[i].S2, bC[i].r).verdict);
            }
            putchar('\n');
        }
        for (int k = 2; k < 4; k++) {
            for (int i = 0; i < N_BUCKET; i++) {
                ExactResult tr = exact_mahalanobis2_bits(
                    f64_to_bits(b2d[k][i].a), f64_to_bits(b2d[k][i].b), f64_to_bits(b2d[k][i].c),
                    f64_to_bits(b2d[k][i].x), f64_to_bits(b2d[k][i].y), f64_to_bits(b2d[k][i].tau2), 1);
                printf("%c,%d,%d", b2d_ch[k], i, tr.verdict);
                for (int m = 0; m < 5; m++) {
                    printf(",%d", eval_2d_method(m, b2d[k][i]).verdict);
                }
                putchar('\n');
            }
        }
        return 0;
    }

    if (dump_truths) {
        /* Compact exact truth vector (5,000 chars '0'/'1') for Python cross-oracle check */
        for (int i = 0; i < N_BUCKET; i++) {
            ExactResult r = exact_mahalanobis2_bits(
                f64_to_bits(bA[i].a), f64_to_bits(bA[i].b), f64_to_bits(bA[i].c),
                f64_to_bits(bA[i].x), f64_to_bits(bA[i].y), f64_to_bits(bA[i].tau2), 1);
            putchar('0' + r.verdict);
        }
        putchar('\n');
        for (int i = 0; i < N_BUCKET; i++) {
            ExactResult r = exact_mahalanobis2_bits(
                f64_to_bits(bB[i].a), f64_to_bits(bB[i].b), f64_to_bits(bB[i].c),
                f64_to_bits(bB[i].x), f64_to_bits(bB[i].y), f64_to_bits(bB[i].tau2), 1);
            putchar('0' + r.verdict);
        }
        putchar('\n');
        for (int i = 0; i < N_BUCKET; i++) {
            uint64_t s1[3][3], s2[3][3], rr[3];
            for (int a = 0; a < 3; a++) {
                rr[a] = f64_to_bits(bC[i].r[a]);
                for (int b = 0; b < 3; b++) {
                    s1[a][b] = f64_to_bits(bC[i].S1[a][b]);
                    s2[a][b] = f64_to_bits(bC[i].S2[a][b]);
                }
            }
            ExactResult r = exact_ellipsoid3_bits(s1, s2, rr, 1);
            putchar('0' + r.verdict);
        }
        putchar('\n');
        for (int i = 0; i < N_BUCKET; i++) {
            ExactResult r = exact_mahalanobis2_bits(
                f64_to_bits(bD[i].a), f64_to_bits(bD[i].b), f64_to_bits(bD[i].c),
                f64_to_bits(bD[i].x), f64_to_bits(bD[i].y), f64_to_bits(bD[i].tau2), 1);
            putchar('0' + r.verdict);
        }
        putchar('\n');
        for (int i = 0; i < N_BUCKET; i++) {
            ExactResult r = exact_mahalanobis2_bits(
                f64_to_bits(bE[i].a), f64_to_bits(bE[i].b), f64_to_bits(bE[i].c),
                f64_to_bits(bE[i].x), f64_to_bits(bE[i].y), f64_to_bits(bE[i].tau2), 1);
            putchar('0' + r.verdict);
        }
        putchar('\n');
        return 0;
    }

    Sha256Ctx input_hash, verdict_hash;
    sha256_init(&input_hash);
    sha256_init(&verdict_hash);

    /*
     * Deterministic exact-boundary & bit-level S3 equivariance self-test:
     * (1) Exact 3D tangency triad for unit spheres S1 = S2 = I_3:
     *     r = (2, 0, 0) has exact double root F(lambda) = -(2*lambda - 1)^2
     *     (n_roots == 1) and MUST return 1 (touching = ALERT), whereas
     *     2 + 2^-30 has n_roots == 2 (CLEAR = 0) and 2 - 2^-30 has n_roots == 0 (ALERT = 1).
     * (2) Bit-exact S3 permutation invariance of sum3_sym_dd and sym3_eval_dekker_s3
     *     under cancellation at the 2^-108 double-double boundary.
     */
    {
        const double I3[3][3] = {
            {1.0, 0.0, 0.0},
            {0.0, 1.0, 0.0},
            {0.0, 0.0, 1.0}
        };
        const double eps_t = ldexp(1.0, -30);
        const double rs[3][3] = {
            {2.0, 0.0, 0.0},
            {2.0 + eps_t, 0.0, 0.0},
            {2.0 - eps_t, 0.0, 0.0}
        };
        const int exp_v[3] = {1, 0, 1};
        uint64_t bI[3][3];
        for (int a = 0; a < 3; a++)
            for (int b = 0; b < 3; b++)
                bI[a][b] = f64_to_bits(I3[a][b]);
        for (int k = 0; k < 3; k++) {
            uint64_t br[3] = {f64_to_bits(rs[k][0]), f64_to_bits(rs[k][1]), f64_to_bits(rs[k][2])};
            ExactResult er = exact_ellipsoid3_bits(bI, bI, br, 1);
            GuardOutcome gr = m5_adaptive_guard_3d(I3, I3, rs[k]);
            if (er.verdict != exp_v[k] || gr.verdict != exp_v[k]) {
                fprintf(stderr, "FATAL: 3D exact tangency self-test %d failed (exact=%d guard=%d exp=%d)\n",
                        k, er.verdict, gr.verdict, exp_v[k]);
                exit(3);
            }
        }

        const DD tri[3] = {
            {1.0, ldexp(1.0, -55)},
            {-1.0, 0.0},
            {ldexp(1.0, -108), 0.0}
        };
        DD ref_sum = sum3_sym_dd(tri[0], tri[1], tri[2]);
        for (int p = 1; p < 6; p++) {
            DD cur = sum3_sym_dd(tri[PERMS6[p][0]], tri[PERMS6[p][1]], tri[PERMS6[p][2]]);
            if (f64_to_bits(cur.hi) != f64_to_bits(ref_sum.hi) ||
                f64_to_bits(cur.lo) != f64_to_bits(ref_sum.lo)) {
                fprintf(stderr, "FATAL: S3 bit-exact sum3_sym_dd invariance failed at perm %d\n", p);
                exit(4);
            }
        }

        const double Ms3[3][3] = {
            {1.0, 0.5, -0.5},
            {0.5, 1.0, ldexp(1.0, -55)},
            {-0.5, ldexp(1.0, -55), 1.0}
        };
        const double rs3[3] = {1.0, 1.0, ldexp(1.0, -52)};
        Sym3DD ev_ref;
        sym3_eval_dekker_s3(Ms3, rs3, &ev_ref);
        for (int p = 1; p < 6; p++) {
            double Mp[3][3], rp[3];
            for (int i = 0; i < 3; i++) {
                rp[i] = rs3[PERMS6[p][i]];
                for (int j = 0; j < 3; j++) {
                    Mp[i][j] = Ms3[PERMS6[p][i]][PERMS6[p][j]];
                }
            }
            Sym3DD ev_cur;
            sym3_eval_dekker_s3(Mp, rp, &ev_cur);
            if (f64_to_bits(ev_cur.det.hi) != f64_to_bits(ev_ref.det.hi) ||
                f64_to_bits(ev_cur.det.lo) != f64_to_bits(ev_ref.det.lo) ||
                f64_to_bits(ev_cur.q.hi) != f64_to_bits(ev_ref.q.hi) ||
                f64_to_bits(ev_cur.q.lo) != f64_to_bits(ev_ref.q.lo)) {
                fprintf(stderr, "FATAL: S3 bit-exact sym3_eval_dekker_s3 invariance failed at perm %d\n", p);
                exit(5);
            }
        }
    }

    MethodStats sA[5], sB[5], sC[5], sD[5], sE[5];
    int alA, alB, alC, alD, alE;
    int muA, mdA, suA, sdA;
    int muB, mdB, suB, sdB;
    int muC, mdC, suC, sdC;
    int muD, mdD, suD, sdD;
    int muE, mdE, suE, sdE;

    eval_2d_bucket(bA, sA, &input_hash, &verdict_hash, &alA, &muA, &mdA, &suA, &sdA);
    eval_2d_bucket(bB, sB, &input_hash, &verdict_hash, &alB, &muB, &mdB, &suB, &sdB);
    eval_3d_bucket(bC, sC, &input_hash, &verdict_hash, &alC, &muC, &mdC, &suC, &sdC);
    eval_2d_bucket(bD, sD, &input_hash, &verdict_hash, &alD, &muD, &mdD, &suD, &sdD);
    eval_2d_bucket(bE, sE, &input_hash, &verdict_hash, &alE, &muE, &mdE, &suE, &sdE);

    char in_hex[65], out_hex[65];
    sha256_final_hex(&input_hash, in_hex);
    sha256_final_hex(&verdict_hash, out_hex);

    /* Measure C11 throughput & Bareiss speedup only when not in --parity-only mode */
    double t_m1_null = 0.0, t_m5_null = 0.0, t_m5_adv2d = 0.0;
    double m1_eps_null = 0.0, m5_eps_null = 0.0, m5_eps_adv2d = 0.0;
    double overhead_null = 0.0;
    double t_bar2_unscaled = 0.0, t_bar2_dyadic = 0.0;
    double t_bar3_psd_unscaled = 0.0, t_bar3_psd_dyadic = 0.0;
    double t_bar3_sturm_unscaled = 0.0, t_bar3_sturm_dyadic = 0.0;
    int c1_psd_max_u = 0, c1_psd_max_d = 0, c1_psd_sum_u = 0, c1_psd_sum_d = 0;
    volatile int sink = 0;

    for (int i = 0; i < N_BUCKET / 2; i++) {
        uint64_t b1[3][3];
        for (int a = 0; a < 3; a++)
            for (int b = 0; b < 3; b++)
                b1[a][b] = f64_to_bits(bC[i].S1[a][b]);
        ExactResult ru = exact_bareiss3_psd_bits(b1, 0);
        ExactResult rd = exact_bareiss3_psd_bits(b1, 1);
        if (ru.verdict != 1 || rd.verdict != 1) {
            fprintf(stderr, "FATAL: C1 Bareiss3 PSD mismatch at i=%d\n", i);
            exit(2);
        }
        if (ru.max_pivot_bits > c1_psd_max_u) c1_psd_max_u = ru.max_pivot_bits;
        if (rd.max_pivot_bits > c1_psd_max_d) c1_psd_max_d = rd.max_pivot_bits;
        c1_psd_sum_u += ru.max_pivot_bits;
        c1_psd_sum_d += rd.max_pivot_bits;
    }

    if (!parity_only) {
        const int NULL_REPS = 2000; /* 2,000,000 evaluations for crisp timing */
        double t0 = now_sec();
        int acc = 0;
        for (int r = 0; r < NULL_REPS; r++) {
            for (int i = 0; i < N_BUCKET; i++) {
                acc += m1_naive_cholesky_2d(bE[i].a, bE[i].b, bE[i].c, bE[i].x, bE[i].y, bE[i].tau2).verdict;
            }
        }
        t_m1_null = now_sec() - t0;
        sink ^= acc;

        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < NULL_REPS; r++) {
            for (int i = 0; i < N_BUCKET; i++) {
                acc += m5_adaptive_guard_2d(bE[i].a, bE[i].b, bE[i].c, bE[i].x, bE[i].y, bE[i].tau2).verdict;
            }
        }
        t_m5_null = now_sec() - t0;
        sink ^= acc;

        m1_eps_null = ((double)NULL_REPS * N_BUCKET) / t_m1_null;
        m5_eps_null = ((double)NULL_REPS * N_BUCKET) / t_m5_null;
        overhead_null = t_m5_null / t_m1_null;

        /* Adversarial 2D throughput (A + B + D = 3,000 encounters x 50 reps) */
        const int ADV_REPS = 50;
        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < ADV_REPS; r++) {
            for (int i = 0; i < N_BUCKET; i++) {
                acc += m5_adaptive_guard_2d(bA[i].a, bA[i].b, bA[i].c, bA[i].x, bA[i].y, bA[i].tau2).verdict;
                acc += m5_adaptive_guard_2d(bB[i].a, bB[i].b, bB[i].c, bB[i].x, bB[i].y, bB[i].tau2).verdict;
                acc += m5_adaptive_guard_2d(bD[i].a, bD[i].b, bD[i].c, bD[i].x, bD[i].y, bD[i].tau2).verdict;
            }
        }
        t_m5_adv2d = now_sec() - t0;
        sink ^= acc;
        m5_eps_adv2d = ((double)ADV_REPS * 3.0 * N_BUCKET) / t_m5_adv2d;

        /* Exact Bareiss 2D (Bucket A, 20 reps): Unscaled vs Dyadic-Graded */
        const int BAR2_REPS = 20;
        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < BAR2_REPS; r++) {
            for (int i = 0; i < N_BUCKET; i++) {
                acc += exact_mahalanobis2_bits(
                    f64_to_bits(bA[i].a), f64_to_bits(bA[i].b), f64_to_bits(bA[i].c),
                    f64_to_bits(bA[i].x), f64_to_bits(bA[i].y), f64_to_bits(bA[i].tau2), 0).verdict;
            }
        }
        t_bar2_unscaled = now_sec() - t0;
        sink ^= acc;

        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < BAR2_REPS; r++) {
            for (int i = 0; i < N_BUCKET; i++) {
                acc += exact_mahalanobis2_bits(
                    f64_to_bits(bA[i].a), f64_to_bits(bA[i].b), f64_to_bits(bA[i].c),
                    f64_to_bits(bA[i].x), f64_to_bits(bA[i].y), f64_to_bits(bA[i].tau2), 1).verdict;
            }
        }
        t_bar2_dyadic = now_sec() - t0;
        sink ^= acc;

        /* Pure 3x3 Exact Bareiss PSD (Bucket C1 RIC LEO: 500 cases x 20 reps) */
        const int BAR3_PSD_REPS = 20;
        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < BAR3_PSD_REPS; r++) {
            for (int i = 0; i < N_BUCKET / 2; i++) {
                uint64_t b1[3][3];
                for (int a = 0; a < 3; a++)
                    for (int b = 0; b < 3; b++)
                        b1[a][b] = f64_to_bits(bC[i].S1[a][b]);
                acc += exact_bareiss3_psd_bits(b1, 0).verdict;
            }
        }
        t_bar3_psd_unscaled = now_sec() - t0;
        sink ^= acc;

        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < BAR3_PSD_REPS; r++) {
            for (int i = 0; i < N_BUCKET / 2; i++) {
                uint64_t b1[3][3];
                for (int a = 0; a < 3; a++)
                    for (int b = 0; b < 3; b++)
                        b1[a][b] = f64_to_bits(bC[i].S1[a][b]);
                acc += exact_bareiss3_psd_bits(b1, 1).verdict;
            }
        }
        t_bar3_psd_dyadic = now_sec() - t0;
        sink ^= acc;

        /* Full Exact 3D Ellipsoid Sturm (Bucket C1 RIC LEO: 500 cases x 2 reps) */
        const int BAR3_REPS = 2;
        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < BAR3_REPS; r++) {
            for (int i = 0; i < N_BUCKET / 2; i++) {
                uint64_t b1[3][3], b2[3][3], br[3];
                for (int a = 0; a < 3; a++) {
                    br[a] = f64_to_bits(bC[i].r[a]);
                    for (int b = 0; b < 3; b++) {
                        b1[a][b] = f64_to_bits(bC[i].S1[a][b]);
                        b2[a][b] = f64_to_bits(bC[i].S2[a][b]);
                    }
                }
                acc += exact_ellipsoid3_bits(b1, b2, br, 0).verdict;
            }
        }
        t_bar3_sturm_unscaled = now_sec() - t0;
        sink ^= acc;

        t0 = now_sec();
        acc = 0;
        for (int r = 0; r < BAR3_REPS; r++) {
            for (int i = 0; i < N_BUCKET / 2; i++) {
                uint64_t b1[3][3], b2[3][3], br[3];
                for (int a = 0; a < 3; a++) {
                    br[a] = f64_to_bits(bC[i].r[a]);
                    for (int b = 0; b < 3; b++) {
                        b1[a][b] = f64_to_bits(bC[i].S1[a][b]);
                        b2[a][b] = f64_to_bits(bC[i].S2[a][b]);
                    }
                }
                acc += exact_ellipsoid3_bits(b1, b2, br, 1).verdict;
            }
        }
        t_bar3_sturm_dyadic = now_sec() - t0;
        sink ^= acc;
    }
    (void)sink;

    static const char *B_NAMES[5] = {
        "A_leo_bplane_grazing",
        "B_near_collinear_bplane",
        "C_3d_ellipsoid_pencil_s3",
        "D_hbr_mahalanobis_boundary",
        "E_well_conditioned_nulls"
    };
    static const char *M_NAMES[5] = {
        "M1_naive_f64_cholesky",
        "M2_f64_fma_adjugate",
        "M3_dyadic_congruence_f64",
        "M4_dyadic_equivariant_dekker",
        "M5_adaptive_wilkinson_exact_guard"
    };
    MethodStats *all_s[5] = {sA, sB, sC, sD, sE};
    int all_al[5] = {alA, alB, alC, alD, alE};
    int all_mu[5] = {muA, muB, muC, muD, muE};
    int all_md[5] = {mdA, mdB, mdC, mdD, mdE};
    int all_su[5] = {suA, suB, suC, suD, suE};
    int all_sd[5] = {sdA, sdB, sdC, sdD, sdE};

    printf("{\n");
    printf("  \"seed\": %llu,\n", (unsigned long long)BASE_SEED);
    printf("  \"input_sha256\": \"%s\",\n", in_hex);
    printf("  \"verdict_sha256\": \"%s\",\n", out_hex);
    printf("  \"bareiss3_c1_ric_psd_max_bits_unscaled\": %d,\n", c1_psd_max_u);
    printf("  \"bareiss3_c1_ric_psd_max_bits_dyadic\": %d,\n", c1_psd_max_d);
    printf("  \"bareiss3_c1_ric_psd_mean_bits_unscaled\": %.3f,\n", (double)c1_psd_sum_u / (N_BUCKET / 2));
    printf("  \"bareiss3_c1_ric_psd_mean_bits_dyadic\": %.3f,\n", (double)c1_psd_sum_d / (N_BUCKET / 2));
    printf("  \"buckets\": {\n");
    for (int b = 0; b < 5; b++) {
        printf("    \"%s\": {\n", B_NAMES[b]);
        printf("      \"n\": %d,\n", N_BUCKET);
        printf("      \"true_alerts\": %d,\n", all_al[b]);
        printf("      \"bareiss_max_pivot_bits_unscaled\": %d,\n", all_mu[b]);
        printf("      \"bareiss_max_pivot_bits_dyadic\": %d,\n", all_md[b]);
        printf("      \"bareiss_mean_pivot_bits_unscaled\": %.3f,\n", (double)all_su[b] / N_BUCKET);
        printf("      \"bareiss_mean_pivot_bits_dyadic\": %.3f,\n", (double)all_sd[b] / N_BUCKET);
        printf("      \"methods\": {\n");
        for (int m = 0; m < 5; m++) {
            printf("        \"%s\": ", M_NAMES[m]);
            print_method_stats_json("", &all_s[b][m], m < 4);
        }
        printf("      }\n");
        printf("    }%s\n", (b < 4) ? "," : "");
    }
    printf("  }");
    if (!parity_only) {
        printf(",\n  \"performance_c11\": {\n");
        printf("    \"null_m1_encounters_per_sec\": %.1f,\n", m1_eps_null);
        printf("    \"null_m5_encounters_per_sec\": %.1f,\n", m5_eps_null);
        printf("    \"null_m5_overhead_vs_m1\": %.4f,\n", overhead_null);
        printf("    \"adv2d_m5_encounters_per_sec\": %.1f,\n", m5_eps_adv2d);
        printf("    \"bareiss2d_A_unscaled_us_per_case\": %.3f,\n", (t_bar2_unscaled * 1e6) / (20.0 * N_BUCKET));
        printf("    \"bareiss2d_A_dyadic_us_per_case\": %.3f,\n", (t_bar2_dyadic * 1e6) / (20.0 * N_BUCKET));
        printf("    \"bareiss2d_A_dyadic_speedup\": %.4f,\n", t_bar2_unscaled / t_bar2_dyadic);
        printf("    \"bareiss3d_C1_psd_unscaled_us_per_case\": %.3f,\n", (t_bar3_psd_unscaled * 1e6) / (20.0 * (N_BUCKET / 2)));
        printf("    \"bareiss3d_C1_psd_dyadic_us_per_case\": %.3f,\n", (t_bar3_psd_dyadic * 1e6) / (20.0 * (N_BUCKET / 2)));
        printf("    \"bareiss3d_C1_psd_dyadic_speedup\": %.4f,\n", t_bar3_psd_unscaled / t_bar3_psd_dyadic);
        printf("    \"bareiss3d_C1_sturm_unscaled_us_per_case\": %.3f,\n", (t_bar3_sturm_unscaled * 1e6) / (2.0 * (N_BUCKET / 2)));
        printf("    \"bareiss3d_C1_sturm_dyadic_us_per_case\": %.3f,\n", (t_bar3_sturm_dyadic * 1e6) / (2.0 * (N_BUCKET / 2)));
        printf("    \"bareiss3d_C1_sturm_dyadic_speedup\": %.4f\n", t_bar3_sturm_unscaled / t_bar3_sturm_dyadic);
        printf("  }\n");
    } else {
        printf("\n");
    }
    printf("}\n");
    return 0;
}
