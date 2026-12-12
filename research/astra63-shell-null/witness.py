"""Certify the rounded overlap archive using rational inner and outer boxes."""
from fractions import Fraction as Q
import json

from exact import baryons, envelope, probe, scales, sqrt_bounds, wave
from shell import ROOT, models, tab

HALF = Q(5, 10**9)  # half a unit at the archive's eight decimal places
BRANCHES = ([Q('.94'), Q('1.253')], [Q(1), Q('1.179')])
RADII = {'NGC1003': [Q('18.65'), Q('26.08'), Q('30.24')], 'UGC00731': [Q('2.73'), Q('8.19')]}


def check(ok, label):
    if not ok:
        raise ValueError('overlap: ' + label)


def archived(value, *bounds):
    """The entire analytic enclosure must lie inside this one rounding cell."""
    return isinstance(value, Q) and all(abs(value - x) < HALF for x in bounds)


def limits(r, forces, inner):
    """Intersect affine half-lines in q. Inner shrinks the allowed Y intervals."""
    x = [Q(0)] + [t**3 for t in r]
    lower = [(Q(0), Q(0))]  # A*q - B
    upper = lower.copy()
    for t, (lo, hi, f, g) in zip(r, forces, strict=True):
        lower.append((t*t*f[inner], t*t*hi))
        upper.append((t*t*g[1-inner], t*t*lo))
    lo, hi = Q(0), None

    def le(left, right):
        nonlocal lo, hi
        a, b = (u-v for u, v in zip(left, right))
        if a < 0:
            lo = max(lo, b/a)
        elif a > 0:
            hi = b/a if hi is None else min(hi, b/a)
        else:
            check(b >= 0, 'empty affine constraint')

    for j in range(1, len(x)):
        le(lower[j], upper[j])
        for i in range(j):
            le(lower[i], upper[j])
            for k in range(j+1, len(x)):
                w = (x[j]-x[i]) / (x[k]-x[i])
                le(tuple(a+w*(b-a) for a, b in zip(lower[i], lower[k])), upper[j])
    if len(r) == 2:
        le(lower[2], tuple(v*(r[1]/r[0])**2 for v in upper[1]))
    return lo, hi


def contacts(row, j, inc, narrow, wide):
    def test(z=0, dd=Q('.1'), di=3, eps=0, saved=None):
        sm, sp = scales(inc, dd, di)
        forces = []
        for u, v in zip(narrow, wide):
            lo, hi = (a+z*(b-a) for a, b in zip(u, v))
            forces.append((lo, hi, [(1-eps)*f for f in wave(lo, j)], [(1+eps)*f for f in wave(hi, j)]))
        hits = []
        for inner in (0, 1):
            floor = sm[inner]/sp[1-inner]
            low, high = limits(row['r'], forces, inner)
            q = max(low, floor)
            hits.append(q <= 1/floor and (high is None or q <= high))
            if saved is not None:
                check(archived(saved['geometry_min'], floor) and archived(saved['q_min'], low)
                      and (saved['q_max'] is None if high is None else archived(saved['q_max'], high)),
                      'calibration interval')
                check(saved['intersects_closure'] is hits[-1], 'classification')
        check(hits[0] == hits[1], 'unresolved contact')
        return hits[0]

    test(saved=row['design'])
    test(1, Q('.3'), 5, saved=row['stress'])
    test(1, saved=row['wide_map_only'])
    test(0, Q('.3'), 5, saved=row['wide_geometry_only'])
    # All five paths widen nested sets. Bracket first contact in the saved cell.
    for key, experiment in (
        ('all', lambda z: test(z, Q('.1')+Q('.2')*z, 3+2*z)),
        ('map_only', test), ('law_fraction', lambda z: test(eps=z)),
        ('D_wide_map_i5', lambda z: test(1, z, 5)),
        ('D_narrow_map_i3', lambda z: test(0, z, 3)),
    ):
        value = row['threshold_'+key]
        if value is None:
            check(key == 'map_only' and not experiment(1), key)
        elif value == 0:
            check(experiment(0), key)
        else:
            check(HALF < value < 1 and not experiment(value-HALF) and experiment(value+HALF), key)


def nfw_force(x):
    # log(1+x) = 2*atanh(t). Bound the omitted terms by a geometric tail.
    t = x/(2+x)
    log = 2*sum(t**k/k for k in range(1, 32, 2))
    f = (log-x/(1+x))/x**2
    return f, f+2*t**33/(33*(1-t*t)*x*x)


def nfw(n, r, h):
    check(n['rs_kpc'] > HALF and n['A'] > HALF, 'positive NFW parameters')
    low, high = n['rs_kpc']-HALF, n['rs_kpc']+HALF
    # Opposite strict signs prove a finite root by continuity. Narrow its
    # bracket until H1/f(R1/rs) also rounds to the archived amplitude.
    def below(rs):
        a, b = [nfw_force(t/rs) for t in r]
        if b[1]*h[0][1] < a[0]*h[1][0]:
            return True
        check(b[0]*h[0][0] > a[1]*h[1][1], 'unresolved NFW ratio')
        return False

    check(below(low) and not below(high), 'NFW bracket')
    for _ in range(12):
        mid = (low+high)/2
        if below(mid):
            low = mid
        else:
            high = mid
    check(archived(n['A'], h[0][0]/nfw_force(r[0]/high)[1],
                   h[0][1]/nfw_force(r[0]/low)[0]), 'NFW amplitude')


def stress(s, r, j, inc, wide):
    cusp = len(r) == 2
    for key in ('bW', 'bH', 'H', 'rH', 'V_wave', 'V_halo', 'slopes'):
        check(len(s[key]) == len(r), 'dimension '+key)
    sw, sh = scales(inc, Q('.3'), 5) if cusp else ((Q(1),)*2,)*2
    check(archived(s['sW'], *sw) and archived(s['sH'], *sh), 'stress calibration')
    radii = [t*(Q('1.3') if cusp else 1) for t in r]
    check(s['rH'] == radii, 'halo radii')
    x, y, h = [Q(0)], [(Q(0), Q(0))], []
    for i, (t, (lo, hi)) in enumerate(zip(r, wide, strict=True)):
        if cusp:
            bw, bh = (hi, lo) if i == 0 else (lo, hi)
        else:
            bw = bh = lo + (7 if i == 1 else 1)*(hi-lo)/8
        check(archived(s['bW'][i], bw) and archived(s['bH'][i], bh), 'stress map')
        f = wave(bw, j)
        h.append(tuple(sw[k]*f[k]/sh[1-k]-bh for k in (0, 1)))
        check(archived(s['H'][i], *h[-1]), 'halo force')
        for k in (0, 1):
            vw = sqrt_bounds(t*sw[k]*f[k])[k]
            vh = sqrt_bounds(t*sh[k]*(bh+h[-1][k]))[k]
            check(archived(s['V_wave'][i], vw, vh) and s['V_wave'][i] == s['V_halo'][i], 'speed')
        x.append(radii[i]**3)
        y.append(tuple(radii[i]**2*z for z in h[-1]))
        slope = [(y[-1][k]-y[-2][1-k])/(x[-1]-x[-2]) for k in (0, 1)]
        check(slope[0] >= 0 and archived(s['slopes'][i], *slope), 'shell slope')
        if i:
            # Largest possible signed defect over the entire enclosure.
            check(probe(x[-3:], (y[-3][1], y[-2][0], y[-1][1])) <= 0, 'concavity')
    check(envelope(radii, *zip(*y[1:])) is not None, 'stress envelope')
    if cusp:
        check(h[0][0] > h[1][1] and y[1][1] < y[2][0], 'strict NFW ratio')
        check(s['nfw'] is not None and s['nfw']['H'] == s['H'], 'NFW forces')
        nfw(s['nfw'], radii, h)
    else:
        check(s['nfw'] is None, 'unexpected NFW parameters')


def verify_witnesses(rows=None):
    if rows is None:
        rows = json.loads((ROOT/'overlap.json').read_text(), parse_float=Q, parse_constant=Q)
    inc = {x[0]: Q(x[5]) for x in tab('SPARC_Lelli2016c.mrt', 98, 175, 19)}
    data = {(x[0], Q(x[2])): x for x in models() if x[0] in RADII}
    expected = [(name, j) for name in RADII for j in (0, 1)]
    check(len(rows) == len(expected), 'record count')
    for row, (name, j) in zip(rows, expected, strict=True):
        r = RADII[name]
        check(row['name'] == name and row['branch'] == BRANCHES[j] and row['r'] == r, 'identity')
        narrow, wide = [[baryons(data[name, t], w) for t in r] for w in (False, True)]
        contacts(row, j, inc[name], narrow, wide)
        s = row['stress_witness']
        stress(s, r, j, inc[name], wide)
        try:
            stress(dict(s, sW=s['sW']*10, sH=s['sH']*10), r, j, inc[name], wide)
        except ValueError as exc:
            if str(exc) != 'overlap: stress calibration':
                raise
        else:
            raise ValueError('accepted inadmissible calibration')
    print('PASS 16 overlap classifications, 20 contact checks, four stress witnesses and calibration controls')
