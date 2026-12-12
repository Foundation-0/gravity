"""Replay exact shell certificates, export integer records and test refusals."""
import argparse
from fractions import Fraction as F
from functools import lru_cache
import json
from pathlib import Path
import subprocess
import sys

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from decide import CAL, GRID, decide, decisions, design_bound
from exact import (UNIT, baryons, cdf_lower, ceil, distance, envelope, exponent,
                   floor, probe, quantiles, sqrt_bounds, wave)
from shell import ROOT, models

CASES = (('NGC1003', False), ('UGC00731', False), ('UGC00731', True))
EXAMPLES = ((5, 8), (50, 45), (0, 0))  # hundredths of km/s
ARCHIVE = 10**8


def check(ok, label):
    if not ok:
        raise ValueError(label)


def units(x, scale):
    n = x*scale
    check(int(n) == n, 'off grid')
    return int(n)


def table(i, m, k):
    """Four-place limits and power for the *displayed* rule."""
    q, q90 = quantiles(k)
    bias, sigma = (F(x, 100) for x in EXAMPLES[i])
    e = bias + q*sigma
    halo, law = ceil(e, 10000), floor(m-e, 10000)
    gap = min(m-halo, law)-bias
    power = 1-2*k*(1-cdf_lower(gap/sigma)) if sigma else 1
    return [units(floor(x, 10000), 10000) for x in
            (m, m/(q+q90), m/2, halo, law, power)]


@lru_cache(maxsize=4)
def stress_corner(i):
    name = CASES[i//2][0]
    radii = design_bound(name)['r']
    rows = {F(row[2]): row for row in models() if row[0] == name}
    result = []
    for n, r in enumerate(radii):
        lo, hi = baryons(rows[r], True)
        if i < 2:
            bw = bh = lo+(hi-lo)*(7 if n == 1 else 1)/8
        else:
            bw, bh = (lo, hi) if n else (hi, lo)
        result.append((exponent(bw, i%2)*10**15//UNIT, bh, wave(bw, i%2)))
    return result


def records():
    for i, (name, wide) in enumerate(CASES):
        d = design_bound(name, wide)
        k = len(d['r'])
        yield ['T', i, units(d['sm'], CAL), units(d['sp'], CAL), units(d['U'], GRID),
               *(units(x, GRID) for x in quantiles(k)), *table(i, d['m'], k)]
        for j, (powers, corner, margin) in enumerate(d['branches']):
            yield ['B', j, *powers, *(units(v, GRID) for v in corner), units(margin, GRID)]
    yield ['X', 34405727200, 72231917900, 1626995000, 3254000000]
    yield ['P', 16, 36, 64]
    # Chord repair is feasible only by lifting the middle ordinate.
    yield ['E', 16, 25, 64, 16, 29, 64]
    rows = json.loads((ROOT/'overlap.json').read_text(), parse_float=F)
    for i, row in enumerate(rows):
        s = row['stress_witness']
        yield ['S', i, *(units(z, ARCHIVE) for z in
                         (s['sW'], s['sH'], *s['H'], *s['bH'])),
               *(z[0] for z in stress_corner(i)), *(units(v, ARCHIVE) for v in s['V_halo'])]
    gas = json.loads((ROOT/'gasmap.json').read_text(), parse_float=F)
    for i, row in enumerate(gas['trials']):
        check(row['pass_5pct'] is False and row['relative_to_first'][0] == 1, 'gas result')
        yield ['G', i, *(units(z, ARCHIVE) for z in
                         (*row['relative_to_first'][1:], row['error']))]


def gas_shape(a, b, err):
    # Enlarge both archived ratios by half a last place. The gas accelerations
    # are only a shape diagnostic. They are not inferred dark accelerations.
    check(0 < b < ARCHIVE < a, 'gas ordering')
    low, high = F(a-b-1, a+b), F(a-b+1, a+b)
    check(low > F(1, 20) and low*ARCHIVE < err+F(1, 2)
          and high*ARCHIVE > err-F(1, 2), 'gas mismatch')
    r = (1865, 2608, 3024)
    y = [(t*g*g*(2*z-1), t*g*g*(2*z+1))
         for t, g, z in zip(r, (3165, 2526, 3745), (ARCHIVE, a, b))]
    check(envelope(r, *zip(*y)) is None and
          probe([t**3 for t in r], (y[0][0], y[1][1], y[2][0])) > 0, 'gas chord')


def counterexample(row):
    check(row == [34405727200, 72231917900, 1626995000, 3254000000], 'example')
    v1, v2, bias, old = (F(z, GRID) for z in row)
    d = design_bound('UGC00731')
    truth = (F('32.77873220837122'), F('73.85891289722250'))
    v = (v1, v2)
    check(max(abs(a-b) for a, b in zip(v, truth)) < bias < F('1.6270'), 'bias witness')
    # The published reconstruction uses this value of U. Also check the new
    # conservative U and the actual adverse corner. Rounding the speed costs
    # one unit. Replacing s- by its 12-place floor costs less than one more,
    # since sqrt(1+x) <= 1+x/2, s- > 0.8 and the rounded speeds are below 100.
    lo, hi = distance(d['a'], v, F('133.08756602192085'))
    check(F('1.6269859474652094') < lo <= hi < F('1.6269859474652095')
          and hi < old-bias and lo > F('3.253980941304049')-bias, 'old cutoff')
    for observed, adverse in zip(v, d['branches'][1][1]):
        check(d['sm'] > F(4, 5) and adverse < 100 and
              abs(observed-adverse)+F(2, GRID) < bias, 'true corner')
    t = decide('UGC00731', v, 0, bias)
    check(not t['reject_wave'] and not t['reject_halo'] and
          t['reject_wave_below'] < t['M'] <= t['M_upper'] < old-bias, 'retention')


def validate(rows):
    it = iter(rows)
    for i, (name, wide) in enumerate(CASES):
        d = design_bound(name, wide)
        k = len(d['r'])
        tag, idx, sm, sp, u, q, q90, *limits = next(it)
        check((tag, idx) == ('T', i), 'case')
        check((F(sm, CAL), F(sp, CAL)) == (d['sm'], d['sp']), 'calibration')
        check(F(u, GRID) == d['U'], 'ceiling')
        check((F(q, GRID), F(q90, GRID)) == quantiles(k), 'quantiles')
        for j, (powers, corner, m) in enumerate(d['branches']):
            tag, branch, *data, margin = next(it)
            check((tag, branch) == ('B', j) and data[:k] == powers, 'branch')
            v = [F(z, GRID) for z in data[k:]]
            check(v == corner, 'speed')
            check(m == F(margin, GRID) and m > 0, 'separation')
        check(limits == table(i, d['m'], k), 'outward bounds')
    tag, *data = next(it)
    check(tag == 'X', 'witness')
    counterexample(data)
    tag, *y = next(it)
    check(tag == 'P' and envelope((1, 2, 3), y, y) == tuple(y), 'shell')
    tag, *bounds = next(it)
    check(tag == 'E' and bounds[:3] == [16, 25, 64] and envelope((1, 2, 3), bounds[:3], bounds[3:]) ==
          (16, F(376, 13), 64), 'chord repair')
    for i in range(4):
        tag, idx, sw, sh, *data = next(it)
        k = 3 if i < 2 else 2
        r = (1865, 2608, 3024) if k == 3 else (273, 819)
        check((tag, idx, len(data)) == ('S', i, 4*k), 'stress identity')
        check((sw, sh) == ((ARCHIVE, ARCHIVE) if k == 3 else (61798726, 144088859)),
              'stress calibration')
        y = [t*t*z for t, z in zip(r, data[:k])]
        check(min(y) > 0 and envelope(r, y, y) == tuple(y) and
              (k == 3 or (data[0] > data[1] and y[0] < y[1])), 'stress shell')
        for j, (u, bh, f) in enumerate(stress_corner(i)):
            t, h, b, power, v = r[j], data[j], data[k+j], data[2*k+j], data[3*k+j]
            check(power == u, 'branch')
            check(abs(b-ARCHIVE*bh) < F(1, 2), 'stress map')
            speeds = [sqrt_bounds(F(t*(2*sw+sign), 200*ARCHIVE)*f[n])[n]*ARCHIVE
                      for n, sign in enumerate((-1, 1))]
            check(v > 0 and speeds[0]-F(1, 2) < v < speeds[1]+F(1, 2)
                  and (2*sh-1)*t*(b+h-1) < 200*v*v + 200*v + 50 and
                  (2*sh+1)*t*(b+h+1) > 200*v*v - 200*v + 50, 'stress speed')
    for i in range(24):
        tag, idx, *data = next(it)
        check((tag, idx) == ('G', i), 'gas identity')
        gas_shape(*data)
    check(next(it, None) is None, 'trailing data')


def encode(rows):
    return ''.join(' '.join(map(str, row))+'\n' for row in rows)


def mutations(rows):
    # Leave the syntax intact. Each row tests one scientific acceptance condition.
    for idx in (0, 3, 6):
        for col in (7, 8, 9, 10, 11, 12):
            if col == 10 and rows[idx][col] == 0:
                continue
            yield idx, {col: -1 if col == 10 else 1}, 'outward bounds'
        yield idx, {2: 1}, 'calibration'
        yield idx, {3: -1}, 'calibration'
        yield idx, {4: -1}, 'ceiling'
        yield idx, {5: -1}, 'quantiles'
        for j in (1, 2):
            yield idx+j, {-1: 1}, 'separation'
            yield idx+j, {-1: -rows[idx+j][-1]}, 'separation'
            yield idx+j, {-2: 1}, 'speed'
    for v in (25, 26):
        yield 10, {2: v-36}, 'shell'
    for v in (34, 35):
        yield 10, {3: v-64}, 'shell'
    yield 11, {5: -1}, 'chord repair'
    for i in range(12, 16):
        yield i, {2: 9*rows[i][2], 3: 9*rows[i][3]}, 'stress calibration'
        yield i, {-1: ARCHIVE}, 'stress speed'
        yield i, {4+(3 if i < 14 else 2): 1}, 'stress map'
        other = rows[i ^ 1]
        yield i, {j: other[j]-rows[i][j] for j in range(4, len(other))}, 'branch'
    yield 16, {-1: 100}, 'gas mismatch'


def replay(binary, rows, expected=None):
    if binary:
        run = subprocess.run([binary], input=encode(rows), text=True, capture_output=True)
        if expected:
            check(run.returncode == 1 and run.stderr.strip() == 'FAIL '+expected,
                  f'C refusal {expected}: {run.returncode} {run.stderr}')
        else:
            check(run.returncode == 0 and run.stdout.startswith('PASS '), run.stderr)
            print(run.stdout.strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export', action='store_true')
    parser.add_argument('--c', help='also replay every certificate through this executable')
    args = parser.parse_args()
    if args.export:
        rows = list(records())
        validate(rows)
        print(encode(rows), end='')
        return
    verify_certificates(args.c)


def verify_tables(rows):
    lines = (ROOT/'README.md').read_text().splitlines()
    for i, label in enumerate(('NGC 1003', 'UGC 731', 'UGC 731, wider map')):
        _, _, _, _, u, _, _, m, sigma, bias, halo, law, power = rows[3*i]
        def four(n):
            return f'{n//10000}.{n%10000:04}'
        row = f'| {label} | {u//GRID}.{u%GRID:09} | {four(m)} | {four(sigma)} | {four(bias)} |'
        check(lines.count(row) == 1, 'published limits')
        if i < 2:
            b, s = EXAMPLES[i]
            row = (f'| {label}, δ = 0.{b:02}, σ = 0.{s:02} km/s | {four(halo)} | '
                   f'{four(law)} | ≥{power//100}.{power%100:02}% |')
            check(lines.count(row) == 1, 'published decision')


def check_boundaries():
    # M = 3 exactly. Check equality and both sides far inside a single printed cell.
    for sign in (-1, 0, 1):
        z = 11 + F(sign, 10**22)
        check(decisions((1, -1), (z, 5), 0, 6, 3) == (sign > 0, sign < 0), 'strict decisions')
    check(decisions((1, -1), (0, 1), 0, 0, 0) == (False, False), 'zero cutoff')
    check(probe((1, 8, 27), (16, 25, 64)) == 10608, 'positive probe')
    a, b, l = 7, 19, 102
    s, t = F(9, a), F(39, b)
    check(a*s*s+b*t*t-(a*s+b*t)**2/(a+b) == F(l*l, a*b*(a+b)), 'variance')
    check((F('2.73436879')+F('1.95996398'))*F('0.69319') > F('3.2540'), 'old noise')


def verify_certificates(binary=None):
    rows = list(records())
    validate(rows)
    verify_tables(rows)
    check_boundaries()
    print('PASS old false rejection reproduced, corrected rule retains both hypotheses')
    print('PASS 24/24 archived gas shapes exceed 5% and violate the shell chord')
    replay(binary, rows)
    for count, (i, edits, why) in enumerate(mutations(rows), 1):
        bad = [r.copy() for r in rows]
        for col, inc in edits.items():
            bad[i][col] += inc
        try:
            validate(bad)
        except ValueError as exc:
            if str(exc) != why:
                raise
        else:
            raise ValueError('surviving mutation '+str(count))
        replay(binary, bad, why)
    print(f'PASS {count}/{count} certificate mutations refused by Python'+(' and C' if binary else ''))


if __name__ == '__main__':
    main()
