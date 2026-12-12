"""Rational enclosures for the locked ring model. All endpoints are inclusive."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, pairwise
from math import isqrt

UNIT = 10**28


def floor(x, unit=UNIT):
    return F(x * unit // 1, unit)


def ceil(x, unit=UNIT):
    return -floor(-x, unit)


def atan_bounds(n):
    # Alternating sums at 1/n. Machin's identity keeps both arguments small.
    terms = [F((-1)**j, (2*j+1)*n**(2*j+1)) for j in range(25)]
    return sum(terms[:-1]), sum(terms)


_a, _b = atan_bounds(5)
_c, _d = atan_bounds(239)
PI_LO, PI_HI = floor(16*_a-4*_d), ceil(16*_b-4*_c)


def sqrt_bounds(x):
    n = isqrt(x * UNIT**2 // 1)
    return F(n, UNIT), F(n+1, UNIT)


@lru_cache(maxsize=256)
def sine(deg):
    if not 0 < deg < 90:
        raise ValueError('inclination outside first quadrant')

    def series(x, n):
        t = s = x
        for i in range(1, n+1):
            t *= -x*x / (2*i*(2*i+1))
            s += t
        return s
    return floor(series(deg*PI_LO/180, 15)), ceil(series(deg*PI_HI/180, 16))


def scales(inc, dd, di):
    l, h = sine(inc)
    def endpoint(sign):
        a, b = sine(inc + sign*di)
        s = 1 + sign*dd
        return floor(s*(a/h)**2), ceil(s*(b/l)**2)
    return endpoint(-1), endpoint(1)


def baryons(row, wide):
    r = F(row[2])
    gas, disk, bulge = (v*abs(v)/r for v in map(F, row[5:8]))
    disk *= F(1, 2)
    bulge *= F(7, 10)
    center = gas + disk + bulge
    error = (abs(gas)*(3 if wide else 1)/20 +
             (abs(disk)+abs(bulge))*(4 if wide else 1)/10)
    return center-error, center+error


def exp_neg(u, upper):
    # u is in units of 1/UNIT. Reduce to [0,1] and bound alternating
    # Taylor sums in Horner form. Subtraction reverses the rounding direction.
    shift = max(0, (u // UNIT).bit_length())
    scale = UNIT << shift
    value = UNIT
    n = 28 if upper else 29
    for k in range(n, 0, -1):
        q = value*u
        d = scale*k
        value = UNIT - (q//d if (k % 2 == upper) else (q+d-1)//d)
    for _ in range(shift):
        value = (value*value + (UNIT-1 if upper else 0)) // UNIT
    return value


@lru_cache(maxsize=1024)
def exponent(b, j):
    if b <= 0 or j not in (0, 1):
        raise ValueError('invalid force or branch')
    p, n, a0 = ((47, 97, 1253), (1, 2, 1179))[j]
    z = b / (a0 * F('3.085677581491367'))
    # Bracket the leading bits before Newton iteration from above.
    target = z**p * UNIT**n // 1
    u = 1 << ((target.bit_length()+n-1)//n)
    if n > 2:
        low = u//2
        for _ in range(8):
            mid = (u+low)//2
            if mid**n > target:
                u = mid
            else:
                low = mid
    while True:
        v = ((n-1)*u + target//u**(n-1))//n
        if v >= u:
            break
        u = v
    if not u**n <= target < (u+1)**n:
        raise ArithmeticError('power enclosure')
    return u


@lru_cache(maxsize=1024)
def wave(b, j):
    b = F(b)
    u = exponent(b, j)
    lo = exp_neg(u+1, False)
    hi = exp_neg(u, True)
    return floor(b*UNIT/(UNIT-lo)), ceil(b*UNIT/(UNIT-hi))


def probe(x, y):
    """Difference of balanced interval sums at endpoints 1 and 3."""
    a, b = x[1]-x[0], x[2]-x[1]
    if min(a, b) <= 0:
        raise ValueError('unordered probe')
    q = b, -a-b, a
    def moment(j):
        return sum(w*4*(t-x[j])*(v-y[j]) for w, t, v in zip(q, x, y, strict=True))
    delta = moment(0)-moment(2)
    L = b*y[0] - (a+b)*y[1] + a*y[2]
    if delta != 4*(a+b)*L:
        raise ArithmeticError('balanced interval identity')
    return delta


def envelope(r, lower, upper):
    """Least nonnegative, increasing concave majorant, or None if obstructed."""
    x = [0] + [F(t)**3 for t in r]
    if any(a >= b for a, b in pairwise(x)) or len(r) != len(lower) or len(r) != len(upper):
        raise ValueError('invalid shell grid')
    l = [0, *map(F, lower)]
    y = [max(l[:j+1]) for j in range(len(x))]
    for i, j, k in combinations(range(len(x)), 3):
        a, b = x[j]-x[i], x[k]-x[j]
        y[j] = max(y[j], (b*l[i]+a*l[k])/(a+b))
    if any(t > u for t, u in zip(y[1:], upper)):
        return None
    if any(a > b for a, b in pairwise(y)) or any(
            probe(x[j:j+3], y[j:j+3]) > 0 for j in range(len(x)-2)):
        raise ArithmeticError('invalid constructive envelope')
    return tuple(y[1:])


def contrast(r):
    if len(r) == 2:
        return -F(1), F(1)
    x, y, z = map(F, r)
    w = (y**3-x**3)/(z**3-x**3)
    return (1-w)*(x/y)**2, -F(1), w*(z/y)**2


def distance(a, v, u):
    """Enclose the clipped speed-box root for a fixed scale and ceiling."""
    terms = tuple(zip(a, v, strict=True))
    if min(a) >= 0 or min(v) < 0:
        raise ValueError('invalid speed box')

    def outside(t):
        return sum(c*(max(0, x-t) if c > 0 else x+t)**2 for c, x in terms) > u

    if not outside(0):
        return F(0), F(0)
    lo, hi = F(0), F(1)
    while outside(hi):
        hi *= 2
    while hi-lo > F(1, 10**18):
        mid = (lo+hi)/2
        if outside(mid):
            lo = mid
        else:
            hi = mid
    return lo, hi


def cdf_lower(x):
    """Lower bound on Phi(x), by integrating an odd Taylor minorant of exp(-t²/2)."""
    if x <= 0:
        return F(0)
    # Round the argument down before series evaluation, keeping operands small.
    x = floor(min(x, F(5)), 10**12)
    t = total = x
    for i in range(1, 65 + 1):
        t *= -x*x/(2*i)
        total += t/(2*i+1)
    return F(1, 2) + total/sqrt_bounds(2*PI_HI)[1]


@lru_cache(maxsize=2)
def quantiles(k):
    # Upper endpoints for alpha = 1/80 and 1/10. Check without an inverse CDF.
    q, q90 = {2: (2734368787, 1959963985), 3: (2865260239, 2128045235)}[k]
    result = F(q, 10**9), F(q90, 10**9)
    for x, d in zip(result, (80, 10)):
        if cdf_lower(x) <= 1-F(1, 2*k*d):
            raise ArithmeticError('unsafe Gaussian quantile')
    return result
