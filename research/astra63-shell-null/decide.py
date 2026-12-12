"""Conditional prospective calculator. Use only after the documented feasibility checks."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
import json
from pathlib import Path
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from exact import (UNIT, baryons, cdf_lower, ceil, contrast, distance, exponent,
                   floor, quantiles, scales, sqrt_bounds, wave)
from shell import models
from score import targets

GRID = 10**9
CAL = 10**12


@lru_cache(maxsize=3)
def design_bound(name, wide=False):
    """Lower the Wave corner and raise U, then use this same U for all tests."""
    if name not in ('NGC1003', 'UGC00731') or (wide and name != 'UGC00731'):
        raise ValueError('unknown design')
    x = next(row for row in targets(parse_float=F) if row['name'] == name)
    r = tuple(x['r'])
    rows = {F(row[2]): row for row in models() if row[0] == name}
    c = contrast(r)
    a = tuple(t/y for t, y in zip(c, r))
    sm, sp = scales(x['inc'], F(1, 10), 5 if wide else 3)
    low, high = floor(sm[0], CAL), ceil(sp[1], CAL)
    b = [baryons(rows[y], wide) for y in r]
    u = ceil(high*sum(t*z[int(t > 0)] for t, z in zip(c, b)), GRID)
    if u <= 0:
        raise ValueError('positive ceiling required for rescaling')
    branches = []
    for j in (0, 1):
        corner, powers = [], []
        for t, y, z in zip(c, r, b):
            v = z[int(t < 0)]
            powers.append(exponent(v, j)*10**15//UNIT)
            i = int(t < 0)
            speed = sqrt_bounds(low*y*wave(v, j)[i])[i]
            corner.append((ceil if i else floor)(speed, GRID))
        m = floor(distance(a, corner, u)[0], GRID)
        if m <= 0:
            raise ValueError('no certified speed separation')
        branches.append((powers, corner, m))
    return dict(r=r, model=x['model'], a=a, sm=low, sp=high, U=u,
                branches=branches, m=min(z[2] for z in branches))


def decisions(a, v, u, m, radius):
    # P is strictly decreasing for t >= 0. Evaluating at each rational
    # cutoff compares the root exactly, even if a bisection straddles it.
    def p(t):
        return sum(c*(max(0, z-t) if c > 0 else z+t)**2 for c, z in zip(a, v, strict=True))
    return p(radius) > u, m > radius and p(m-radius) < u


def decide(name, v, sigma, bias):
    d = design_bound(name)
    k = len(d['r'])
    sigma, bias = F(sigma), F(bias)
    if len(v) != k or sigma < 0 or bias < 0:
        raise ValueError(f'need {k} finite speeds, nonnegative sigma and bias')
    projected = [max(F(0), F(z)) for z in v]
    m, a, u = d['m'], d['a'], d['U']
    lo, hi = distance(a, projected, u)
    q, _ = quantiles(k)
    radius = ceil(bias+q*sigma, CAL)
    halo, law = decisions(a, projected, u, m, radius)
    t = sum(c*z*z for c, z in zip(a, projected))
    gap = m-radius-bias
    power = (max(0, 1-2*k*(1-cdf_lower(gap/sigma))) if sigma else int(gap > 0))
    return dict(conditional_on_all_gates=True, name=name, model=d['model'], radii_kpc=d['r'],
                speeds=projected, sigma=sigma, bias=bias, margin=m, M=floor(lo, CAL),
                M_upper=ceil(hi, CAL), T=floor(t, CAL), halo_ceiling=u,
                reject_halo_above=radius, reject_wave_below=m-radius,
                reject_halo=halo, reject_wave=law,
                power_floor=floor(power, CAL))


def number(x):
    """Serialize terminating rationals as JSON numbers without a binary float."""
    if isinstance(x, F):
        sign = '-' if x < 0 else ''
        n, d = abs(x.numerator), x.denominator
        f = d
        for p in (2, 5):
            while f % p == 0:
                f //= p
        if f != 1:
            raise ValueError('nonterminating decimal')
        s, rem = divmod(n, d)
        digits = ''
        while rem:
            digit, rem = divmod(rem*10, d)
            digits += str(digit)
        return sign+str(s)+('.'+digits if digits else '')
    if isinstance(x, (list, tuple)):
        return '['+', '.join(map(number, x))+']'
    return json.dumps(x)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('galaxy', choices=['NGC1003', 'UGC00731'])
    p.add_argument('speeds', nargs='+', help='catalogue km/s, increasing radius')
    p.add_argument('--sigma', required=True, help='Gaussian marginal SD cap in km/s')
    p.add_argument('--bias', required=True, help='absolute bias cap in km/s')
    args = p.parse_args()
    try:
        from decimal import Decimal
        result = decide(args.galaxy, list(map(Decimal, args.speeds)),
                        Decimal(args.sigma), Decimal(args.bias))
        print('{\n'+',\n'.join(f'  "{k}": {number(v)}' for k, v in sorted(result.items()))+'\n}')
    except (ValueError, ArithmeticError) as exc:
        p.error(str(exc))
