"""Checks behind the matter-gravity / space-time map (see README.md in this directory).

Standard library only. The ``exact`` block uses int and fractions.Fraction and is
compared byte-for-byte by --check. The ``numerical`` block is deterministic float64
quadrature of textbook general-relativity formulas, plus one offset between the two
BTFR bin tables of the pinned Wave 3 script, and is compared within a stated tolerance.
Nothing here is a new physical result.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / 'results.json'
WAVE3 = HERE.parents[1] / 'wave3_empirical_audit.py'
WAVE3_SHA256 = 'b60038ff0cec5f2ff108c98b8db04420dbc564abde4350482c225fc4a4d343ba'
WL_SYSTEMATIC_DEX = 0.10          # the mass systematic wave3 assigns to lensing bins in its 12-bin fit
WAVE3_CERT = HERE.parents[1] / 'results' / 'wave3_empirical_certificates.json'
WAVE3_CERT_SHA256 = 'a44b03375f26452e66aac5324199e41aeb77092c668dbc2adf0342caccb32a7c'
HUBBLE_RATES_KMS_MPC = (67.4, 73.0)     # the two values this repository uses (C-07 and C-08)
WAVE11_CERT = HERE.parents[1] / 'results' / 'wave11_machian_pairing_certificates.json'
WAVE11_CERT_SHA256 = 'fed7d58b8959cc68073bbf2020c7dca895fb4bac0b07adb9d95c3bee56d1c94b'
WAVE11_OMEGA_M = (0.02237 + 0.1200 + 0.00064) / 0.6736 ** 2      # as in wave11_machian_pairing_unification.py
WAVE11_W0, WAVE11_WA = -0.75, -0.85                              # the inputs of C-29, not a fit
HBAR = 6.62607015e-34 / (2 * math.pi)                            # exact in the SI since 2019
K_B = 1.380649e-23                                               # exact in the SI since 2019
M_ELECTRON = 9.1093837015e-31                                    # kg, CODATA 2018, as G_WAVE10 is
# DESI DR2 (arXiv:2503.14738, Table V): posterior means and 68% errors of w0 for four data combinations
DESI_DR2_W0 = (('DESI+CMB', -0.42, 0.21), ('DESI+CMB+Pantheon+', -0.838, 0.055),
               ('DESI+CMB+Union3', -0.667, 0.088), ('DESI+CMB+DESY5', -0.752, 0.057))
SCALE_DIVISORS = (('c H0 / (2 pi)', 2 * math.pi),    # Milgrom's relation (C-07, C-18)
                  ('c H0 / 6', 6.0))                 # Verlinde (2017), Eq. 7.43
REL_TOL = 1e-9
ABS_TOL = 1e-14

# Inputs. Solar-system values are IAU 2015 nominal constants; the galaxy inputs repeat
# the constants of wave10_covariant_jeans_unification.py so that its 175.82 km/s value
# (certificate key milgrom_btfr_Lstar_vflat) is reproduced as an anchor.
C = 299792458.0
GM_SUN = 1.3271244e20
R_SUN = 6.957e8
GM_EARTH = 3.986004e14
R_EARTH = 6.3781e6
AU = 1.495978707e11
MARS_ORBIT_AU = 1.523679
G_WAVE10 = 6.67430e-11
M_SUN_WAVE10 = 1.98847e30
A0_WAVE10 = 1.20e-10
MPC = 3.085677581491367e22
H0_KMS_MPC = 67.4
GALAXY_MB_MSUN = 6.0e10
ZERO_GRAVITY_MSUN_PER_MPC3 = 0.9e12   # published mass per cubic Mpc of zero-gravity radius (COUNTERPARTS.md, sources)
WAVE10_VFLAT_ANCHOR_KMS = 175.82
ARCSEC = 180.0 * 3600.0 / math.pi
STAR_KAPPA = 0.3                  # 2m/R of the uniform-density star used in N7, N8 and N9


class ProbeError(Exception):
    """A check failed or an input was not as required."""


def require(cond, message):
    if not cond:
        raise ProbeError(message)


# --------------------------------------------------------------------------- exact

def pmul(a, b):
    out = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            out[i + j] += ai * bj
    return out


def series_div(num, den, order):
    """Power series of num/den through x**order (den[0] must be nonzero)."""
    require(den[0] != 0, 'series_div: zero constant term')
    num = list(num) + [Fraction(0)] * (order + 1)
    out = []
    for k in range(order + 1):
        acc = num[k]
        for j in range(1, min(k, len(den) - 1) + 1):
            acc -= den[j] * out[k - j]
        out.append(acc / den[0])
    return out


def fr(values):
    return [str(Fraction(v)) for v in values]


def exact_index_algebra():
    """Schwarzschild in isotropic radius rho, with x = m/(2 rho), m = GM/c^2.

    ruler factor  S(x) = (1+x)^2        (proper length per coordinate length)
    clock factor  T(x) = (1+x)/(1-x)    (coordinate time per proper time, 1/lapse)
    index         n(x) = S*T            (coordinate light slowness)
    """
    one = Fraction(1)
    s_poly = [one, Fraction(2), one]
    t_num, t_den = [one, one], [one, -one]
    n_num, n_den = pmul(s_poly, t_num), t_den
    order = 5
    s_series = series_div(s_poly, [one], order)
    t_series = series_div(t_num, t_den, order)
    n_series = series_div(n_num, n_den, order)
    # same series in u = m/rho = 2x
    n_series_u = [c / Fraction(2) ** k for k, c in enumerate(n_series)]
    lapse_times_ruler = pmul([one, -one], [one, one])          # (1-x)(1+x)
    areal_identity = [a - b for a, b in zip(pmul([one, one], [one, one]),
                                            [Fraction(0), Fraction(4), Fraction(0)])]
    checks = {
        'n_numerator_is_(1+x)^3': n_num == [one, Fraction(3), Fraction(3), one],
        'first_order_ruler_equals_first_order_clock': s_series[1] == t_series[1] == 2,
        'first_order_index_is_their_sum': n_series[1] == s_series[1] + t_series[1],
        'lapse_times_ruler_has_no_first_order_term': lapse_times_ruler == [one, Fraction(0), -one],
        'areal_lapse_squared_matches_(1-x)^2/(1+x)^2': areal_identity == pmul([one, -one], [one, -one]),
    }
    return {
        'ruler_series_in_x': fr(s_series),
        'clock_series_in_x': fr(t_series),
        'index_series_in_x': fr(n_series),
        'index_series_in_m_over_rho': fr(n_series_u),
        'lapse_times_ruler_polynomial_in_x': fr(lapse_times_ruler),
        'checks': checks,
    }


def poly_add(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def poly_derivative(a):
    return [k * c for k, c in enumerate(a)][1:] or [Fraction(0)]


def poly_integral_unit(a):
    """Integral over [0, 1]."""
    return sum(Fraction(c) / (k + 1) for k, c in enumerate(a))


def proper_time_gain(height):
    """Extra proper time of a clock on the path h(t), 0 <= t <= 1, over one left on the ground.

    Uniform field, first order, units g = T = c = 1: gain = integral of (h - h'^2 / 2). The first
    term is the faster clock rate higher up; the second is the slowing due to speed.
    """
    speed = poly_derivative(height)
    return poly_integral_unit(height) - poly_integral_unit(pmul(speed, speed)) / 2


def exact_proper_time_principle():
    """Free fall is the path of greatest proper time; no force term is used."""
    one = Fraction(1)
    free_fall = [Fraction(0), Fraction(1, 2), Fraction(-1, 2)]            # h = t (1 - t) / 2, h'' = -1
    best = proper_time_gain(free_fall)
    scaled = {str(k): str(proper_time_gain([k * c for c in free_fall]))
              for k in (Fraction(0), Fraction(1, 2), Fraction(9, 10), Fraction(11, 10), Fraction(3, 2), Fraction(2))}
    eps = Fraction(1, 7)
    second_variation = {}
    first_variation_vanishes = True
    for power in (1, 2, 3, 4):
        bump = pmul([Fraction(0)] * power + [one], [one, -one])        # t^power (1 - t), zero at both ends
        up = proper_time_gain(poly_add(free_fall, [eps * c for c in bump]))
        down = proper_time_gain(poly_add(free_fall, [-eps * c for c in bump]))
        bump_speed = poly_derivative(bump)
        loss = eps * eps * poly_integral_unit(pmul(bump_speed, bump_speed)) / 2
        first_variation_vanishes = first_variation_vanishes and up == down == best - loss
        second_variation[f't^{power} (1 - t)'] = str(-loss)
    return {
        'gain_on_free_fall_path_in_units_g2_T3_over_c2': str(best),
        'gain_on_rescaled_paths': scaled,
        'free_fall_beats_every_rescaled_path': all(Fraction(v) < best for v in scaled.values()),
        'first_variation_vanishes_and_second_is_negative': first_variation_vanishes,
        'change_for_perturbations_of_size_1_over_7': second_variation,
    }


def isotropic_clock_rate(x):
    """Schwarzschild clock rate in the isotropic chart, x = m / (2 rho)."""
    return (1 - x) / (1 + x)


def exact_horizon_mirror():
    """Two exact reflections of the field outside a mass.

    Mass reversal, x -> -x, turns the clock rate into its reciprocal. Inversion through the horizon,
    x -> 1/x, leaves every length unchanged and reverses the sign of the clock rate.
    """
    def areal(x):                                              # areal radius over m
        return (1 + x) ** 2 / (2 * x)

    def radial(x):                                             # proper radial length per unit of x, over m
        return (1 + x) ** 2 / (2 * x * x)

    samples = [Fraction(1, 7), Fraction(1, 3), Fraction(2, 5), Fraction(3, 4), Fraction(5, 2), Fraction(9)]
    clock = isotropic_clock_rate
    return {
        'mass_reversal_gives_reciprocal_clock_rate': all(clock(-x) * clock(x) == 1 for x in samples),
        'inversion_reverses_clock_rate': all(clock(1 / x) == -clock(x) for x in samples),
        'inversion_preserves_areal_radius': all(areal(1 / x) == areal(x) for x in samples),
        'inversion_preserves_radial_length': all(radial(1 / x) / (x * x) == radial(x) for x in samples),
        'fixed_surface_clock_rate': str(clock(Fraction(1))),
        'fixed_surface_areal_radius_over_m': str(areal(Fraction(1))),
        'sample_x': fr(samples),
        'clock_rate': fr([clock(x) for x in samples]),
        'clock_rate_after_inversion': fr([clock(1 / x) for x in samples]),
    }


# ------------------------------------------------------------- the mirror as a pair

def cx(re, im=0):
    """A complex rational, as a pair of Fractions."""
    return (Fraction(re), Fraction(im))


def cx_mul(a, b):
    return (a[0] * b[0] - a[1] * b[1], a[0] * b[1] + a[1] * b[0])


def cx_sum(terms):
    terms = list(terms)
    return (sum((v[0] for v in terms), Fraction(0)), sum((v[1] for v in terms), Fraction(0)))


def cx_conj(a):
    return (a[0], -a[1])


def near_side(op, vec):
    """(op x 1) on a pair vector vec[m][n]; m is the level on the near side, n on the far side."""
    d = len(vec)
    return [[cx_sum(cx_mul(op[m][k], vec[k][n]) for k in range(d)) for n in range(d)] for m in range(d)]


def far_side(op, vec):
    """(1 x op) on a pair vector."""
    d = len(vec)
    return [[cx_sum(cx_mul(op[n][k], vec[m][k]) for k in range(d)) for n in range(d)] for m in range(d)]


def mirror_conjugation(vec, swap=True, conjugate=True):
    """The reflection J of a pair vector: exchange the two sides and take complex conjugates."""
    d = len(vec)
    out = [[vec[n][m] if swap else vec[m][n] for n in range(d)] for m in range(d)]
    return [[cx_conj(v) if conjugate else v for v in row] for row in out]


def one_side_state(vec, near=True):
    """Density matrix left to one side when the other is not read."""
    d = len(vec)
    if near:
        return [[cx_sum(cx_mul(vec[a][k], cx_conj(vec[b][k])) for k in range(d)) for b in range(d)] for a in range(d)]
    return [[cx_sum(cx_mul(vec[k][a], cx_conj(vec[k][b])) for k in range(d)) for b in range(d)] for a in range(d)]


def proportional(a, b):
    """True if the pair vector a is a multiple of the pair vector b (the multiple may be zero)."""
    flat_a = [v for row in a for v in row]
    flat_b = [v for row in b for v in row]
    return all(cx_mul(flat_a[i], flat_b[j]) == cx_mul(flat_a[j], flat_b[i])
               for i in range(len(flat_a)) for j in range(len(flat_a)))


def exact_mirror_pair(far_clock_sign=-1, modular_exponent_doubled=1, swap=True, conjugate=True):
    """The published pair state across a horizon, on a ladder of three levels on each side.

    The state is sum_n t^n |n, n>, not normalised, with t = 1/2: the amplitude of level n is the square root
    of its Boltzmann weight (Israel 1976; for the wedges of flat space-time, Bisognano and Wichmann). The check
    is of that state's algebra in a finite model. It does not derive the state from a field theory.

    Level n has energy n on each side. A clock that runs forward on both sides is generated by H x 1 + 1 x H;
    one that runs backward on the far side, as the inversion of E4 requires, by H x 1 - 1 x H. With both clocks
    forward the pair changes while each side alone, and so the amount of entanglement, stays exactly as it was.
    """
    d, t = 3, Fraction(1, 2)
    zero = cx(0)
    pair = [[cx(t ** n) if m == n else zero for n in range(d)] for m in range(d)]

    def clock(vec, sign):
        return [[cx_mul(cx(m + sign * n), vec[m][n]) for n in range(d)] for m in range(d)]

    turn = cx(Fraction(3, 5), Fraction(4, 5))               # a phase of unit size: the clocks run for a while

    def phase(k):
        out = cx(1)
        for _ in range(abs(k)):
            out = cx_mul(out, turn if k > 0 else cx_conj(turn))
        return out

    def run(vec, sign):
        return [[cx_mul(phase(m + sign * n), vec[m][n]) for n in range(d)] for m in range(d)]

    def modular_root(vec):                                  # Delta^(1/2), Delta = rho x rho^(-1), rho = diag(t^2n)
        return [[cx_mul(cx(t ** (modular_exponent_doubled * (m - n))), vec[m][n]) for n in range(d)]
                for m in range(d)]

    def reflect(vec):
        return mirror_conjugation(vec, swap=swap, conjugate=conjugate)

    def dagger(op):
        return [[cx_conj(op[n][m]) for n in range(d)] for m in range(d)]

    def conj(op):
        return [[cx_conj(v) for v in row] for row in op]

    lowering = [[cx(1) if n == m + 1 else zero for n in range(d)] for m in range(d)]
    generic = [[cx(1, 2), cx(0), cx(Fraction(1, 2))],
               [cx(0, -1), cx(3), cx(2, -1)],
               [cx(Fraction(1, 3)), cx(1, 1), cx(-2)]]
    other = [[cx(0, 1), cx(2), cx(-1)],
             [cx(1), cx(Fraction(1, 4), 1), cx(0)],
             [cx(5), cx(0, -3), cx(1, 1)]]
    sample = [[cx(1), cx(0, 1), cx(2)],
              [cx(-1, 1), cx(Fraction(1, 2)), cx(0)],
              [cx(3), cx(0, -2), cx(1, -1)]]
    operators = (lowering, generic, other)
    near = one_side_state(pair)
    weights = [near[n][n][0] for n in range(d)]
    return {
        'levels': d,
        'amplitude_ratio': str(t),
        'boltzmann_factor': str(t * t),
        'one_side_weights': fr(weights),
        'one_side_is_thermal_on_the_ladder': (
            all(near[a][b] == zero for a in range(d) for b in range(d) if a != b)
            and all(weights[n + 1] == t * t * weights[n] for n in range(d - 1))
            and one_side_state(pair, near=False) == near),
        'stationary_with_the_far_clock_as_given': proportional(clock(pair, far_clock_sign), pair),
        'stationary_with_the_far_clock_flipped': proportional(clock(pair, -far_clock_sign), pair),
        'far_clock_sign': far_clock_sign,
        'a_while_with_the_far_clock_as_given_changes_nothing': run(pair, far_clock_sign) == pair,
        'a_while_with_the_far_clock_flipped_changes_the_pair': not proportional(run(pair, -far_clock_sign), pair),
        'and_then_changes_neither_side_alone': (
            one_side_state(run(pair, -far_clock_sign)) == near
            and one_side_state(run(pair, -far_clock_sign), near=False) == near),
        'and_then_the_reflection_no_longer_fixes_the_pair': reflect(run(pair, -far_clock_sign))
        != run(pair, -far_clock_sign),
        'reflection_fixes_the_pair': reflect(pair) == pair,
        'reflection_twice_is_the_identity': reflect(reflect(sample)) == sample,
        'reflection_and_modular_root_give_the_adjoint': all(
            reflect(modular_root(near_side(op, pair))) == near_side(dagger(op), pair) for op in operators),
        'reflection_moves_near_operators_to_the_far_side': all(
            reflect(near_side(op, reflect(sample))) == far_side(conj(op), sample) for op in operators),
        'moved_operators_commute_with_near_operators': all(
            near_side(b, reflect(near_side(a, reflect(sample))))
            == reflect(near_side(a, reflect(near_side(b, sample))))
            for a in operators for b in operators),
    }


MIRROR_AMPLITUDES = (Fraction(0), Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), Fraction(1))


def mirror_mode_ledger(t, count_far_side=True):
    """One two-level mode on each side in the pair state |0,0> + t |1,1> (not normalised).

    Shares of the near side's state: what still interferes (wave), the imbalance of its two levels (amplitude),
    and what the far side holds (record). The record share is computed from the far side's own state, as twice
    its lack of purity; the near side's lost coherence is not used.
    """
    require(0 <= t <= 1, 'mirror_mode_ledger: amplitude ratio must lie in [0, 1]')
    zero = cx(0)
    pair = [[cx(1), zero], [zero, cx(t)]]
    near = one_side_state(pair)
    far = one_side_state(pair, near=False)
    trace = near[0][0][0] + near[1][1][0]
    wave = 4 * (near[0][1][0] ** 2 + near[0][1][1] ** 2) / trace ** 2
    amplitude = ((near[0][0][0] - near[1][1][0]) / trace) ** 2
    far_trace = far[0][0][0] + far[1][1][0]
    far_purity = sum(cx_mul(far[a][b], far[b][a])[0] for a in range(2) for b in range(2)) / far_trace ** 2
    record = 2 * (1 - far_purity) if count_far_side else Fraction(0)

    quarter_turn = [[cx(1), zero], [zero, cx(0, 1)]]
    exchange = [[zero, cx(1)], [cx(1), zero]]
    rotation = [[cx(Fraction(3, 5)), cx(Fraction(4, 5))], [cx(Fraction(-4, 5)), cx(Fraction(3, 5))]]
    untouched = all(one_side_state(far_side(op, pair)) == near for op in (quarter_turn, exchange, rotation))

    def piles(readings):                                    # near-side vectors sorted by a reading of the far side
        return [[cx_sum(cx_mul(pair[m][n], cx_conj(b[n])) for n in range(2)) for m in range(2)] for b in readings]

    def visibility_squared(v):
        norm = v[0][0] ** 2 + v[0][1] ** 2 + v[1][0] ** 2 + v[1][1] ** 2
        cross = cx_mul(v[0], cx_conj(v[1]))
        return 4 * (cross[0] ** 2 + cross[1] ** 2) / norm ** 2

    diagonal = piles(([cx(1), cx(1)], [cx(1), cx(-1)]))
    levels = piles(([cx(1), zero], [zero, cx(1)]))
    crosses = [cx_mul(v[0], cx_conj(v[1])) for v in diagonal]
    return {
        't': t, 'wave_share': wave, 'amplitude_share': amplitude, 'record_share': record,
        'total': wave + amplitude + record,
        'far_side_operations_leave_the_near_side_unchanged': untouched,
        'sorted_on_the_diagonal_visibility_squared': [visibility_squared(v) for v in diagonal],
        'sorted_piles_are_complementary': cx_sum(crosses) == zero,
        'sorted_on_the_levels_visibility_squared': [visibility_squared(v) for v in levels if v != [zero, zero]],
    }


def exact_mirror_ledger(count_far_side=True):
    """A mode pair across the mirror, scored with the ledger of the double-slit study.

    The pair |0,0> + t |1,1> is that study's joint state with transmission t and a perfect record, so its
    shares must be the same fractions (continuum, studies/observer-capture-double-slit, ledger(t, 0, 1)).
    """
    rows = [mirror_mode_ledger(t, count_far_side) for t in MIRROR_AMPLITUDES]
    return {
        'cases': len(rows),
        'shares_always_sum_to_one': all(r['total'] == 1 for r in rows),
        'nothing_interferes_on_one_side_alone': all(r['wave_share'] == 0 for r in rows),
        'no_far_side_operation_shows_on_the_near_side': all(
            r['far_side_operations_leave_the_near_side_unchanged'] for r in rows),
        'sorting_on_the_far_reading_returns_the_record_share': all(
            v == r['record_share'] for r in rows for v in r['sorted_on_the_diagonal_visibility_squared']),
        'sorted_piles_cancel_when_added': all(r['sorted_piles_are_complementary'] for r in rows),
        'sorting_on_the_levels_returns_nothing': all(
            v == 0 for r in rows for v in r['sorted_on_the_levels_visibility_squared']),
        'rows': [{'amplitude_ratio': str(r['t']), 'boltzmann_factor': str(r['t'] ** 2),
                  'wave_share': str(r['wave_share']), 'amplitude_share': str(r['amplitude_share']),
                  'record_share': str(r['record_share'])} for r in rows],
    }


def isotropic_clock_rate_slope(x):
    """d(clock rate)/dx in the isotropic chart. Hand-derived; E8 brackets it between exact secants."""
    return Fraction(-2) / (1 + x) ** 2


def exact_mirror_first_law(entropy_per_area=Fraction(1, 4)):
    """Mass as the flux of the clock-rate slope, evaluated on the mirror's fixed surface. Units G = c = hbar = k = 1.

    Outward proper length is m (1+x)^2 / (2 x^2) per unit decrease of x; the areal radius is m (1+x)^2 / (2x).
    The mass read from time through a sphere is slope times area over 4 pi (matter-time note, F2). On the fixed
    surface the slope is the surface gravity kappa; the temperature is kappa / (2 pi) and the entropy is
    entropy_per_area times the area. The factors of pi cancel, so everything here is rational.
    """
    def areal(x, m):
        return m * (1 + x) ** 2 / (2 * x)

    def length_per_x(x, m):
        return m * (1 + x) ** 2 / (2 * x * x)

    def time_mass(x, m, away_from_throat_is_increasing_x=False):
        direction = 1 if away_from_throat_is_increasing_x else -1
        return direction * isotropic_clock_rate_slope(x) / length_per_x(x, m) * areal(x, m) ** 2

    def kappa(m):
        return -isotropic_clock_rate_slope(Fraction(1)) / length_per_x(Fraction(1), m)

    def entropy_over_pi(m):
        return 4 * entropy_per_area * areal(Fraction(1), m) ** 2

    step = Fraction(1, 10 ** 6)
    near = [Fraction(1, 7), Fraction(1, 3), Fraction(2, 5), Fraction(3, 4), Fraction(1)]
    masses = [Fraction(1), Fraction(5, 2)]
    clock = isotropic_clock_rate
    bracketed = all((clock(x) - clock(x - step)) / step < isotropic_clock_rate_slope(x)
                    < (clock(x + step) - clock(x)) / step
                    and (clock(x + step) - 2 * clock(x) + clock(x - step)) / step < Fraction(1, 10 ** 5)
                    for x in near)
    third = Fraction(1, 3)
    return {
        'slope_formula_lies_between_exact_secants': bracketed,
        'time_mass_is_m_through_every_sphere': all(time_mass(x, m) == m for x in near for m in masses),
        'time_mass_on_the_far_side_counted_on_this_clock_is_minus_m': all(
            time_mass(1 / x, m, away_from_throat_is_increasing_x=True) == -m for x in near[:-1] for m in masses),
        'surface_gravity_times_m': str(kappa(masses[1]) * masses[1]),
        'fixed_surface_area_over_4_pi_m_squared': str(areal(Fraction(1), masses[1]) ** 2 / masses[1] ** 2),
        'mass_is_surface_gravity_times_area_over_4_pi': all(
            kappa(m) * areal(Fraction(1), m) ** 2 == m for m in masses),
        'mass_over_two_T_S': fr([m / (kappa(m) * entropy_over_pi(m)) for m in masses]),
        'T_dS_over_dM': fr([kappa(m) * (entropy_over_pi(m + third) - entropy_over_pi(m - third)) / (2 * third) / 2
                            for m in masses]),
        'thermal_period_over_pi_m': str(2 / (kappa(masses[1]) * masses[1])),
        'entropy_per_area': str(entropy_per_area),
    }


# ------------------------------------------------------------------- equilibrium

def pderiv(poly):
    """Derivative of a polynomial given as a list of coefficients, lowest power first."""
    return [k * c for k, c in enumerate(poly)][1:] or [Fraction(0)]


def peval(poly, x):
    return sum((c * x ** k for k, c in enumerate(poly)), Fraction(0))


def pint(poly, upper):
    """Integral of a polynomial from 0 to upper."""
    return sum((c * upper ** (k + 1) / (k + 1) for k, c in enumerate(poly)), Fraction(0))


def exact_balance_points(pressure_weight=3):
    """Where matter's pull and the vacuum's push cancel, and what happens beside those places.

    (a) A mass M in vacuum energy (E5), G = c = 1, N^2 = 1 - 2M/r - r^2/R^2 with R^2 = 3/Lambda. A body held at
    r is pushed outward by -m_time(r)/r^2, where m_time = M + (1 - w) r^3/(2 R^2) and w = 3 counts the vacuum's
    pressure. (b) A closed universe of dust and vacuum energy in units 8 pi G / 3 = 1, where Lambda = 3 rho_v:
    the scale factor obeys (a''/a) = -(rho_m + (1 - w) rho_v)/2 and dust thins as the cube of the scale.
    """
    w = pressure_weight
    mass, big = Fraction(1, 2), Fraction(4)
    lam = 3 / big ** 2

    def push(r):
        return -(mass + (1 - w) * r ** 3 / (2 * big ** 2)) / r ** 2

    def push_slope(r):                                       # hand-derived; bracketed below by exact secants
        return 2 * mass / r ** 3 - (1 - w) / (2 * big ** 2)

    neutral, h, tiny = Fraction(2), Fraction(1, 10), Fraction(1, 10 ** 6)
    bracketed = ((push(neutral + tiny) - push(neutral)) / tiny < push_slope(neutral)
                 < (push(neutral) - push(neutral - tiny)) / tiny)

    rho_v = Fraction(1)
    rho_m = (w - 1) * rho_v                                  # the density of dust that balances this vacuum

    def pace(scale):                                         # (a''/a) when the balanced universe is rescaled
        return -(rho_m / scale ** 3 + (1 - w) * rho_v) / 2

    def pace_slope(scale):                                   # hand-derived; bracketed below by exact secants
        return 3 * rho_m / (2 * scale ** 4)

    curvature = rho_m + rho_v                                # k/a^2 that makes the expansion rate zero
    one = Fraction(1)
    pace_bracketed = ((pace(one + tiny) - pace(one)) / tiny < pace_slope(one)
                      < (pace(one) - pace(one - tiny)) / tiny)
    return {
        'pressure_weight': w,
        'neutral_radius': str(neutral),
        'push_at_the_neutral_radius': str(push(neutral)),
        'a_body_just_inside_falls_in': push(neutral - h) < 0,
        'a_body_just_outside_recedes': push(neutral + h) > 0,
        'slope_formulas_lie_between_exact_secants': bracketed and pace_bracketed,
        'neutral_radius_growth_rate_squared_over_lambda': str(push_slope(neutral) / lam),
        'balanced_dust_density_over_vacuum_density': str(rho_m / rho_v),
        'balanced_universe_stands_still': pace(Fraction(1)) == 0,
        'a_slightly_larger_universe_speeds_up': pace(1 + h) > 0,
        'a_slightly_smaller_universe_falls_in': pace(1 - h) < 0,
        'balanced_universe_curvature_over_lambda': str(curvature / (3 * rho_v)),
        'balanced_universe_growth_rate_squared_over_lambda': str(pace_slope(one) / (3 * rho_v)),
    }


def exact_mirror_balance(radiation_entropy_factor=Fraction(4, 3)):
    """Thermal balance at the mirror. Units G = c = hbar = k = 1.

    (a) On the ladder of E6 one side gives up a quantum t^2 times as readily as it takes one: detailed balance
    at the Boltzmann factor. (b) Temperature times mass is the same for every mass (E8), so a hole that gains
    energy cools. (c) A hole of mass M beside radiation of energy E in a closed box. With the radiation at u
    times the balance temperature its energy is E u^4, the hole has M + E (1 - u^4), and the total entropy over
    pi is 4 M(u)^2 + f 8 M E u^3, where f = 4/3 is the entropy of radiation per unit of energy over temperature.
    """
    d, t = 3, Fraction(1, 2)
    weights = [t ** (2 * n) for n in range(d)]
    able_to_emit = sum(weights[1:])
    able_to_absorb = sum(weights[:-1])

    def kappa(m):
        return -isotropic_clock_rate_slope(Fraction(1)) / (m * 2)       # slope over proper length at x = 1

    def entropy_over_pi(hole, radiation):                   # a polynomial in u, lowest power first
        m_of_u = [hole + radiation, Fraction(0), Fraction(0), Fraction(0), -radiation]
        total = [4 * c for c in pmul(m_of_u, m_of_u)]
        total[3] += radiation_entropy_factor * 8 * hole * radiation
        return total

    hole = Fraction(1)
    rows = []
    for share in (Fraction(1, 5), Fraction(1, 4), Fraction(1, 3)):
        total = entropy_over_pi(hole, share * hole)
        first = peval(pderiv(total), Fraction(1))
        second = peval(pderiv(pderiv(total)), Fraction(1))
        rows.append({'radiation_energy_over_hole_mass': str(share),
                     'entropy_is_stationary_at_equal_temperatures': first == 0,
                     'second_variation_over_pi': str(second)})
    return {
        'boltzmann_factor': str(t * t),
        'weight_able_to_emit_over_weight_able_to_absorb': str(able_to_emit / able_to_absorb),
        'temperature_times_mass_times_8_pi': fr(
            [4 * kappa(m) * m for m in (Fraction(1), Fraction(5, 2), Fraction(7))]),
        'a_heavier_hole_is_colder': kappa(Fraction(5, 2)) < kappa(Fraction(1)),
        'box': rows,
        'hole_share_of_the_energy_at_the_margin': str(1 / (1 + Fraction(1, 4))),
        'radiation_entropy_factor': str(radiation_entropy_factor),
    }


SMALL_BALL_AREA_COEFFICIENT = Fraction(1, 15)    # area lost at fixed volume: (4 pi / 15) l^4 G_00 for a small ball
BALL_PROFILES = (('uniform', [Fraction(1)]),
                 ('thinning outward', [Fraction(1), Fraction(0), Fraction(-1)]),
                 ('thinning linearly', [Fraction(1), Fraction(-1)]),
                 ('hollow', [Fraction(0), Fraction(0), Fraction(1)]))


def exact_ball_balance(entropy_per_area=Fraction(1, 4), ruler_share=Fraction(1)):
    """Matter in a ball: the record it adds against the record its boundary loses. Weak field, first order.

    Units G = c = hbar = k = 1, ball of areal radius 1, density rho(r) a polynomial. The radial ruler is
    stretched by 1 + ruler_share m(r)/r, where ruler_share = 1 is the ruler half of the index (map, E1). The
    ball then holds more volume than a flat ball of the same surface; put the other way, at equal volume it
    has less surface. The boundary's record changes by entropy_per_area times that loss of area. The matter's
    record changes by 2 pi times its energy weighted by (1 - r^2)/2, the first law of entanglement for a ball.
    Factors of pi are divided out: both records are given over 8 pi^2.
    """
    r_squared = [Fraction(0), Fraction(0), Fraction(1)]
    weight = [Fraction(1, 2), Fraction(0), Fraction(-1, 2)]
    rows = []
    for name, rho in BALL_PROFILES:
        shell = pmul(rho, r_squared)                                    # rho r^2
        mass = [Fraction(0)] + [c / (k + 1) for k, c in enumerate(shell)]          # m(r) / (4 pi)
        total = peval(mass, Fraction(1))
        volume_excess = ruler_share * pint(pmul([Fraction(0), Fraction(1)], mass), Fraction(1))   # over 16 pi^2
        area_record = -4 * entropy_per_area * volume_excess             # over 8 pi^2
        matter_record = pint(pmul(weight, shell), Fraction(1))          # over 8 pi^2
        rows.append({
            'profile': name,
            'matter_record_over_8_pi_squared': str(matter_record),
            'boundary_record_over_8_pi_squared': str(area_record),
            'sum': str(matter_record + area_record),
            'area_lost_over_pi_M': str(8 * volume_excess / total),
        })
    uniform_mass = [Fraction(0), Fraction(0), Fraction(0), Fraction(1, 3)]
    return {
        'rows': rows,
        'records_cancel_for_every_profile': all(r['sum'] == '0' for r in rows),
        'uniform_ball_radius_excess_over_M': str(ruler_share * pint(uniform_mass[1:], Fraction(1)) * 3),
        'uniform_ball_equal_volume_flat_radius_excess_over_M': str(
            ruler_share * pint(pmul([Fraction(0), Fraction(1)], uniform_mass), Fraction(1)) * 3),
        'uniform_ball_area_lost_from_einstein_tensor_over_pi_M': str(4 * SMALL_BALL_AREA_COEFFICIENT * 8 * 3 / 4),
        'entropy_per_area': str(entropy_per_area),
        'ruler_share': str(ruler_share),
    }


def exact_vacuum_atom(pressure_weight=3):
    """A mass M in vacuum energy (Schwarzschild-de Sitter), units G = c = 1.

    N^2 = 1 - 2M/r - r^2/R^2. The mass read from space is (r/2)(1 - N^2); the mass read from time is
    (r^2/2) d(N^2)/dr. With rho V = r^3 / (2 R^2) the vacuum energy inside r, the first should be
    M + rho V and the second M + (1 - w) rho V, where w = 3 counts the vacuum's pressure, p = -rho.
    """
    mass, horizon = Fraction(1, 2), Fraction(4)
    r_times_n2 = [-2 * mass, Fraction(1), Fraction(0), -1 / horizon ** 2]            # polynomial r N^2
    space_mass = [c / 2 for c in poly_add([Fraction(0), Fraction(1)], [-c for c in r_times_n2])]
    slope = poly_derivative(r_times_n2)                                             # d(r N^2)/dr
    time_mass = [c / 2 for c in poly_add(pmul([Fraction(0), Fraction(1)], slope), [-c for c in r_times_n2])]
    vacuum = [Fraction(0), Fraction(0), Fraction(0), 1 / (2 * horizon ** 2)]          # rho V
    neutral = Fraction(2)                                                           # neutral^3 = M R^2

    def value(poly, r):
        return sum(c * r ** k for k, c in enumerate(poly))

    return {
        'mass': str(mass), 'vacuum_horizon_radius': str(horizon),
        'space_mass_is_M_plus_vacuum_energy': space_mass == poly_add([mass], vacuum),
        'time_mass_is_M_minus_twice_vacuum_energy':
            time_mass == poly_add([mass], [(1 - pressure_weight) * c for c in vacuum]),
        'neutral_radius': str(neutral),
        'neutral_radius_cubed_equals_M_R_squared': neutral ** 3 == mass * horizon ** 2,
        'time_mass_at_neutral_radius': str(value(time_mass, neutral)),
        'space_mass_at_neutral_radius_over_M': str(value(space_mass, neutral) / mass),
        'clock_rate_squared_at_neutral_radius': str(value(r_times_n2, neutral) / neutral),
        'time_mass_beyond_neutral_radius_is_negative': value(time_mass, neutral + Fraction(1, 2)) < 0,
    }


def grid_laplacian(side):
    """Dirichlet-grounded Laplacian of a side^3 cubic grid, integer entries."""
    idx = {}
    for i in range(side):
        for j in range(side):
            for k in range(side):
                idx[(i, j, k)] = len(idx)
    n = len(idx)
    mat = [[0] * n for _ in range(n)]
    for (i, j, k), a in idx.items():
        mat[a][a] = 6
        for di, dj, dk in ((1, 0, 0), (0, 1, 0), (0, 0, 1)):
            nb = (i + di, j + dj, k + dk)
            if nb in idx:
                b = idx[nb]
                mat[a][b] = mat[b][a] = -1
    return mat, idx


def inverse_exact(mat):
    n = len(mat)
    aug = [[Fraction(v) for v in row] + [Fraction(int(i == r)) for i in range(n)]
           for r, row in enumerate(mat)]
    for col in range(n):
        piv = next((r for r in range(col, n) if aug[r][col] != 0), None)
        require(piv is not None, 'inverse_exact: singular matrix')
        aug[col], aug[piv] = aug[piv], aug[col]
        p = aug[col][col]
        aug[col] = [v / p for v in aug[col]]
        for r in range(n):
            if r != col and aug[r][col] != 0:
                f = aug[r][col]
                aug[r] = [v - f * w for v, w in zip(aug[r], aug[col])]
    return [row[n:] for row in aug]


def charpoly_int(mat):
    """Faddeev-LeVerrier over the integers: det(t I - A) = sum c[k] t^(n-k)."""
    n = len(mat)
    sparse = [[(j, v) for j, v in enumerate(row) if v] for row in mat]
    m = [[int(i == j) for j in range(n)] for i in range(n)]
    coeffs = [1]
    for k in range(1, n + 1):
        am = [[sum(v * m[j][col] for j, v in sparse[i]) for col in range(n)] for i in range(n)]
        trace = sum(am[i][i] for i in range(n))
        require(trace % k == 0, 'charpoly_int: non-integer coefficient')
        ck = -trace // k
        coeffs.append(ck)
        m = [[am[i][j] + (ck if i == j else 0) for j in range(n)] for i in range(n)]
    return coeffs


def integer_matrix(rows):
    require(all(Fraction(v).denominator == 1 for row in rows for v in row),
            'integer_matrix: entry is not an integer')
    return [[int(v) for v in row] for row in rows]


def sign_changes(seq):
    signs = [1 if v > 0 else -1 for v in seq if v != 0]
    return sum(1 for a, b in zip(signs, signs[1:]) if a != b)


def inertia_by_descartes(mat):
    """(n_plus, n_minus, n_zero) of a symmetric integer matrix.

    All roots of the characteristic polynomial are real, so Descartes' rule counts
    positive and negative roots exactly.
    """
    coeffs = charpoly_int(mat)
    n = len(mat)
    zero = 0
    while zero < n and coeffs[n - zero] == 0:
        zero += 1
    plus = sign_changes(coeffs)
    minus = sign_changes([c * (-1) ** (n - k) for k, c in enumerate(coeffs)])
    require(plus + minus + zero == n, 'inertia_by_descartes: counts do not add up')
    return [plus, minus, zero]


def joint_form(lap):
    """Twice the static Newtonian energy form on (rho, Phi), units 4 pi G = 1.

    W(rho, Phi) = (1/2) Phi^T K Phi + rho^T Phi, with K = -Laplacian > 0.
    2W has block matrix [[0, I], [I, K]].
    """
    n = len(lap)
    top = [[0] * n + [int(i == j) for j in range(n)] for i in range(n)]
    bottom = [[int(i == j) for j in range(n)] + list(lap[i]) for i in range(n)]
    return top + bottom


def exact_schur_elimination():
    """Eliminating the potential leaves a negative-definite mass-mass form."""
    side = 3
    lap, idx = grid_laplacian(side)
    n = len(lap)
    inv = inverse_exact(lap)
    # Schur complement of the Phi block in W: 0 - (I)(K)^(-1)(I)/2 = -K^(-1)/2
    schur = [[-v / 2 for v in row] for row in inv]
    back = [[sum(Fraction(lap[i][k]) * (-2 * schur[k][j]) for k in range(n)) for j in range(n)]
            for i in range(n)]
    identity_ok = all(back[i][j] == int(i == j) for i in range(n) for j in range(n))
    entries = [v for row in schur for v in row]
    det = charpoly_int(lap)[n] * (-1) ** n
    # 2 |det K| times the Schur complement is an integer matrix with the same inertia
    eliminated_inertia = inertia_by_descartes(integer_matrix([[-v * abs(det) for v in row] for row in inv]))
    centre = idx[(1, 1, 1)]
    corner = idx[(0, 0, 0)]
    far = idx[(2, 2, 2)]
    return {
        'grid': f'{side}x{side}x{side} cubic grid, potential grounded on the boundary',
        'nodes': n,
        'schur_is_minus_half_inverse_laplacian': identity_ok,
        'all_mass_mass_entries_negative': all(v < 0 for v in entries),
        'least_negative_entry': str(max(entries)),
        'most_negative_entry': str(min(entries)),
        'self_energy_centre_node': str(schur[centre][centre]),
        'pair_energy_opposite_corners': str(2 * schur[corner][far]),
        'inertia_joint_form_plus_minus_zero': inertia_by_descartes(joint_form(lap)),
        'inertia_field_block_plus_minus_zero': inertia_by_descartes(lap),
        'inertia_eliminated_form_plus_minus_zero': eliminated_inertia,
        'laplacian_determinant': str(det),
    }


# ----------------------------------------------------------------------- numerical

def gauss_legendre(n):
    nodes, weights = [], []
    for i in range(1, n + 1):
        x = math.cos(math.pi * (i - 0.25) / (n + 0.5))
        dp = 1.0
        for _ in range(100):
            p0, p1 = 1.0, x
            for k in range(2, n + 1):
                p0, p1 = p1, ((2 * k - 1) * x * p1 - (k - 1) * p0) / k
            dp = n * (x * p1 - p0) / (x * x - 1.0)
            dx = p1 / dp
            x -= dx
            if abs(dx) < 1e-15:
                break
        nodes.append(x)
        weights.append(2.0 / ((1.0 - x * x) * dp * dp))
    return nodes, weights


GL_NODES, GL_WEIGHTS = gauss_legendre(160)


def integrate(fn, lo, hi):
    half, mid = 0.5 * (hi - lo), 0.5 * (hi + lo)
    return half * sum(w * fn(mid + half * x) for x, w in zip(GL_NODES, GL_WEIGHTS))


# Isotropic media: index n(x) with x = m/(2 rho), and the divided difference
# dn(a, c) = (n(a) - n(c)) / (a - c) written without cancellation.
MEDIA = {
    'full (clock and ruler)': (
        lambda x: (1 + x) ** 3 / (1 - x),
        lambda a, c: (4 + 3 * (a + c) + (a - c) ** 2 - a * c * (a + c)) / ((1 - a) * (1 - c)),
    ),
    'clock only': (
        lambda x: (1 + x) / (1 - x),
        lambda a, c: 2 / ((1 - a) * (1 - c)),
    ),
    'ruler only': (
        lambda x: (1 + x) ** 2,
        lambda a, c: 2 + a + c,
    ),
    'exponential': (
        lambda x: math.exp(4 * x),
        lambda a, c: math.exp(4 * c) * (math.expm1(4 * (a - c)) / (a - c) if a != c else 4.0),
    ),
}


def deflection_medium(name, x0):
    """Bending angle of a ray whose closest approach is x0 = m/(2 rho0), via Bouguer's law."""
    n, dn = MEDIA[name]
    n0 = n(x0)

    def integrand(phi):
        s = math.sin(phi)
        q = x0 * dn(x0, x0 * s) * (n0 + n(x0 * s)) / (n0 * n0 * (1 + s))
        return 2.0 * math.expm1(-0.5 * math.log1p(-q))

    return integrate(integrand, 0.0, 0.5 * math.pi)


def impact_parameter_medium(name, x0):
    return MEDIA[name][0](x0) / (2 * x0)                       # in units of m


def x0_for_impact(name, b_over_m):
    lo, hi = 1e-14, 1e-2
    require(impact_parameter_medium(name, hi) < b_over_m < impact_parameter_medium(name, lo),
            'x0_for_impact: impact parameter outside weak-field bracket')
    for _ in range(200):
        mid = math.sqrt(lo * hi)
        if impact_parameter_medium(name, mid) > b_over_m:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def deflection_geodesic(r0_over_m):
    """Schwarzschild null geodesic in areal radius; r0 is the closest approach."""
    u0 = 1.0 / r0_over_m

    def integrand(phi):
        s = math.sin(phi)
        q = 2 * u0 * (1 + s + s * s) / (1 + s)
        return 2.0 * math.expm1(-0.5 * math.log1p(-q))

    return integrate(integrand, 0.0, 0.5 * math.pi)


def golden_min(fn, lo, hi):
    g = (math.sqrt(5.0) - 1) / 2
    a, b = lo, hi
    for _ in range(200):
        c, d = b - g * (b - a), a + g * (b - a)
        if fn(c) < fn(d):
            b = d
        else:
            a = c
    x = 0.5 * (a + b)
    return x, fn(x)


def numerical_two_charts():
    """The medium picture and the geodesic picture give one bending angle."""
    rows = []
    for r0 in (6.0, 10.0, 30.0, 100.0, 1.0e4, R_SUN * C * C / GM_SUN):
        b = r0 / math.sqrt(1 - 2 / r0)
        x0 = 1.0 / (r0 - 1 + math.sqrt(r0 * r0 - 2 * r0))        # m/(2 rho0)
        medium = deflection_medium('full (clock and ruler)', x0)
        geodesic = deflection_geodesic(r0)
        y = 1.0 / b
        series = 4 * y + 15 * math.pi / 4 * y ** 2 + 128 / 3 * y ** 3 + 3465 * math.pi / 64 * y ** 4
        b_medium = impact_parameter_medium('full (clock and ruler)', x0)
        row = {
            'closest_approach_over_m': r0,
            'impact_parameter_over_m': b,
            'bending_medium_rad': medium,
            'bending_geodesic_rad': geodesic,
            'same_impact_parameter_to_1e-12': abs(b - b_medium) < 1e-12 * b,
            'same_bending_to_1e-12': abs(medium - geodesic) < 1e-12 * geodesic,
            'weak_field_series_fourth_order_rad': series,
        }
        if 30.0 <= r0 <= 100.0:
            # large enough to see the fifth-order term, small enough to stay above rounding
            row['geodesic_minus_series_over_fifth_power'] = (geodesic - series) / y ** 5
        rows.append(row)
    return rows


def numerical_sun():
    m = GM_SUN / (C * C)
    b = R_SUN / m
    out = {'m_sun_metres': m, 'impact_parameter_over_m': b,
           'first_order_full_arcsec': 4 / b * ARCSEC}
    for name in ('full (clock and ruler)', 'clock only', 'ruler only', 'exponential'):
        out[name + ' arcsec'] = deflection_medium(name, x0_for_impact(name, b)) * ARCSEC
    out['second_order_full_arcsec'] = (4 / b + 15 * math.pi / 4 / (b * b)) * ARCSEC
    out['clock_only_over_full'] = out['clock only arcsec'] / out['full (clock and ruler) arcsec']
    out['ruler_only_over_full'] = out['ruler only arcsec'] / out['full (clock and ruler) arcsec']
    return out


def numerical_critical_impact():
    full_x, full_b = golden_min(lambda x: impact_parameter_medium('full (clock and ruler)', x), 0.01, 0.9)
    exp_x, exp_b = golden_min(lambda x: impact_parameter_medium('exponential', x), 0.01, 2.0)
    return {
        'full_index_critical_b_over_m': full_b,
        'full_index_closed_form_3_sqrt_3': 3 * math.sqrt(3.0),
        'full_index_photon_sphere_rho_over_m_closed_form': (2 + math.sqrt(3.0)) / 2,
        'full_index_photon_sphere_found_within_1e-6': abs(1 / (2 * full_x) - (2 + math.sqrt(3.0)) / 2) < 1e-6,
        'exponential_index_critical_b_over_m': exp_b,
        'exponential_index_closed_form_2e': 2 * math.e,
        'exponential_index_photon_sphere_rho_over_m_closed_form': 2.0,
        'exponential_index_photon_sphere_found_within_1e-6': abs(1 / (2 * exp_x) - 2.0) < 1e-6,
        'exponential_over_full': exp_b / full_b,
    }


def numerical_radius_excess():
    out = {}
    for label, gm, radius in (('earth', GM_EARTH, R_EARTH), ('sun', GM_SUN, R_SUN)):
        m = gm / (C * C)
        kappa = 2 * m / radius
        # proper radius of a uniform-density ball minus its areal radius:
        # R (asin(sqrt(kappa))/sqrt(kappa) - 1), expanded to avoid cancellation
        out[label] = {
            'leading_GM_over_3c2_metres': m / 3,
            'uniform_ball_excess_metres': radius * (kappa / 6 + 3 * kappa ** 2 / 40),
            'compactness_2m_over_R': kappa,
        }
    return out


def numerical_shapiro():
    b = R_SUN
    r1, r2 = AU, MARS_ORBIT_AU * AU
    z1, z2 = math.sqrt(r1 * r1 - b * b), math.sqrt(r2 * r2 - b * b)
    per_unit_coupling = GM_SUN / C ** 3 * math.log((r1 + z1) * (r2 + z2) / (b * b))
    return {
        'geometry': 'Earth to Mars at superior conjunction, ray grazing the solar limb',
        'clock_half_one_way_microseconds': per_unit_coupling * 1e6,
        'ruler_half_one_way_microseconds': per_unit_coupling * 1e6,
        'total_one_way_microseconds': 2 * per_unit_coupling * 1e6,
        'total_round_trip_microseconds': 4 * per_unit_coupling * 1e6,
    }


def numerical_galaxy():
    gm = G_WAVE10 * GALAXY_MB_MSUN * M_SUN_WAVE10
    v_flat = (gm * A0_WAVE10) ** 0.25
    alpha = 2 * math.pi * (v_flat / C) ** 2
    h0 = H0_KMS_MPC * 1000.0 / MPC
    a_ds = C * h0 / (2 * math.pi)
    alpha_ds = 2 * math.pi * math.sqrt(gm * a_ds) / (C * C)
    geometric_mean = math.sqrt(math.pi * (2 * gm / (C * C)) * (h0 / C))
    return {
        'baryonic_mass_msun': GALAXY_MB_MSUN,
        'flat_speed_kms': v_flat / 1000.0,
        'flat_speed_wave10_anchor_kms': WAVE10_VFLAT_ANCHOR_KMS,
        'bending_full_arcsec': alpha * ARCSEC,
        'bending_half_medium_arcsec': 0.5 * alpha * ARCSEC,
        'lensing_mass_offset_if_half_dex': math.log10(4.0),
        'bending_with_a0_equal_cH0_over_2pi_arcsec': alpha_ds * ARCSEC,
        'sqrt_pi_rs_over_RH_arcsec': geometric_mean * ARCSEC,
    }


def numerical_reciprocity(include_pressure=True):
    """Uniform-density star (interior Schwarzschild), units G = c = 1, R = 1."""
    kappa = STAR_KAPPA
    b_surf = math.sqrt(1 - kappa)

    def log_product(r):
        a = math.sqrt(1 - kappa * r * r)
        lapse = (3 * b_surf - a) / 2
        return math.log(lapse / a)                                # ln(sqrt(-g_tt g_rr))

    rows = []
    h = 1e-5
    for r in (0.1, 0.3, 0.5, 0.7, 0.9):
        a = math.sqrt(1 - kappa * r * r)
        rho = 3 * kappa / (8 * math.pi)
        pressure = rho * (a - b_surf) / (3 * b_surf - a)
        lhs = (log_product(r + h) - log_product(r - h)) / (2 * h)
        rhs = 4 * math.pi * r * (rho + (pressure if include_pressure else 0.0)) / (a * a)
        rows.append({'r_over_R': r, 'matter_term': rhs,
                     'finite_difference_agrees_to_1e-7': abs(lhs - rhs) < 1e-7 * rhs})
    return {
        'compactness_2m_over_R': kappa,
        'clock_times_radial_ruler_at_centre': (3 * b_surf - 1) / 2,
        'clock_times_radial_ruler_at_surface_and_outside': 1.0,
        'rows': rows,
    }


def star(r, inside):
    """Clock rate N, radial ruler factor S and their r-derivatives. Units G = c = R = 1."""
    b_surf = math.sqrt(1 - STAR_KAPPA)
    if inside:
        a = math.sqrt(1 - STAR_KAPPA * r * r)
        return (3 * b_surf - a) / 2, 1 / a, STAR_KAPPA * r / (2 * a), STAR_KAPPA * r / a ** 3
    n = math.sqrt(1 - STAR_KAPPA / r)
    dn = STAR_KAPPA / (2 * r * r * n)
    return n, 1 / n, dn, -dn / (n * n)


def numerical_time_gravity_circle(include_ruler_term=True):
    """A body dropped from rest falls through the star; static observers time its passage.

    The geodesic equation is integrated for w = (dr/dtau)^2 as a function of r. The speed
    a static observer measures, beta, is compared with the clock rate N at the same place:
    (N/E)^2 + beta^2 = 1, where E is the clock rate where the fall began.
    """
    def slope(r, w, inside):
        n, s, dn, ds = star(r, inside)
        ruler = 2 * ds / s * w if include_ruler_term else 0.0
        return -2 * dn / (n * s * s) * (1 + s * s * w) - ruler

    stops = [(50.0, False), (10.0, False), (3.0, False), (1.5, False), (1.0, False),
             (0.7, True), (0.4, True), (0.1, True)]
    r, w = stops[0][0], 0.0
    energy = star(r, False)[0]
    rows = []
    for target, inside in stops[1:]:
        steps = 4000
        h = (target - r) / steps
        for _ in range(steps):
            k1 = slope(r, w, inside)
            k2 = slope(r + h / 2, w + h * k1 / 2, inside)
            k3 = slope(r + h / 2, w + h * k2 / 2, inside)
            k4 = slope(r + h, w + h * k3, inside)
            w += h * (k1 + 2 * k2 + 2 * k3 + k4) / 6
            r += h
        r = target
        n, s, _, _ = star(r, inside)
        beta_fall = math.sqrt(s * s * w / (1 + s * s * w))
        beta_clock = math.sqrt(1 - (n / energy) ** 2)
        rows.append({
            'r_over_R': r, 'inside_matter': inside, 'clock_rate': n,
            'clock_rate_times_radial_ruler': n * s,
            'fall_speed_over_c_from_clock_rate': beta_clock,
            'integrated_fall_speed_agrees_to_1e-9': abs(beta_fall - beta_clock) < 1e-9 * beta_clock,
        })
    return {'compactness_2m_over_R': STAR_KAPPA, 'clock_rate_where_fall_began': energy, 'rows': rows}


def numerical_clock_rate_field_equation(pressure_weight=3.0):
    """Static field equation for the clock rate: Laplacian(N) = 4 pi (rho + 3 p) N, G = c = 1."""
    b_surf = math.sqrt(1 - STAR_KAPPA)
    rho = 3 * STAR_KAPPA / (8 * math.pi)
    h = 1e-3

    def flux(r, inside):
        dn = (star(r + h, inside)[0] - star(r - h, inside)[0]) / (2 * h)
        return r * r * dn / star(r, inside)[1]

    rows = []
    for r, inside in ((0.2, True), (0.5, True), (0.8, True), (1.5, False), (3.0, False)):
        n, s, _, _ = star(r, inside)
        laplacian = (flux(r + h, inside) - flux(r - h, inside)) / (2 * h) / (r * r * s)
        if inside:
            a = math.sqrt(1 - STAR_KAPPA * r * r)
            pressure = rho * (a - b_surf) / (3 * b_surf - a)
            source = 4 * math.pi * (rho + pressure_weight * pressure) * n
        else:
            source = 0.0
        rows.append({'r_over_R': r, 'inside_matter': inside, 'matter_source_term': source,
                     'finite_difference_laplacian_agrees_to_1e-5': abs(laplacian - source) < 1e-5})
    return {'compactness_2m_over_R': STAR_KAPPA, 'rows': rows}


def integrate_polytrope(pressure_weight=3.0, k_eos=1.0, rho_centre=0.1, step=2.0e-4, max_steps=1000000):
    """Static star with p = k rho^2, units G = c = 1. Returns the surface state and the track.

    y = (space mass m, density rho, log of unnormalised clock rate nu, time-mass integral I,
    proper mass-energy J), where dI/dr = 4 pi r^2 (rho + w p) exp(nu) S, w = 3 is what the
    clock-rate field equation requires, and dJ/dr = 4 pi r^2 rho S counts the matter put in.
    """
    def rhs(r, y):
        m, rho, nu = y[0], y[1], y[2]
        pressure = k_eos * rho * rho
        grav = (m + 4 * math.pi * r ** 3 * pressure) / (r * (r - 2 * m))
        ruler = math.sqrt(r / (r - 2 * m))
        return (4 * math.pi * r * r * rho, -(1 + k_eos * rho) * grav / (2 * k_eos), grav,
                4 * math.pi * r * r * (rho + pressure_weight * pressure) * math.exp(nu) * ruler,
                4 * math.pi * r * r * rho * ruler)

    def advance(r, y, h):
        k1 = rhs(r, y)
        k2 = rhs(r + h / 2, tuple(a + h / 2 * b for a, b in zip(y, k1)))
        k3 = rhs(r + h / 2, tuple(a + h / 2 * b for a, b in zip(y, k2)))
        k4 = rhs(r + h, tuple(a + h * b for a, b in zip(y, k3)))
        return tuple(a + h / 6 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(y, k1, k2, k3, k4))

    r = step * 1e-3
    p_centre = k_eos * rho_centre ** 2
    y = (4 * math.pi / 3 * rho_centre * r ** 3, rho_centre, 0.0,
         4 * math.pi / 3 * (rho_centre + pressure_weight * p_centre) * r ** 3,
         4 * math.pi / 3 * rho_centre * r ** 3)
    track = [(r,) + y]
    for _ in range(max_steps):
        trial = advance(r, y, step)
        if trial[1] <= 0:                                        # the surface lies inside this step
            lo, hi = 0.0, step
            for _ in range(80):
                mid = 0.5 * (lo + hi)
                if advance(r, y, mid)[1] > 0:
                    lo = mid
                else:
                    hi = mid
            return r + lo, advance(r, y, lo), track
        r, y = r + step, trial
        track.append((r,) + y)
    raise ProbeError('integrate_polytrope: no surface found')


def numerical_two_masses(pressure_weight=3.0):
    """Mass read from space (ruler excess) against mass read from time (flux of clock-rate slope)."""
    radius, (mass, _, nu_surface, integral, _), track = integrate_polytrope(pressure_weight)
    norm = math.sqrt(1 - 2 * mass / radius) / math.exp(nu_surface)     # clock rate matches the exterior
    time_mass = norm * integral
    rows = []
    for fraction in (0.25, 0.5, 0.75):
        r, m, rho, nu, running, _ = track[int(fraction * len(track))]
        pressure = rho * rho
        clock, ruler = norm * math.exp(nu), math.sqrt(r / (r - 2 * m))
        flux_form = clock * ruler * (m + 4 * math.pi * r ** 3 * pressure)
        rows.append({
            'r_over_R': r / radius,
            'clock_rate_times_radial_ruler': clock * ruler,
            'time_mass_over_space_mass': norm * running / m,
            'integral_and_flux_forms_agree_to_1e-9': abs(norm * running - flux_form) < 1e-9 * m,
        })
    b_surf = math.sqrt(1 - STAR_KAPPA)
    uniform = []
    for r in (0.25, 0.5, 0.75):                                  # uniform star: m_S = kappa r^3 / 2, R = 1
        a = math.sqrt(1 - STAR_KAPPA * r * r)
        m_s = STAR_KAPPA * r ** 3 / 2
        pressure = 3 * STAR_KAPPA / (8 * math.pi) * (a - b_surf) / (3 * b_surf - a)
        uniform.append((3 * b_surf - a) / (2 * a) * (m_s + 4 * math.pi * r ** 3 * pressure) / m_s)
    return {
        'star': 'p = rho^2, central density 0.1, units G = c = 1',
        'compactness_2M_over_R': 2 * mass / radius,
        'space_mass_at_surface': mass,
        'time_mass_at_surface': time_mass,
        'masses_agree_at_surface_to_1e-10': abs(time_mass / mass - 1) < 1e-10,
        'inside': rows,
        'uniform_star_time_mass_equals_space_mass_everywhere': all(abs(v - 1) < 1e-12 for v in uniform),
    }


def numerical_cosmic_time_imprint(pressure_weight=3.0):
    """Expansion speeds up or slows down with the sign of the sum of (rho + 3 p) over all components."""
    raw = WAVE11_CERT.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == WAVE11_CERT_SHA256,
            'wave11 certificate differs from the pinned file')
    stored = json.loads(raw)['claim_c29_zero_energy_and_desi_turnaround']
    omega_m, omega_de = WAVE11_OMEGA_M, 1.0 - WAVE11_OMEGA_M

    def cpl_imprint(a):
        w = WAVE11_W0 + WAVE11_WA * (1.0 - a)
        density = a ** (-3.0 * (1.0 + WAVE11_W0 + WAVE11_WA)) * math.exp(3.0 * WAVE11_WA * (a - 1.0))
        return omega_m / a ** 3 + omega_de * density * (1.0 + pressure_weight * w)

    def root(lo, hi):
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if (cpl_imprint(mid) > 0) == (cpl_imprint(lo) > 0):
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    signs = [int(math.copysign(1, cpl_imprint(a))) for a in (0.2, 1.0, 2.5)]
    require(signs == [1, -1, 1], 'numerical_cosmic_time_imprint: expected slowing, speeding, slowing')
    a_onset_lcdm = (omega_m / ((pressure_weight - 1.0) * omega_de)) ** (1.0 / 3.0)
    return {
        'time_imprint_per_unit_space_imprint': {'cold matter': 1.0, 'radiation': 1.0 + pressure_weight / 3.0,
                                                'vacuum energy': 1.0 - pressure_weight},
        'omega_matter': omega_m,
        'constant_vacuum': {
            'net_imprint_today': omega_m + (1.0 - pressure_weight) * omega_de,
            'deceleration_parameter_today': 0.5 * (omega_m + (1.0 - pressure_weight) * omega_de),
            'speed_up_began_at_scale_factor': a_onset_lcdm,
            'speed_up_began_at_redshift': 1.0 / a_onset_lcdm - 1.0,
        },
        'c29_inputs_w0_wa': [WAVE11_W0, WAVE11_WA],
        'c29_inputs': {
            'net_imprint_today': cpl_imprint(1.0),
            'deceleration_parameter_today': 0.5 * cpl_imprint(1.0),
            'speed_up_began_at_scale_factor': root(0.2, 1.0),
            'slow_down_resumes_at_scale_factor': root(1.0, 2.5),
            'wave11_certificate_slow_down_scale_factor': stored['future_deceleration_onset_scale_factor_a_slow'],
            'dark_component_alone_changes_sign_at_scale_factor': 1.0 + (WAVE11_W0 + 1.0 / pressure_weight) / WAVE11_WA,
        },
        'published_dark_sector_time_imprint_today': {
            label: {'w0': w0, 'w0_error': err, 'one_plus_3_w0': 1.0 + pressure_weight * w0,
                    'error': pressure_weight * err}
            for label, w0, err in DESI_DR2_W0},
    }


def numerical_matter_time_numbers():
    """Illustrative magnitudes. The last block is an identity in which hbar cancels (compare C-18)."""
    g = GM_EARTH / R_EARTH ** 2
    mass_earth = GM_EARTH / G_WAVE10
    planck_time_sq = G_WAVE10 * HBAR / C ** 5
    compton_rate = mass_earth * C * C / HBAR
    light_time = R_EARTH / C
    return {
        'thrown_clock_gain_seconds_for_one_second_flight': g * g / (24 * C * C),
        'planck_time_seconds': math.sqrt(planck_time_sq),
        'earth_compton_angular_rate_per_second': compton_rate,
        'earth_radius_light_time_seconds': light_time,
        'clock_slowing_from_time_units_alone': planck_time_sq * compton_rate / light_time,
        'clock_slowing_GM_over_R_c2': GM_EARTH / (R_EARTH * C * C),
        # a clock carried on two paths at different heights records the path (illustrative optical rate)
        'clock_as_observer_frequency_hz': 5.0e14,
        'clock_as_observer_phase_per_metre_second': 2 * math.pi * 5.0e14 * g / (C * C),
        'clock_as_observer_metre_seconds_until_fringes_vanish': C * C / (2 * 5.0e14 * g),
    }


def numerical_gravitational_energy(newtonian_coefficient=0.6):
    """The mass seen from outside is less than the matter put in; the difference is gravity's.

    For a uniform ball the Newtonian value of the deficit is (3/5) G M^2 / R.
    """
    def uniform_deficit(kappa):                                 # (matter put in - mass outside) / mass outside
        put_in = integrate(lambda r: 1.5 * kappa * r * r / math.sqrt(1 - kappa * r * r), 0.0, 1.0)
        return put_in / (kappa / 2) - 1

    weak = 1.0e-4
    radius, state, _ = integrate_polytrope()
    return {
        'uniform_star_compactness': STAR_KAPPA,
        'uniform_star_deficit_fraction': uniform_deficit(STAR_KAPPA),
        'weak_field_compactness': weak,
        'weak_field_deficit_over_newtonian': uniform_deficit(weak) / (newtonian_coefficient * weak / 2),
        'polytrope_compactness': 2 * state[0] / radius,
        'polytrope_deficit_fraction': state[4] / state[0] - 1,
    }


def empirical_gravitational_susceptibility():
    """The galaxy bins read as a dielectric: g_bar = (1 + chi) g_obs, so chi = g_bar / g_obs - 1."""
    (bins,) = wave3_tables('SPARC_RAR_BINS')
    fitted = 1.179e-10
    rows = []
    for log_gbar, log_gobs, _, points in bins:
        rows.append({
            'log10_g_bar': log_gbar, 'points': points,
            'susceptibility_measured': 10.0 ** (log_gbar - log_gobs) - 1.0,
            'susceptibility_of_fitted_relation': -math.exp(-math.sqrt(10.0 ** log_gbar / fitted)),
        })
    measured = [row['susceptibility_measured'] for row in rows]
    return {
        'rows': rows,
        'all_between_minus_one_and_zero': all(-1.0 < v < 0.0 for v in measured),
        'never_falls_as_g_bar_rises': all(a <= b for a, b in zip(measured, measured[1:])),
        'largest_gap_to_fitted_relation': max(abs(row['susceptibility_measured']
                                                  - row['susceptibility_of_fitted_relation']) for row in rows),
        'earth_surface_exponent_sqrt_g_over_a0': math.sqrt(GM_EARTH / R_EARTH ** 2 / fitted),
    }


def require_radii_agree(ratio):
    """Refuse a neutral radius that is an eighth or more away from the published zero-gravity radius."""
    require(abs(ratio - 1.0) < 0.125, 'neutral radius is not within an eighth of the published zero-gravity radius')


def numerical_vacuum_atom_numbers():
    """Neutral radius of the Wave 10 galaxy's baryons in the Wave 11 cosmology with constant vacuum energy.

    Cross-check against the published zero-gravity radius, M = coefficient * R^3. The two radii differ by the cube
    root of the ratio of the vacuum densities assumed, so they must agree to within an eighth.
    """
    gm = G_WAVE10 * GALAXY_MB_MSUN * M_SUN_WAVE10
    h0 = 67.36 * 1000.0 / MPC
    vacuum_rate_sq = (1.0 - WAVE11_OMEGA_M) * h0 * h0
    neutral = (gm / vacuum_rate_sq) ** (1.0 / 3.0)
    published = (GALAXY_MB_MSUN / ZERO_GRAVITY_MSUN_PER_MPC3) ** (1.0 / 3.0)
    ratio = neutral / MPC / published
    require_radii_agree(ratio)
    density = 3.0 / (8.0 * math.pi)
    return {
        'neutral_radius_Mpc': neutral / MPC,
        'newtonian_pull_there_m_s2': gm / neutral ** 2,
        'vacuum_push_there_m_s2': vacuum_rate_sq * neutral,
        'mass_per_cubic_Mpc_msun': GALAXY_MB_MSUN / (neutral / MPC) ** 3,
        'published_mass_per_cubic_Mpc_msun': ZERO_GRAVITY_MSUN_PER_MPC3,
        'radius_from_published_coefficient_Mpc': published,
        'ratio_to_radius_from_published_coefficient': ratio,
        'vacuum_density_here_kg_m3': density * vacuum_rate_sq / G_WAVE10,
        'vacuum_density_of_published_coefficient_kg_m3': density * ZERO_GRAVITY_MSUN_PER_MPC3 * M_SUN_WAVE10 / MPC ** 3,
    }


def numerical_entanglement_first_law(temperature_factor=1.0):
    """First law of entanglement on a ladder of four levels: delta S = delta<E> / T to first order.

    The one-sided state has weights proportional to q^n with q = 1/4, so 1/T = ln 4 in units of the level
    spacing. The shortfall delta<E>/T - delta S is the relative entropy of the changed state to the old one:
    never negative, and second order in the change. The shortfall is a small difference of logarithms, so
    its ratio is stored to six places only.
    """
    q = 0.25
    weights = [q ** n for n in range(4)]
    total = sum(weights)
    p = [w / total for w in weights]
    inverse_t = math.log(1.0 / q) / temperature_factor
    direction = [1.0, -2.0, 1.5, -0.5]                       # sums to zero: the state stays normalised

    def entropy(dist):
        return -sum(v * math.log(v) for v in dist)

    second_order = 0.5 * sum(b * b / a for a, b in zip(p, direction))
    rows = []
    for step in (1.0e-3, 1.0e-4):
        moved = [a + step * b for a, b in zip(p, direction)]
        d_entropy = entropy(moved) - entropy(p)
        d_energy_over_t = step * inverse_t * sum(n * b for n, b in enumerate(direction))
        shortfall = d_energy_over_t - d_entropy
        rows.append({
            'step': step,
            'entropy_change_over_energy_change_over_T': d_entropy / d_energy_over_t,
            'shortfall_is_positive': shortfall > 0.0,
            'shortfall_over_second_order_term': round(shortfall / (step * step * second_order), 6),
        })
    return {'boltzmann_factor': q, 'levels': 4, 'inverse_temperature_in_level_spacings': inverse_t, 'rows': rows}


def numerical_mirror_numbers():
    """Sizes: the mirror of one solar mass, and an observer held at the Earth's surface acceleration."""
    temperature = HBAR * C ** 3 / (8.0 * math.pi * GM_SUN * K_B)
    entropy = 4.0 * math.pi * GM_SUN ** 2 / (G_WAVE10 * HBAR * C)
    mass_energy = GM_SUN / G_WAVE10 * C ** 2
    g_earth = GM_EARTH / R_EARTH ** 2
    return {
        'solar_mass_temperature_K': temperature,
        'solar_mass_entropy_over_k': entropy,
        'solar_mass_thermal_period_s': 8.0 * math.pi * GM_SUN / C ** 3,
        'solar_mass_energy_equals_two_T_S_to_1e-12': abs(
            mass_energy / (2.0 * temperature * K_B * entropy) - 1.0) < 1e-12,
        'earth_surface_acceleration_temperature_K': HBAR * g_earth / (2.0 * math.pi * C * K_B),
        'energy_over_kT_where_the_record_share_is_one_half': 2.0 * math.acosh(math.sqrt(2.0)),
        'record_share_at_energy_kT': 1.0 / math.cosh(0.5) ** 2,
    }


def numerical_equilibrium_in_a_body(enthalpy_power=2.0):
    """Inside a star at rest, chemical potential times clock rate is the same everywhere.

    For p = k rho^2 the chemical potential is proportional to (1 + k rho)^2. The product with the clock rate
    should equal its value at the surface, where the density is zero and the clock rate matches the exterior.
    """
    radius, (mass, _, nu_surface, _, _), track = integrate_polytrope()
    surface_clock = math.sqrt(1 - 2 * mass / radius)
    norm = surface_clock / math.exp(nu_surface)
    products = [(1.0 + row[2]) ** enthalpy_power * norm * math.exp(row[3]) / surface_clock for row in track]
    centre = track[0]
    g_earth = GM_EARTH / R_EARTH ** 2
    return {
        'uniform_to_1e-9': all(abs(v - 1.0) < 1e-9 for v in products),
        'samples': len(products),
        'centre_clock_rate': norm * math.exp(centre[3]),
        'centre_chemical_potential_over_surface_value': (1.0 + centre[2]) ** enthalpy_power,
        'earth_surface_temperature_gradient_per_metre': g_earth / C ** 2,
    }


def numerical_equilibrium_numbers():
    """Sizes: the pace at which balance points fall away, the Earth's lost surface, and the particle scale."""
    h0 = 67.36 * 1000.0 / MPC
    omega_v = 1.0 - WAVE11_OMEGA_M
    year = 365.25 * 86400.0
    planck_mass = math.sqrt(HBAR * C / G_WAVE10)
    planck_time = math.sqrt(HBAR * G_WAVE10 / C ** 5)
    compton_time = HBAR / (M_ELECTRON * C ** 2)
    gravitational_time = G_WAVE10 * M_ELECTRON / C ** 3
    return {
        'balance_point_e_folding_time_Gyr': 1.0 / (h0 * math.sqrt(3.0 * omega_v)) / year / 1e9,
        'vacuum_horizon_temperature_K': HBAR * h0 * math.sqrt(omega_v) / (2.0 * math.pi * K_B),
        'earth_uniform_ball_area_lost_m2': 8.0 * math.pi / 5.0 * GM_EARTH / C ** 2 * R_EARTH,
        'planck_mass_kg': planck_mass,
        'planck_time_s': planck_time,
        'electron_clock_period_over_2_pi_s': compton_time,
        'electron_gravitational_time_s': gravitational_time,
        'electron_gravitational_time_over_clock_period': gravitational_time / compton_time,
        'product_of_the_two_times_is_planck_time_squared_to_1e-12': abs(
            compton_time * gravitational_time / planck_time ** 2 - 1.0) < 1e-12,
        'mass_whose_thermal_quantum_is_its_whole_energy_kg': planck_mass / math.sqrt(8.0 * math.pi),
        'thermal_quanta_in_a_solar_mass_hole': 8.0 * math.pi * (GM_SUN / G_WAVE10 / planck_mass) ** 2,
    }


def speed_addition_trial(gm, h0, radius_kpc=10.0):
    """A trial that fails: add the fall speed toward a mass and the Hubble flow as speeds.

    beta = sqrt(r_s/r) - H r / c gives a cross term in beta^2 whose pull is (c H / 2) sqrt(r_s/r).
    Compared here with the pull beyond Newton that the galaxy relation asks for at the same radius.
    """
    r = radius_kpc * MPC / 1000.0
    r_s = 2 * gm / (C * C)
    newton = gm / (r * r)
    needed = newton / -math.expm1(-math.sqrt(newton / A0_WAVE10)) - newton
    cross = 0.5 * C * h0 * math.sqrt(r_s / r)
    return {
        'trial_radius_kpc': radius_kpc,
        'trial_cross_term_pull_m_s2': cross,
        'trial_pull_beyond_newton_needed_m_s2': needed,
        'trial_needed_over_cross_term': needed / cross,
        'trial_cross_term_log_slope': -0.5,
        'trial_needed_log_slope_at_large_radius': -1.0,
    }


def numerical_force_free_numbers():
    """The force-language quantities of this repository restated with clock rate alone."""
    share = 2 * GM_EARTH / (R_EARTH * C * C)
    gm = G_WAVE10 * GALAXY_MB_MSUN * M_SUN_WAVE10
    h0 = H0_KMS_MPC * 1000.0 / MPC
    return {
        'earth_surface_gravity_share_1_minus_N2': share,
        'earth_surface_pull_from_gradient_of_share_m_s2': 0.5 * C * C * share / R_EARTH,
        'earth_surface_newton_GM_over_R2_m_s2': GM_EARTH / R_EARTH ** 2,
        'earth_surface_clock_rate_slope_per_metre': GM_EARTH / (R_EARTH * C) ** 2,
        'galaxy_share_gained_per_e_fold_of_radius': 2 * math.sqrt(gm * A0_WAVE10) / (C * C),
        'a0_as_clock_rate_slope_per_metre': A0_WAVE10 / (C * C),
        'one_over_2pi_hubble_radius_per_metre': h0 / (2 * math.pi * C),
        **speed_addition_trial(gm, h0),
    }


def wave3_tables(*names):
    """Read literal tables from the pinned Wave 3 script without running it."""
    raw = WAVE3.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == WAVE3_SHA256,
            'wave3_empirical_audit.py differs from the pinned source')
    wanted = dict.fromkeys(names)
    for node in ast.parse(raw).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            if node.targets[0].id in wanted:
                wanted[node.targets[0].id] = ast.literal_eval(node.value)
    require(all(v is not None for v in wanted.values()), 'wave3 bin tables not found')
    return [wanted[name] for name in names]


def wave3_bins():
    return tuple(wave3_tables('KIDS_WL_ALL_1000KPC', 'SPARC_KINEMATIC_BTFR'))


def rar_chi2(bins, a0, newtonian=False):
    """Chi-squared of the 14 bin means against g_obs = g_bar / (1 - exp(-sqrt(g_bar/a0))).

    Errors are wave3's: standard deviation over sqrt(points), which treats radii within one
    galaxy as independent and carries no systematic on the scale.
    """
    total = 0.0
    for log_gbar, log_gobs, sd, points in bins:
        gbar = 10.0 ** log_gbar
        model = log_gbar if newtonian else math.log10(gbar / -math.expm1(-math.sqrt(gbar / a0)))
        total += ((log_gobs - model) / (sd / math.sqrt(points))) ** 2
    return total


def empirical_scale_from_hubble_rate(hubble_rates=HUBBLE_RATES_KMS_MPC):
    """Fix the acceleration scale to c H0 over a published constant, fit nothing, score the bins."""
    (bins,) = wave3_tables('SPARC_RAR_BINS')
    raw = WAVE3_CERT.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == WAVE3_CERT_SHA256,
            'wave3 certificate differs from the pinned file')
    stored = json.loads(raw)['fit_1_sparc_rar_14_bins']
    grid = [(0.900 + 0.001 * k) * 1e-10 for k in range(601)]
    best_a0 = min(grid, key=lambda a0: rar_chi2(bins, a0))
    out = {
        'bins': len(bins),
        'rotation_points_summarised': sum(row[3] for row in bins),
        'baryons_only_newtonian_chi2': rar_chi2(bins, 1.0, newtonian=True),
        'fitted_scale_m_s2': best_a0,
        'fitted_scale_chi2': rar_chi2(bins, best_a0),
        'wave3_certificate_fitted_scale_1e10': stored['fixed_ds1_best_a0_1e10_m_s2'],
        'wave3_certificate_fitted_chi2': stored['fixed_ds1_chi2'],
        'wave3_certificate_newtonian_chi2': stored['newtonian_no_dm_chi2'],
        'published_systematic_on_scale_fraction': 0.20,
        'hubble_rate_implied_by_fitted_scale_km_s_Mpc': 2 * math.pi * best_a0 / C * MPC / 1000.0,
        'hubble_tied': {},
    }
    for label, divisor in SCALE_DIVISORS:
        for h0 in hubble_rates:
            a0 = C * h0 * 1000.0 / MPC / divisor
            residuals = [lo - math.log10(10.0 ** lb / -math.expm1(-math.sqrt(10.0 ** lb / a0)))
                         for lb, lo, _, _ in bins]
            out['hubble_tied'][f'{label}, H0 = {h0}'] = {
                'scale_m_s2': a0,
                'ratio_to_fitted_scale': a0 / best_a0,
                'chi2_nothing_fitted': rar_chi2(bins, a0),
                'rms_residual_dex': math.sqrt(sum(r * r for r in residuals) / len(residuals)),
                'mean_residual_dex': sum(residuals) / len(residuals),
            }
    return out


def intercept(rows, beta):
    """Weighted mean of log10(M_b) - beta log10(v), with wave3's weights. rows: (logM, s_logM, v, s_v)."""
    w_sum = wy_sum = 0.0
    for lmb, slmb, v, sv in rows:
        w = 1.0 / (slmb ** 2 + (beta * sv / (v * math.log(10.0))) ** 2)
        w_sum += w
        wy_sum += w * (lmb - beta * math.log10(v))
    return wy_sum / w_sum, math.sqrt(1.0 / w_sum)


def empirical_galactic_half_test():
    """Do the repository's lensing bins sit on its kinematic BTFR, or 0.60 dex off it?

    If the non-Newtonian response reached light through only one half (clock or ruler),
    lensing would return half the bending, the inferred v^2 would halve, and at fixed
    v the lensing BTFR would need four times the baryonic mass: +log10(4) dex.
    """
    kids, sparc = wave3_bins()
    beta = 4.0
    wl_rows = [(lmb, WL_SYSTEMATIC_DEX, v, sv) for lmb, v, sv in kids]
    wl_stat_rows = [(lmb, 0.0, v, sv) for lmb, v, sv in kids]
    a_wl, s_wl_indep = intercept(wl_rows, beta)
    _, s_wl_stat = intercept(wl_stat_rows, beta)
    out = {'beta_fixed': beta, 'lensing_bins': len(kids), 'lensing_intercept': a_wl,
           'half_response_prediction_dex': math.log10(4.0), 'cases': {}}
    lowest_lensing_mass = min(row[0] for row in kids)
    for label, rows in (('all 8 kinematic bins', sparc),
                        ('kinematic bins in the lensing mass range',
                         [r for r in sparc if r[0] >= lowest_lensing_mass - 0.15])):
        a_kin, s_kin = intercept(rows, beta)
        delta = a_wl - a_kin
        s_indep = math.hypot(s_wl_indep, s_kin)
        s_common = math.sqrt(s_wl_stat ** 2 + WL_SYSTEMATIC_DEX ** 2 + s_kin ** 2)
        out['cases'][label] = {
            'kinematic_bins': len(rows),
            'kinematic_intercept': a_kin,
            'offset_dex': delta,
            'sigma_dex_independent_bins': s_indep,
            'sigma_dex_common_mode_systematic': s_common,
            'bending_fraction_(1+gamma)/2': 10.0 ** (-delta / 2),
            'bending_fraction_low': 10.0 ** (-(delta + s_common) / 2),
            'bending_fraction_high': 10.0 ** (-(delta - s_common) / 2),
            'half_response_distance_in_sigma_common': (math.log10(4.0) - delta) / s_common,
        }
    return out


# --------------------------------------------------------------------- assembly

def build():
    exact = {'index_algebra': exact_index_algebra(), 'schur_elimination': exact_schur_elimination(),
             'proper_time_principle': exact_proper_time_principle(),
             'horizon_mirror': exact_horizon_mirror(), 'vacuum_atom': exact_vacuum_atom(),
             'mirror_pair': exact_mirror_pair(), 'mirror_ledger': exact_mirror_ledger(),
             'mirror_first_law': exact_mirror_first_law(), 'balance_points': exact_balance_points(),
             'mirror_balance': exact_mirror_balance(), 'ball_balance': exact_ball_balance()}
    numerical = {
        'two_charts_one_bending_angle': numerical_two_charts(),
        'sun_limb': numerical_sun(),
        'critical_impact_parameter': numerical_critical_impact(),
        'radius_excess': numerical_radius_excess(),
        'shapiro_delay': numerical_shapiro(),
        'galaxy_flat_curve': numerical_galaxy(),
        'reciprocity_inside_matter': numerical_reciprocity(),
        'galactic_half_test_wave3_bins': empirical_galactic_half_test(),
        'scale_from_hubble_rate_wave3_bins': empirical_scale_from_hubble_rate(),
        'time_gravity_circle': numerical_time_gravity_circle(),
        'clock_rate_field_equation': numerical_clock_rate_field_equation(),
        'force_free_numbers': numerical_force_free_numbers(),
        'two_masses': numerical_two_masses(),
        'cosmic_time_imprint': numerical_cosmic_time_imprint(),
        'matter_time_numbers': numerical_matter_time_numbers(),
        'gravitational_energy': numerical_gravitational_energy(),
        'gravitational_susceptibility_wave3_bins': empirical_gravitational_susceptibility(),
        'vacuum_atom_numbers': numerical_vacuum_atom_numbers(),
        'entanglement_first_law': numerical_entanglement_first_law(),
        'mirror_numbers': numerical_mirror_numbers(),
        'equilibrium_in_a_body': numerical_equilibrium_in_a_body(),
        'equilibrium_numbers': numerical_equilibrium_numbers(),
    }
    status = verdicts(exact, numerical)
    return {
        'note': ('Textbook general relativity evaluated two ways, plus one one-parameter offset '
                 'between published bin tables already in this repository. No new physical claim.'),
        'inputs': {
            'c_m_per_s': C, 'GM_sun_m3_s2': GM_SUN, 'R_sun_m': R_SUN, 'GM_earth_m3_s2': GM_EARTH,
            'R_earth_m': R_EARTH, 'au_m': AU, 'mars_orbit_au': MARS_ORBIT_AU,
            'G_wave10': G_WAVE10, 'M_sun_wave10_kg': M_SUN_WAVE10, 'a0_wave10_m_s2': A0_WAVE10,
            'H0_km_s_Mpc': H0_KMS_MPC, 'galaxy_baryonic_mass_msun': GALAXY_MB_MSUN,
            'gauss_legendre_nodes': len(GL_NODES),
            'wave3_source_sha256': WAVE3_SHA256, 'lensing_mass_systematic_dex': WL_SYSTEMATIC_DEX,
            'wave3_certificate_sha256': WAVE3_CERT_SHA256, 'hubble_rates_km_s_Mpc': list(HUBBLE_RATES_KMS_MPC),
            'wave11_certificate_sha256': WAVE11_CERT_SHA256, 'hbar_J_s': HBAR, 'k_B_J_per_K': K_B,
            'electron_mass_kg': M_ELECTRON,
        },
        'exact': exact,
        'numerical': numerical,
        'status': status,
    }


def verdicts(exact, numerical):
    def ok(cond):
        return 'PASS' if cond else 'FAIL'

    alg = exact['index_algebra']['checks']
    sch = exact['schur_elimination']
    nodes = sch['nodes']
    charts = numerical['two_charts_one_bending_angle']
    sun = numerical['sun_limb']
    crit = numerical['critical_impact_parameter']
    gal = numerical['galaxy_flat_curve']
    rec = numerical['reciprocity_inside_matter']
    exc = numerical['radius_excess']
    scale = numerical['scale_from_hubble_rate_wave3_bins']
    proper = exact['proper_time_principle']
    masses = numerical['two_masses']
    cosmic = numerical['cosmic_time_imprint']
    mirror = exact['horizon_mirror']
    atom = exact['vacuum_atom']
    energy = numerical['gravitational_energy']
    suscept = numerical['gravitational_susceptibility_wave3_bins']
    pair = exact['mirror_pair']
    books = exact['mirror_ledger']
    law = exact['mirror_first_law']
    first = numerical['entanglement_first_law']
    points = exact['balance_points']
    thermal = exact['mirror_balance']
    ball = exact['ball_balance']
    body = numerical['equilibrium_in_a_body']
    return {
        'E1_index_factorises_into_equal_first_order_halves': ok(all(alg.values())),
        'E2_eliminating_the_potential_gives_negative_mass_mass_form': ok(
            sch['schur_is_minus_half_inverse_laplacian'] and sch['all_mass_mass_entries_negative']
            and sch['inertia_field_block_plus_minus_zero'] == [nodes, 0, 0]
            and sch['inertia_eliminated_form_plus_minus_zero'] == [0, nodes, 0]
            and sch['inertia_joint_form_plus_minus_zero'] == [nodes, nodes, 0]),
        'E3_free_fall_is_the_path_of_greatest_proper_time': ok(
            proper['gain_on_free_fall_path_in_units_g2_T3_over_c2'] == '1/24'
            and proper['free_fall_beats_every_rescaled_path']
            and proper['first_variation_vanishes_and_second_is_negative']),
        'N10_mass_read_from_time_equals_mass_read_from_space': ok(
            masses['masses_agree_at_surface_to_1e-10']
            and all(r['integral_and_flux_forms_agree_to_1e-9'] for r in masses['inside'])
            and all(r['time_mass_over_space_mass'] < 0.999 for r in masses['inside'])
            and masses['uniform_star_time_mass_equals_space_mass_everywhere']),
        'N11_expansion_changes_pace_where_the_matter_time_imprint_changes_sign': ok(
            abs(cosmic['c29_inputs']['slow_down_resumes_at_scale_factor']
                - cosmic['c29_inputs']['wave11_certificate_slow_down_scale_factor']) < 5e-5
            and cosmic['constant_vacuum']['net_imprint_today'] < cosmic['c29_inputs']['net_imprint_today'] < 0
            and all(-2.0 < v['one_plus_3_w0'] < 0.5 for v in cosmic['published_dark_sector_time_imprint_today'].values())
            and len(cosmic['published_dark_sector_time_imprint_today']) == 4
            and abs(cosmic['time_imprint_per_unit_space_imprint']['radiation'] - 2.0) < 1e-12
            and abs(cosmic['time_imprint_per_unit_space_imprint']['vacuum energy'] + 2.0) < 1e-12),
        'E4_the_horizon_is_a_mirror_with_the_same_space_and_reversed_time': ok(
            mirror['mass_reversal_gives_reciprocal_clock_rate'] and mirror['inversion_reverses_clock_rate']
            and mirror['inversion_preserves_areal_radius'] and mirror['inversion_preserves_radial_length']
            and mirror['fixed_surface_clock_rate'] == '0' and mirror['fixed_surface_areal_radius_over_m'] == '2'),
        'E5_matter_and_vacuum_are_opposite_charges_for_time_and_like_charges_for_space': ok(
            atom['space_mass_is_M_plus_vacuum_energy'] and atom['time_mass_is_M_minus_twice_vacuum_energy']
            and atom['neutral_radius_cubed_equals_M_R_squared'] and atom['time_mass_at_neutral_radius'] == '0'
            and atom['space_mass_at_neutral_radius_over_M'] == '3/2'
            and atom['time_mass_beyond_neutral_radius_is_negative']),
        'E6_the_pair_across_the_mirror_is_stationary_only_with_the_far_clock_reversed': ok(
            pair['far_clock_sign'] == -1 and pair['stationary_with_the_far_clock_as_given']
            and not pair['stationary_with_the_far_clock_flipped']
            and pair['a_while_with_the_far_clock_as_given_changes_nothing']
            and pair['a_while_with_the_far_clock_flipped_changes_the_pair']
            and pair['and_then_changes_neither_side_alone']
            and pair['and_then_the_reflection_no_longer_fixes_the_pair']
            and pair['one_side_is_thermal_on_the_ladder'] and pair['reflection_fixes_the_pair']
            and pair['reflection_twice_is_the_identity'] and pair['reflection_and_modular_root_give_the_adjoint']
            and pair['reflection_moves_near_operators_to_the_far_side']
            and pair['moved_operators_commute_with_near_operators']),
        'E7_a_mode_pair_across_the_mirror_is_a_double_slit_with_a_perfect_record': ok(
            books['cases'] == 5 and books['shares_always_sum_to_one']
            and books['nothing_interferes_on_one_side_alone']
            and books['no_far_side_operation_shows_on_the_near_side']
            and books['sorting_on_the_far_reading_returns_the_record_share']
            and books['sorted_piles_cancel_when_added'] and books['sorting_on_the_levels_returns_nothing']
            and books['rows'][2]['amplitude_share'] == '9/25' and books['rows'][2]['record_share'] == '16/25'),
        'E8_mass_is_the_clock_rate_slope_times_the_area_of_the_mirror': ok(
            law['slope_formula_lies_between_exact_secants'] and law['time_mass_is_m_through_every_sphere']
            and law['time_mass_on_the_far_side_counted_on_this_clock_is_minus_m']
            and law['surface_gravity_times_m'] == '1/4' and law['fixed_surface_area_over_4_pi_m_squared'] == '4'
            and law['mass_is_surface_gravity_times_area_over_4_pi']
            and law['mass_over_two_T_S'] == ['1', '1'] and law['T_dS_over_dM'] == ['1', '1']
            and law['thermal_period_over_pi_m'] == '8'),
        'N13_energy_added_on_one_side_is_entanglement_added_between_the_sides': ok(
            all(abs(r['entropy_change_over_energy_change_over_T'] - 1.0) < 100.0 * r['step']
                and r['shortfall_is_positive'] and abs(r['shortfall_over_second_order_term'] - 1.0) < 100.0 * r['step']
                for r in first['rows'])
            and len(first['rows']) == 2),
        'E9_every_balance_point_of_matter_against_vacuum_is_unstable_at_one_rate': ok(
            points['push_at_the_neutral_radius'] == '0' and points['a_body_just_inside_falls_in']
            and points['a_body_just_outside_recedes'] and points['slope_formulas_lie_between_exact_secants']
            and points['neutral_radius_growth_rate_squared_over_lambda'] == '1'
            and points['balanced_dust_density_over_vacuum_density'] == '2'
            and points['balanced_universe_stands_still'] and points['a_slightly_larger_universe_speeds_up']
            and points['a_slightly_smaller_universe_falls_in']
            and points['balanced_universe_curvature_over_lambda'] == '1'
            and points['balanced_universe_growth_rate_squared_over_lambda'] == '1'),
        'E10_balance_at_the_mirror_is_detailed_and_stable_only_while_the_hole_holds_four_fifths': ok(
            thermal['weight_able_to_emit_over_weight_able_to_absorb'] == thermal['boltzmann_factor']
            and thermal['temperature_times_mass_times_8_pi'] == ['1', '1', '1']
            and thermal['a_heavier_hole_is_colder']
            and all(r['entropy_is_stationary_at_equal_temperatures'] for r in thermal['box'])
            and Fraction(thermal['box'][0]['second_variation_over_pi']) < 0
            and Fraction(thermal['box'][1]['second_variation_over_pi']) == 0
            and Fraction(thermal['box'][2]['second_variation_over_pi']) > 0
            and thermal['hole_share_of_the_energy_at_the_margin'] == '4/5'),
        'E11_matter_in_a_ball_adds_the_record_its_boundary_loses': ok(
            ball['records_cancel_for_every_profile'] and len(ball['rows']) == 4
            and ball['uniform_ball_radius_excess_over_M'] == '1/3'
            and ball['uniform_ball_equal_volume_flat_radius_excess_over_M'] == '1/5'
            and ball['rows'][0]['area_lost_over_pi_M'] == '8/5'
            and ball['uniform_ball_area_lost_from_einstein_tensor_over_pi_M'] == '8/5'),
        'N14_inside_a_body_at_rest_chemical_potential_times_clock_rate_is_uniform': ok(
            body['uniform_to_1e-9'] and body['samples'] > 1000
            and body['centre_chemical_potential_over_surface_value'] > 1.2),
        'N12_gravitational_energy_is_negative_and_newtonian_in_the_weak_field': ok(
            energy['uniform_star_deficit_fraction'] > 0 and energy['polytrope_deficit_fraction'] > 0
            and abs(energy['weak_field_deficit_over_newtonian'] - 1) < 1e-3),
        'F3_measured_gravitational_susceptibility_is_negative_and_bounded': ok(
            suscept['all_between_minus_one_and_zero'] and suscept['never_falls_as_g_bar_rises']
            and len(suscept['rows']) == 14 and suscept['largest_gap_to_fitted_relation'] < 0.06),
        'N1_medium_and_geodesic_bending_agree': ok(
            all(r['same_bending_to_1e-12'] and r['same_impact_parameter_to_1e-12'] for r in charts)),
        'N2_weak_field_series_matches_through_fourth_order': ok(
            all(3584 / 5 < r['geodesic_minus_series_over_fifth_power'] < 1.2 * 3584 / 5
                for r in charts if 'geodesic_minus_series_over_fifth_power' in r)
            and sum('geodesic_minus_series_over_fifth_power' in r for r in charts) == 2),
        'N3_each_half_gives_half_the_solar_bending': ok(
            abs(sun['clock_only_over_full'] - 0.5) < 1e-5 and abs(sun['ruler_only_over_full'] - 0.5) < 1e-5
            and abs(sun['full (clock and ruler) arcsec'] - sun['second_order_full_arcsec']) < 1e-9),
        'N4_critical_impact_parameters_match_closed_forms': ok(
            abs(crit['full_index_critical_b_over_m'] - crit['full_index_closed_form_3_sqrt_3']) < 1e-9
            and abs(crit['exponential_index_critical_b_over_m'] - crit['exponential_index_closed_form_2e']) < 1e-9
            and crit['full_index_photon_sphere_found_within_1e-6']
            and crit['exponential_index_photon_sphere_found_within_1e-6']),
        'N5_radius_excess_is_GM_over_3c2_to_leading_order': ok(
            all(abs(v['uniform_ball_excess_metres'] / v['leading_GM_over_3c2_metres'] - 1) < 1e-5
                for v in exc.values())),
        'N6_flat_speed_reproduces_wave10_anchor': ok(
            abs(gal['flat_speed_kms'] - gal['flat_speed_wave10_anchor_kms']) < 0.005
            and abs(gal['bending_with_a0_equal_cH0_over_2pi_arcsec'] / gal['sqrt_pi_rs_over_RH_arcsec'] - 1) < 1e-12),
        'N7_reciprocity_defect_equals_matter_term': ok(all(r['finite_difference_agrees_to_1e-7'] for r in rec['rows'])),
        'N8_clock_rate_and_fall_speed_lie_on_a_unit_circle': ok(
            all(r['integrated_fall_speed_agrees_to_1e-9'] for r in numerical['time_gravity_circle']['rows'])
            and len(numerical['time_gravity_circle']['rows']) == 7),
        'N9_matter_is_the_source_of_the_clock_rate_field': ok(
            all(r['finite_difference_laplacian_agrees_to_1e-5']
                for r in numerical['clock_rate_field_equation']['rows'])),
        'F2_hubble_tied_scale_with_nothing_fitted_stays_within_the_published_systematic': ok(
            abs(scale['fitted_scale_m_s2'] * 1e10 - scale['wave3_certificate_fitted_scale_1e10']) < 5e-4
            and abs(scale['fitted_scale_chi2'] - scale['wave3_certificate_fitted_chi2']) < 5e-4
            and abs(scale['baryons_only_newtonian_chi2'] - scale['wave3_certificate_newtonian_chi2']) < 0.06
            and len(scale['hubble_tied']) == 4
            and all(abs(v['ratio_to_fitted_scale'] - 1) < scale['published_systematic_on_scale_fraction']
                    and v['chi2_nothing_fitted'] < scale['baryons_only_newtonian_chi2'] / 300
                    for v in scale['hubble_tied'].values())),
        'F1_wave3_lensing_bins_sit_on_kinematic_relation_not_0.60_dex_off': ok(
            all(abs(c['offset_dex']) < 2 * c['sigma_dex_common_mode_systematic']
                and c['half_response_distance_in_sigma_common'] > 3
                for c in numerical['galactic_half_test_wave3_bins']['cases'].values())),
    }


def aletheia_parity(root):
    """Optional: replay the Schur and inertia results with aletheia's operator calculus."""
    sys.path.insert(0, str(Path(root).resolve()))
    try:
        from aletheia import calculus as cal
    finally:
        sys.path.pop(0)
    lap, _ = grid_laplacian(3)
    n = len(lap)
    joint = cal.qmat(joint_form(lap))
    pushed = cal.op_schur_pushforward(joint, cal.IndexSet(tuple(range(n, 2 * n))))
    mine = [[-v for v in row] for row in inverse_exact(lap)]       # Schur of 2W is -K^(-1)
    same = all(pushed[i][j] == mine[i][j] for i in range(n) for j in range(n))
    inertia = cal.op_krein_inertia(joint).as_tuple()
    return {'schur_pushforward_matches': same, 'krein_inertia_plus_zero_minus': list(inertia)}


def continuum_parity(root):
    """Optional: replay E7's shares with the double-slit study's own ledger (transmission t, perfect record)."""
    path = Path(root).resolve() / 'studies' / 'observer-capture-double-slit' / 'capture_verifier.py'
    spec = importlib.util.spec_from_file_location('capture_verifier_replay', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    keys = ('wave_share', 'amplitude_share', 'record_share')
    pairs = [(module.ledger(t, Fraction(0), Fraction(1)), mirror_mode_ledger(t)) for t in MIRROR_AMPLITUDES]
    return {'cases': len(pairs),
            'shares_match': all(theirs[k] == mine[k] for theirs, mine in pairs for k in keys)}


def close(a, b, path=''):
    if isinstance(a, dict) and isinstance(b, dict):
        require(a.keys() == b.keys(), f'key mismatch at {path or "root"}')
        for k in a:
            close(a[k], b[k], f'{path}/{k}')
    elif isinstance(a, list) and isinstance(b, list):
        require(len(a) == len(b), f'length mismatch at {path}')
        for i, (x, y) in enumerate(zip(a, b)):
            close(x, y, f'{path}[{i}]')
    elif isinstance(a, float) and isinstance(b, (float, int)) and not isinstance(b, bool):
        require(abs(a - b) <= max(ABS_TOL, REL_TOL * max(abs(a), abs(b))), f'value mismatch at {path}')
    else:
        require(a == b and type(a) is type(b), f'mismatch at {path}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--check', action='store_true',
                        help='recompute in memory and compare with results.json')
    parser.add_argument('--aletheia-root', help='optional checkout of Foundation-0/aletheia for an operator parity replay')
    parser.add_argument('--continuum-root', help='optional checkout of Foundation-0/continuum for a ledger replay')
    args = parser.parse_args(argv)
    try:
        payload = build()
        failed = [k for k, v in payload['status'].items() if v != 'PASS']
        require(not failed, 'checks failed: ' + ', '.join(failed))
        if args.aletheia_root:
            parity = aletheia_parity(args.aletheia_root)
            n = payload['exact']['schur_elimination']['nodes']
            require(parity['schur_pushforward_matches'], 'aletheia Schur pushforward differs')
            require(parity['krein_inertia_plus_zero_minus'] == [n, 0, n], 'aletheia inertia differs')
            print('PASS aletheia parity', json.dumps(parity, sort_keys=True))
        if args.continuum_root:
            replay = continuum_parity(args.continuum_root)
            require(replay['shares_match'], 'continuum ledger gives different shares')
            require(replay['cases'] == len(MIRROR_AMPLITUDES), 'continuum ledger replay is incomplete')
            print('PASS continuum parity', json.dumps(replay, sort_keys=True))
        if args.check:
            saved = json.loads(RESULTS.read_text(encoding='utf-8'))
            close(payload['exact'], saved['exact'], 'exact')
            close(payload['status'], saved['status'], 'status')
            close(payload['inputs'], saved['inputs'], 'inputs')
            close(payload['numerical'], saved['numerical'], 'numerical')
            print(f'PASS {len(payload["status"])} checks; results.json matches')
        else:
            RESULTS.write_text(json.dumps(payload, indent=2, sort_keys=True) + '\n', encoding='utf-8')
            print(f'PASS {len(payload["status"])} checks; wrote {RESULTS.name}')
    except (ProbeError, OSError, ValueError) as exc:
        print(f'FAIL {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
