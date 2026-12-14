"""
Independent zero-shared-code exact rational (fractions.Fraction) oracle,
high-precision condition-number analyzer, portable pure-Python Adaptive
Wilkinson-Tube Guard, and exact statistical testing suite (McNemar, Fisher,
Holm-Bonferroni) for LEO orbital conjunction screening.

Dependencies: Python standard library only (zero third-party packages, zero bare asserts).
"""

from __future__ import annotations

import decimal
import hashlib
import math
import struct
from fractions import Fraction
from typing import Dict, List, Sequence, Tuple

PERMS6: Tuple[Tuple[int, int, int], ...] = (
    (0, 1, 2),
    (0, 2, 1),
    (1, 0, 2),
    (1, 2, 0),
    (2, 0, 1),
    (2, 1, 0),
)


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


# ================= Raw IEEE-754 Case Stream Unpacking =================


def unpack_cases_stream(raw: bytes, n_bucket: int = 1000) -> Tuple[
    List[Tuple[float, float, float, float, float, float]],
    List[Tuple[float, float, float, float, float, float]],
    List[Tuple[List[List[float]], List[List[float]], List[float]]],
    List[Tuple[float, float, float, float, float, float]],
    List[Tuple[float, float, float, float, float, float]],
    str,
]:
    """Decode little-endian IEEE-754 case stream emitted by `orbital_bench --dump-cases`."""
    expected_bytes = (4 * n_bucket * 6 + n_bucket * 21) * 8
    _require(
        len(raw) == expected_bytes,
        f"unexpected case stream length {len(raw)} != {expected_bytes}",
    )
    sha = hashlib.sha256(raw).hexdigest()
    off = 0

    def read_2d_bucket() -> List[Tuple[float, float, float, float, float, float]]:
        nonlocal off
        out: List[Tuple[float, float, float, float, float, float]] = []
        for _ in range(n_bucket):
            vals = struct.unpack_from("<6d", raw, off)
            off += 48
            out.append((vals[0], vals[1], vals[2], vals[3], vals[4], vals[5]))
        return out

    bA = read_2d_bucket()
    bB = read_2d_bucket()

    bC: List[Tuple[List[List[float]], List[List[float]], List[float]]] = []
    for _ in range(n_bucket):
        r = [0.0, 0.0, 0.0]
        S1 = [[0.0] * 3 for _ in range(3)]
        S2 = [[0.0] * 3 for _ in range(3)]
        for a in range(3):
            (r[a],) = struct.unpack_from("<d", raw, off)
            off += 8
            for b in range(3):
                s1_ab, s2_ab = struct.unpack_from("<2d", raw, off)
                off += 16
                S1[a][b] = s1_ab
                S2[a][b] = s2_ab
        bC.append((S1, S2, r))

    bD = read_2d_bucket()
    bE = read_2d_bucket()
    _require(off == expected_bytes, f"cursor mismatch {off} != {expected_bytes}")
    return bA, bB, bC, bD, bE, sha


# ================= Exact Fraction 2D Mahalanobis Oracle =================


def exact_mahalanobis2_fraction(
    a: float, b: float, c: float, x: float, y: float, tau2: float
) -> int:
    """
    Exact division-free 2D B-plane Mahalanobis gate over Q.
    Returns:
       1  if Sigma is strictly PD and r^T Sigma^{-1} r <= tau^2 (ALERT)
       0  if Sigma is strictly PD and r^T Sigma^{-1} r >  tau^2 (CLEAR)
      -1  if inputs are non-finite or Sigma is not strictly PD or tau2 < 0
    """
    for v in (a, b, c, x, y, tau2):
        if not math.isfinite(v):
            return -1
    fa, fb, fc = Fraction(a), Fraction(b), Fraction(c)
    fx, fy, ft = Fraction(x), Fraction(y), Fraction(tau2)
    if fa <= 0 or fc <= 0 or ft < 0:
        return -1
    det = fa * fc - fb * fb
    if det <= 0:
        return -1
    q = fc * fx * fx - 2 * fb * fx * fy + fa * fy * fy
    return 1 if ft * det - q >= 0 else 0


# ================= Exact Symbolic Q[lambda] Polynomials & Sturm =================


def _poly_trim(p: List[Fraction]) -> List[Fraction]:
    out = list(p)
    while out and out[-1] == 0:
        out.pop()
    return out


def _poly_add(p: Sequence[Fraction], q: Sequence[Fraction]) -> List[Fraction]:
    n = max(len(p), len(q))
    res = [Fraction(0)] * n
    for i in range(len(p)):
        res[i] += p[i]
    for i in range(len(q)):
        res[i] += q[i]
    return _poly_trim(res)


def _poly_sub(p: Sequence[Fraction], q: Sequence[Fraction]) -> List[Fraction]:
    n = max(len(p), len(q))
    res = [Fraction(0)] * n
    for i in range(len(p)):
        res[i] += p[i]
    for i in range(len(q)):
        res[i] -= q[i]
    return _poly_trim(res)


def _poly_mul(p: Sequence[Fraction], q: Sequence[Fraction]) -> List[Fraction]:
    if not p or not q:
        return []
    res = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, pi in enumerate(p):
        if pi == 0:
            continue
        for j, qj in enumerate(q):
            if qj == 0:
                continue
            res[i + j] += pi * qj
    return _poly_trim(res)


def _poly_scale(p: Sequence[Fraction], s: Fraction) -> List[Fraction]:
    if s == 0 or not p:
        return []
    return _poly_trim([c * s for c in p])


def _poly_deriv(p: Sequence[Fraction]) -> List[Fraction]:
    if len(p) <= 1:
        return []
    return _poly_trim([p[i] * i for i in range(1, len(p))])


def _poly_divmod(
    num: Sequence[Fraction], den: Sequence[Fraction]
) -> Tuple[List[Fraction], List[Fraction]]:
    a = _poly_trim(list(num))
    b = _poly_trim(list(den))
    _require(len(b) > 0, "polynomial division by zero")
    if len(a) < len(b):
        return [], a
    quot = [Fraction(0)] * (len(a) - len(b) + 1)
    bl = b[-1]
    deg_b = len(b) - 1
    while len(a) >= len(b):
        coef = a[-1] / bl
        shift = len(a) - len(b)
        quot[shift] = coef
        for i in range(deg_b + 1):
            a[shift + i] -= coef * b[i]
        a = _poly_trim(a)
    return _poly_trim(quot), a


def _poly_gcd(a: Sequence[Fraction], b: Sequence[Fraction]) -> List[Fraction]:
    x = _poly_trim(list(a))
    y = _poly_trim(list(b))
    while y:
        _, r = _poly_divmod(x, y)
        x, y = y, r
    if not x:
        return []
    lead = x[-1]
    return [c / lead for c in x]


def _poly_eval(p: Sequence[Fraction], t: Fraction) -> Fraction:
    acc = Fraction(0)
    for c in reversed(p):
        acc = acc * t + c
    return acc


def _sturm_sign_at(p: Sequence[Fraction], t: Fraction, direction: int) -> int:
    """Exact sign of polynomial p at t (or t + 0^+ / t - 0^+ if root at t)."""
    cur = list(p)
    sign_mult = 1
    while cur:
        v = _poly_eval(cur, t)
        if v != 0:
            s = 1 if v > 0 else -1
            return s * sign_mult
        cur = _poly_deriv(cur)
        sign_mult *= direction
    return 0


def _sign_changes(signs: Sequence[int]) -> int:
    nz = [s for s in signs if s != 0]
    changes = 0
    for i in range(len(nz) - 1):
        if nz[i] * nz[i + 1] < 0:
            changes += 1
    return changes


def exact_sym3_pd_fraction(S: Sequence[Sequence[Fraction]]) -> Tuple[bool, Fraction]:
    """Exact 3x3 Sylvester PD criterion over Q."""
    m1 = S[0][0]
    if m1 <= 0:
        return False, Fraction(0)
    m2 = S[0][0] * S[1][1] - S[0][1] * S[0][1]
    if m2 <= 0:
        return False, Fraction(0)
    c00 = S[1][1] * S[2][2] - S[1][2] * S[1][2]
    c01 = S[0][2] * S[1][2] - S[0][1] * S[2][2]
    c02 = S[0][1] * S[1][2] - S[0][2] * S[1][1]
    det = S[0][0] * c00 + S[0][1] * c01 + S[0][2] * c02
    return det > 0, det


def exact_ellipsoid3_fraction(
    S1: Sequence[Sequence[float]],
    S2: Sequence[Sequence[float]],
    r: Sequence[float],
) -> int:
    """
    Completely independent zero-shared-code exact Q[lambda] symbolic Sturm oracle
    for 3D anisotropic ellipsoid intersection (Rimon-Boyd / Alfano pencil).

    Constructs F(lam) = lam*(1-lam)*r^T adj(P(lam)) r - det(P(lam)) directly via
    exact polynomial multiplication in Q[lambda] (NO Vandermonde interpolation!).

    Returns:
       1  ALERT (ellipsoids overlap or touch tangentially; 0 or 1 distinct root on (0,1))
       0  CLEAR (ellipsoids strictly separated; 2 distinct roots on (0,1))
      -1  NON_PD / non-finite input
    """
    for i in range(3):
        if not math.isfinite(r[i]):
            return -1
        for j in range(3):
            if not math.isfinite(S1[i][j]) or not math.isfinite(S2[i][j]):
                return -1

    F1 = [[Fraction(S1[i][j]) for j in range(3)] for i in range(3)]
    F2 = [[Fraction(S2[i][j]) for j in range(3)] for i in range(3)]
    fr = [Fraction(r[i]) for i in range(3)]

    pd1, _ = exact_sym3_pd_fraction(F1)
    pd2, _ = exact_sym3_pd_fraction(F2)
    if not pd1 or not pd2:
        return -1

    if fr[0] == 0 and fr[1] == 0 and fr[2] == 0:
        return 1

    # Linear polynomial matrix P(lam) = S2 + (S1 - S2) * lam
    P = [
        [_poly_trim([F2[i][j], F1[i][j] - F2[i][j]]) for j in range(3)]
        for i in range(3)
    ]

    # Exact polynomial cofactors of symmetric 3x3 matrix P(lam)
    c00 = _poly_sub(_poly_mul(P[1][1], P[2][2]), _poly_mul(P[1][2], P[1][2]))
    c11 = _poly_sub(_poly_mul(P[0][0], P[2][2]), _poly_mul(P[0][2], P[0][2]))
    c22 = _poly_sub(_poly_mul(P[0][0], P[1][1]), _poly_mul(P[0][1], P[0][1]))
    c01 = _poly_sub(_poly_mul(P[0][2], P[1][2]), _poly_mul(P[0][1], P[2][2]))
    c02 = _poly_sub(_poly_mul(P[0][1], P[1][2]), _poly_mul(P[0][2], P[1][1]))
    c12 = _poly_sub(_poly_mul(P[0][1], P[0][2]), _poly_mul(P[0][0], P[1][2]))

    # det(P(lam)) = P00*c00 + P01*c01 + P02*c02 (degree <= 3)
    det_p = _poly_add(
        _poly_add(_poly_mul(P[0][0], c00), _poly_mul(P[0][1], c01)),
        _poly_mul(P[0][2], c02),
    )

    # Q(lam) = r^T adj(P(lam)) r (degree <= 2)
    q_p = _poly_add(
        _poly_add(
            _poly_scale(c00, fr[0] * fr[0]),
            _poly_scale(c11, fr[1] * fr[1]),
        ),
        _poly_scale(c22, fr[2] * fr[2]),
    )
    q_off = _poly_add(
        _poly_add(
            _poly_scale(c01, 2 * fr[0] * fr[1]),
            _poly_scale(c02, 2 * fr[0] * fr[2]),
        ),
        _poly_scale(c12, 2 * fr[1] * fr[2]),
    )
    q_p = _poly_add(q_p, q_off)

    # F(lam) = lam*(1 - lam)*Q(lam) - det(P(lam))
    lam_1mlam = [Fraction(0), Fraction(1), Fraction(-1)]
    F = _poly_sub(_poly_mul(lam_1mlam, q_p), det_p)

    # Strict concavity guarantees F(0) = -det(S2) < 0 and F(1) = -det(S1) < 0
    _require(_poly_eval(F, Fraction(0)) < 0, "F(0) must be negative for PD S2")
    _require(_poly_eval(F, Fraction(1)) < 0, "F(1) must be negative for PD S1")

    if len(F) <= 1:
        return 1

    # Square-free part sf = F / gcd(F, F')
    dF = _poly_deriv(F)
    g = _poly_gcd(F, dF)
    sf, rem = _poly_divmod(F, g)
    _require(len(rem) == 0, "square-free division must be exact")

    # Sturm chain on (0, 1)
    chain: List[List[Fraction]] = [sf, _poly_deriv(sf)]
    while len(chain[-1]) > 1:
        _, r_rem = _poly_divmod(chain[-2], chain[-1])
        if not r_rem:
            break
        chain.append(_poly_scale(r_rem, Fraction(-1)))

    s0 = [_sturm_sign_at(poly, Fraction(0), +1) for poly in chain]
    s1 = [_sturm_sign_at(poly, Fraction(1), -1) for poly in chain]
    roots_in_01 = _sign_changes(s0) - _sign_changes(s1)
    _require(roots_in_01 in (0, 1, 2), f"concave quartic root count {roots_in_01} out of {{0,1,2}}")
    return 0 if roots_in_01 == 2 else 1


# ================= High-Precision Condition Number Analysis =================


def dyadic_shift_f64(d: float) -> int:
    """Exact dyadic diagonal exponent e = -floor(0.5 * floor(log2(d)))."""
    if not (d > 0.0 and math.isfinite(d)):
        return 0
    _, exp_m = math.frexp(d)  # d = m * 2^exp_m with m in [0.5, 1)
    floor_log2 = exp_m - 1
    return -(floor_log2 // 2)


def _frac_to_dec(x: Fraction, ctx: decimal.Context) -> decimal.Decimal:
    return ctx.divide(decimal.Decimal(x.numerator), decimal.Decimal(x.denominator))


def exact_cond2_log10(a: float, b: float, c: float) -> Tuple[float, float]:
    """Return (log10 kappa(Sigma), log10 kappa(D Sigma D)) using 80-digit Decimal."""
    ctx = decimal.Context(prec=80)

    def _log10_k(fa: Fraction, fb: Fraction, fc: Fraction) -> float:
        da = _frac_to_dec(fa, ctx)
        db = _frac_to_dec(fb, ctx)
        dc = _frac_to_dec(fc, ctx)
        tr = ctx.add(da, dc)
        det = ctx.subtract(ctx.multiply(da, dc), ctx.multiply(db, db))
        diff = ctx.subtract(da, dc)
        disc = ctx.sqrt(ctx.add(ctx.multiply(diff, diff), ctx.multiply(decimal.Decimal(4), ctx.multiply(db, db))))
        lam_max = ctx.divide(ctx.add(tr, disc), decimal.Decimal(2))
        lam_min = ctx.divide(det, lam_max)
        kap = ctx.divide(lam_max, lam_min)
        return float(ctx.log10(kap))

    fa, fb, fc = Fraction(a), Fraction(b), Fraction(c)
    k_raw = _log10_k(fa, fb, fc)

    e0 = dyadic_shift_f64(a)
    e1 = dyadic_shift_f64(c)
    s0 = Fraction(1 << (2 * e0), 1) if e0 >= 0 else Fraction(1, 1 << (-2 * e0))
    s1 = Fraction(1 << (2 * e1), 1) if e1 >= 0 else Fraction(1, 1 << (-2 * e1))
    s01_exp = e0 + e1
    s01 = Fraction(1 << s01_exp, 1) if s01_exp >= 0 else Fraction(1, 1 << (-s01_exp))
    k_dy = _log10_k(fa * s0, fb * s01, fc * s1)
    return k_raw, k_dy


def _sym3_eigs_dec(M_frac: Sequence[Sequence[Fraction]]) -> Tuple[decimal.Decimal, decimal.Decimal]:
    """80-digit Decimal cyclic Jacobi for exact (lam_min, lam_max) of symmetric 3x3 PD matrix."""
    ctx = decimal.Context(prec=80)
    A = [[_frac_to_dec(M_frac[i][j], ctx) for j in range(3)] for i in range(3)]
    eps = decimal.Decimal("1e-65")
    for _ in range(40):
        # Find largest off-diagonal entry
        p, q = 0, 1
        max_off = abs(A[0][1])
        for i, j in ((0, 2), (1, 2)):
            v = abs(A[i][j])
            if v > max_off:
                max_off = v
                p, q = i, j
        if max_off <= eps:
            break
        app, aqq, apq = A[p][p], A[q][q], A[p][q]
        tau = ctx.divide(ctx.subtract(aqq, app), ctx.multiply(decimal.Decimal(2), apq))
        rad = ctx.sqrt(ctx.add(decimal.Decimal(1), ctx.multiply(tau, tau)))
        if tau >= 0:
            t = ctx.divide(decimal.Decimal(1), ctx.add(tau, rad))
        else:
            t = ctx.divide(decimal.Decimal(-1), ctx.subtract(rad, tau))
        c = ctx.divide(decimal.Decimal(1), ctx.sqrt(ctx.add(decimal.Decimal(1), ctx.multiply(t, t))))
        s = ctx.multiply(t, c)
        # Rotate rows/cols p, q
        A[p][p] = ctx.subtract(app, ctx.multiply(t, apq))
        A[q][q] = ctx.add(aqq, ctx.multiply(t, apq))
        A[p][q] = decimal.Decimal(0)
        A[q][p] = decimal.Decimal(0)
        r_idx = 3 - p - q
        arp, arq = A[r_idx][p], A[r_idx][q]
        nrp = ctx.subtract(ctx.multiply(c, arp), ctx.multiply(s, arq))
        nrq = ctx.add(ctx.multiply(s, arp), ctx.multiply(c, arq))
        A[r_idx][p] = A[p][r_idx] = nrp
        A[r_idx][q] = A[q][r_idx] = nrq
    eigs = sorted([A[0][0], A[1][1], A[2][2]])
    # Refine lam_min using exact det / (lam_mid * lam_max) if extreme anisotropy
    c00 = M_frac[1][1] * M_frac[2][2] - M_frac[1][2] * M_frac[1][2]
    c01 = M_frac[0][2] * M_frac[1][2] - M_frac[0][1] * M_frac[2][2]
    c02 = M_frac[0][1] * M_frac[1][2] - M_frac[0][2] * M_frac[1][1]
    det_f = M_frac[0][0] * c00 + M_frac[0][1] * c01 + M_frac[0][2] * c02
    det_d = _frac_to_dec(det_f, ctx)
    lam_min = ctx.divide(det_d, ctx.multiply(eigs[1], eigs[2]))
    return lam_min, eigs[2]


def exact_cond3_log10(S: Sequence[Sequence[float]]) -> Tuple[float, float]:
    """Return (log10 kappa(S), log10 kappa(D S D)) for a symmetric 3x3 PD matrix."""
    ctx = decimal.Context(prec=80)
    F = [[Fraction(S[i][j]) for j in range(3)] for i in range(3)]
    lmin_u, lmax_u = _sym3_eigs_dec(F)
    k_raw = float(ctx.log10(ctx.divide(lmax_u, lmin_u)))

    e = [dyadic_shift_f64(S[i][i]) for i in range(3)]

    def pow2_frac(k: int) -> Fraction:
        return Fraction(1 << k, 1) if k >= 0 else Fraction(1, 1 << (-k))

    FD = [[F[i][j] * pow2_frac(e[i] + e[j]) for j in range(3)] for i in range(3)]
    lmin_d, lmax_d = _sym3_eigs_dec(FD)
    k_dy = float(ctx.log10(ctx.divide(lmax_d, lmin_d)))
    return k_raw, k_dy


# ================= Portable Pure-Python M5 Adaptive Wilkinson-Tube Guard =================


_SPLIT = float((1 << 27) + 1)


def _two_sum(a: float, b: float) -> Tuple[float, float]:
    s = a + b
    bb = s - a
    e = (a - (s - bb)) + (b - bb)
    return s, e


def _two_prod_veltkamp(a: float, b: float) -> Tuple[float, float]:
    """Exact IEEE-754 Dekker/Veltkamp product (identical on Python 3.10..3.14)."""
    p = a * b
    ca = _SPLIT * a
    a_hi = ca - (ca - a)
    a_lo = a - a_hi
    cb = _SPLIT * b
    b_hi = cb - (cb - b)
    b_lo = b - b_hi
    e = ((a_hi * b_hi - p) + a_hi * b_lo + a_lo * b_hi) + a_lo * b_lo
    return p, e


def _dd_add(a: Tuple[float, float], b: Tuple[float, float]) -> Tuple[float, float]:
    s1, s2 = _two_sum(a[0], b[0])
    t1, t2 = _two_sum(a[1], b[1])
    s2 += t1
    s1, s2 = _two_sum(s1, s2)
    s2 += t2
    return _two_sum(s1, s2)


def _dd_sub(a: Tuple[float, float], b: Tuple[float, float]) -> Tuple[float, float]:
    return _dd_add(a, (-b[0], -b[1]))


def _dd_mul_d(a: Tuple[float, float], b: float) -> Tuple[float, float]:
    p1, p2 = _two_prod_veltkamp(a[0], b)
    p2 += a[1] * b
    return _two_sum(p1, p2)


def _dekker_det2x2(a: float, b: float, c: float, d: float) -> Tuple[float, float]:
    return _dd_sub(_two_prod_veltkamp(a, d), _two_prod_veltkamp(b, c))


def py_m5_guard_2d(
    a: float, b: float, c: float, x: float, y: float, tau2: float
) -> Tuple[int, int]:
    """
    Pure-Python Adaptive Wilkinson-Tube Exact Guard (2D B-plane Mahalanobis).
    Returns (verdict, tier_used) with zero uncertified exits.
    """
    MAX_ARG = math.ldexp(1.0, 150)
    MAX_SM = math.ldexp(1.0, 460)
    UF_PAD = math.ldexp(1.0, -800)
    EPS_DET1 = math.ldexp(1.0, -49)
    EPS_M1 = math.ldexp(1.0, -47)

    # Tier 1a: Direct sound guard
    if (
        a > 0.0
        and c > 0.0
        and tau2 >= 0.0
        and (a + c + tau2) < MAX_ARG
        and (abs(x) + abs(y)) < MAX_ARG
    ):
        p_ac = a * c
        p_bb = b * b
        det1 = p_ac - p_bb
        S_det = p_ac + p_bb
        if det1 > EPS_DET1 * S_det + UF_PAD:
            x2 = x * x
            y2 = y * y
            c_x2 = c * x2
            a_y2 = a * y2
            two_bxy = (2.0 * b) * (x * y)
            q1 = (c_x2 + a_y2) - two_bxy
            S_q = (c_x2 + a_y2) + abs(two_bxy)
            m1 = tau2 * det1 - q1
            S_m = tau2 * S_det + S_q
            if S_m < MAX_SM:
                thr = EPS_M1 * S_m + UF_PAD
                if m1 > thr:
                    return 1, 1
                if m1 < -thr:
                    return 0, 1

    # Tier 1b / Tier 2: Dyadic Graded Congruence + Equivariant Dekker
    if (
        math.isfinite(a)
        and math.isfinite(b)
        and math.isfinite(c)
        and math.isfinite(x)
        and math.isfinite(y)
        and math.isfinite(tau2)
        and a > 0.0
        and c > 0.0
        and tau2 >= 0.0
    ):
        e0 = dyadic_shift_f64(a)
        e1 = dyadic_shift_f64(c)
        ta = math.ldexp(a, 2 * e0)
        tb = math.ldexp(b, e0 + e1)
        tc = math.ldexp(c, 2 * e1)
        tx = math.ldexp(x, e0)
        ty = math.ldexp(y, e1)
        SAFE_HI = math.ldexp(1.0, 200)
        SAFE_LO = math.ldexp(1.0, -200)
        if (
            SAFE_LO <= ta <= SAFE_HI
            and SAFE_LO <= tc <= SAFE_HI
            and abs(tb) <= SAFE_HI
            and abs(tx) <= SAFE_HI
            and abs(ty) <= SAFE_HI
            and tau2 <= SAFE_HI
        ):
            S_det = ta * tc + tb * tb
            S_q = tc * (tx * tx) + ta * (ty * ty) + 2.0 * abs(tb) * abs(tx * ty)
            S_m = tau2 * S_det + S_q
            if math.isfinite(S_m) and S_m <= math.ldexp(1.0, 450):
                det1 = (ta * tc) - (tb * tb)
                if det1 > EPS_DET1 * S_det + UF_PAD:
                    q1 = (tc * (tx * tx) + ta * (ty * ty)) - (2.0 * tb) * (tx * ty)
                    m1 = tau2 * det1 - q1
                    thr1 = EPS_M1 * S_m + UF_PAD
                    if m1 > thr1:
                        return 1, 1
                    if m1 < -thr1:
                        return 0, 1

                # Tier 2: Equivariant Dekker double-double
                det_dd = _dekker_det2x2(ta, tb, tb, tc)
                EPS_DET2 = math.ldexp(1.0, -96)
                EPS_M2 = math.ldexp(1.0, -92)
                if det_dd[0] > EPS_DET2 * S_det + UF_PAD:
                    x2 = _two_prod_veltkamp(tx, tx)
                    y2 = _two_prod_veltkamp(ty, ty)
                    cx2 = _dd_mul_d(x2, tc)
                    ay2 = _dd_mul_d(y2, ta)
                    xy = _two_prod_veltkamp(tx, ty)
                    two_bxy = _dd_mul_d(xy, 2.0 * tb)
                    q_dd = _dd_sub(_dd_add(cx2, ay2), two_bxy)
                    m_dd = _dd_sub(_dd_mul_d(det_dd, tau2), q_dd)
                    thr2 = EPS_M2 * S_m + UF_PAD
                    if m_dd[0] > thr2:
                        return 1, 2
                    if m_dd[0] < -thr2:
                        return 0, 2

    # Tier 3: Exact rational Fraction oracle (guaranteed exact)
    return exact_mahalanobis2_fraction(a, b, c, x, y, tau2), 3


# ================= Exact Statistical Tests (Zero SciPy) =================


def mcnemar_exact_two_sided(b: int, c: int) -> float:
    """Exact two-sided binomial McNemar p-value for discordant counts (b, c)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    # Exact sum_{i=0}^{k} C(n, i) * 2^{-(n-1)}, capped at 1.0
    num = sum(math.comb(n, i) for i in range(k + 1))
    # Compute 2 * num / 2^n safely in log-space if n is large so float never underflows prematurely
    if num == 0:
        return 0.0
    log2_p = 1.0 + math.log2(num) - n
    if log2_p >= 0.0:
        return 1.0
    if log2_p < -1074.0:
        # Subnormal float floor: return exact string/value representation as smallest positive or exp
        return 0.0
    return min(1.0, math.ldexp(1.0, 0) * (2.0 ** log2_p))


def mcnemar_exact_log10_p(b: int, c: int) -> float:
    """Exact log10(two-sided McNemar p-value) without IEEE-754 underflow (even at p = 10^-200)."""
    n = b + c
    if n == 0:
        return 0.0
    k = min(b, c)
    num = sum(math.comb(n, i) for i in range(k + 1))
    log10_p = (1.0 + math.log2(num) - n) * math.log10(2.0)
    return min(0.0, log10_p)


def fisher_exact_two_sided_log10(a: int, b: int, c: int, d: int) -> Tuple[float, float]:
    """
    Exact two-sided Fisher's exact test on 2x2 table [[a, b], [c, d]].
    Returns (p_float, log10_p_exact) without underflow.
    """
    r1 = a + b
    r2 = c + d
    c1 = a + c
    n = r1 + r2
    lo = max(0, c1 - r2)
    hi = min(r1, c1)
    denom = math.comb(n, c1)
    obs_num = math.comb(r1, a) * math.comb(r2, c1 - a)
    tail_num = 0
    for x in range(lo, hi + 1):
        w = math.comb(r1, x) * math.comb(r2, c1 - x)
        if w <= obs_num:
            tail_num += w
    if tail_num >= denom:
        return 1.0, 0.0
    log2_p = math.log2(tail_num) - math.log2(denom)
    log10_p = log2_p * math.log10(2.0)
    p_val = 0.0 if log2_p < -1074.0 else min(1.0, 2.0 ** log2_p)
    return p_val, min(0.0, log10_p)


def holm_bonferroni_log10(log10_pvals: Sequence[float]) -> List[Tuple[float, float]]:
    """
    Holm-Bonferroni step-down adjustment in log10 space (no underflow loss).
    Returns list of (p_adj_float, log10_p_adj) in original order.
    """
    m = len(log10_pvals)
    indexed = sorted(enumerate(log10_pvals), key=lambda kv: kv[1])
    adj_log10 = [0.0] * m
    running_max = -1e300
    for rank, (orig_idx, lp) in enumerate(indexed):
        factor = math.log10(m - rank)
        cand = min(0.0, lp + factor)
        running_max = max(running_max, cand)
        adj_log10[orig_idx] = running_max
    out: List[Tuple[float, float]] = []
    for lp in adj_log10:
        if lp >= 0.0:
            out.append((1.0, 0.0))
        elif lp < -323.0:
            out.append((0.0, lp))
        else:
            out.append((min(1.0, 10.0 ** lp), lp))
    return out
