"""Exact replay of the frozen morphology search and joint shell constraints."""
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import json
from math import ceil, floor

from exact import PI_LO, PI_HI, baryons, distance, scales, sqrt_bounds, wave
from shell import ROOT, models, tab


def probe(x, y, z, u, v, w):
    """Evaluate the chord defect and independently difference two interval sums."""
    a, b = y-x, z-y
    defect = b*u - (a+b)*v + a*w
    d12, d13, d23 = 4*a*(v-u), 4*(a+b)*(w-u), 4*b*(w-v)
    p1 = -(a+b)*d12 + a*d13
    p3 = b*d13 - (a+b)*d23
    if p1-p3 != 4*(a+b)*defect:
        raise ValueError('unbalanced interval probe')
    return defect


def meet(interval, other):
    """Intersect closed q intervals encoded as four integers (l/d, h/e)."""
    if not interval or not other:
        return None
    l, d, h, e = interval
    u, f, v, g = other
    if u*d > l*f:
        l, d = u, f
    if v*e < h*g:
        h, e = v, g
    return (l, d, h, e) if l*e <= h*d else None


def cut(interval, a, b):
    """Intersect with a*q <= b. Keep equalities including constant rows."""
    if not interval:
        return None
    l, d, h, e = interval
    if a > 0:
        if a*l > b*d:
            return None
        return (l, d, b, a) if a*h > b*e else interval
    if a*h > b*e:
        return None
    return (-b, -a, h, e) if a*l > b*d else interval


def classify(rings, gap, geometry, j, outer):
    # Radii in 0.01 kpc. Store coefficients of Y = R²(q F - b) on a
    # common integer grid. X and Y can be scaled separately. Outer boxes
    # enlarge every force interval and the available calibration range.
    unit = 10**18
    down, up = (floor, ceil) if outer else (ceil, floor)
    sm = down(unit*geometry[0][int(not outer)])
    sp = up(unit*geometry[1][int(outer)])
    q = (sm, sp, sp, sm)
    rows = []
    # Each row represents X and [q*f-c, q*g-b], in radius order.
    for r, (bounds, branches) in rings.items():
        lo, hi = branches[j]
        k = unit*r*r
        f, g = down(k*lo[int(not outer)]), up(k*hi[int(outer)])
        b, c = (v*k for v in bounds)
        if b.denominator != 1 or c.denominator != 1 or f > g or not 0 < sm < sp:
            raise ValueError('invalid search enclosure')
        rows.append((r, r**3, f, g, int(b), int(c)))

    # A contrast separates iff min_q (A*q-B) > 0, since s_H > 0.
    # Joint feasibility additionally requires one q for *all* the prefix
    # and chord constraints, with the origin giving nonnegative mass.
    passed = set()
    pairs = {}
    feasible = cusp = triples = joint = 0
    for (r,x,f,g,b,c), (s,y,h,k,d,e) in combinations(rows, 2):
        if s-r < gap:
            continue
        common = cut(cut(q, -g, -b), -k, -d)
        for code, a, v in ((1, f-k, c-d),
                           (2, probe(0,x,y,0,g,h), probe(0,x,y,0,b,e)),
                           (4, r*r*h-s*s*g, r*r*e-s*s*b)):
            if not cut(q, a, v):
                passed.add((code, (r,s)))
            common = cut(common, a, v)
            if code == 2:
                pairs[r,s] = common
                feasible += bool(common)
        cusp += bool(common)

    for (r,x,f,_,_,c), (s,y,_,k,d,_), (t,z,h,_,_,e) in combinations(rows, 3):
        if s-r < gap or t-s < gap:
            continue
        triples += 1
        # The probe is linear, so checking both coefficients certifies
        # the balanced identity for every calibration, including contact.
        a = probe(x,y,z,f,k,h)
        b = probe(x,y,z,c,d,e)
        if not cut(q, a, b):
            passed.add((3, (r,s,t)))
        common = meet(meet(pairs[r,s], pairs[s,t]), pairs[r,t])
        joint += bool(cut(common, a, b))

    return passed, next(iter(pairs)), len(pairs), triples, feasible, cusp, joint


def margin(rings, geometry, code, radii):
    # Coefficients acting directly on Y, up to a common positive factor.
    x, y, *rest = (r**3 for r in radii)
    if code == 3:
        weights = (rest[0]-y, x-rest[0], y-x)
    else:
        weights = {1:(1,-1), 2:(-y,x), 4:(-radii[1]**2,radii[0]**2)}[code]
    a = [w*Q(r,100) for w,r in zip(weights, radii, strict=True)]
    u = sum(c*Q(r,100)*rings[r][0][int(c>0)] for c,r in zip(a,radii))
    # Check the hypothesis of the rescaling argument on *each* positive
    # tuple. For U >= 0 the largest ceiling uses s+, and the minimum
    # distance uses s-. A negative U would need a different minimization.
    if u < 0:
        raise ValueError('positive candidate with negative ceiling')
    sm, sp = geometry
    roots = []
    for j in range(2):
        endpoints = []
        for side in (0,1):
            v = []
            for c,r in zip(a,radii):
                f = rings[r][1][j][int(c<0)]
                i = side if c>0 else 1-side
                v.append(sqrt_bounds(sm[i]*Q(r,100)*f[i])[i])
            endpoints.append(distance(a, v, sp[1-side]*u)[side])
        roots.append(endpoints)
    lo, hi = map(min, zip(*roots))
    if not 0 < lo <= hi or round(lo,8) != round(hi,8):
        raise ValueError('unresolved speed separation')
    # Nearest rounding only reproduces the historical design record.
    # Distinct rounded scores have the same order as their exact roots.
    return round(lo,8)


def replay(rows, distance_mpc, inc, wide):
    # Six arcsec in hundredths of a kpc. Prove the same integer cut
    # using both rational endpoints for pi.
    gaps = {max(25,ceil(distance_mpc*pi*1000/1080)) for pi in (PI_LO,PI_HI)}
    if len(gaps) != 1:
        raise ValueError('unresolved angular spacing')
    gap = gaps.pop()
    geometry = scales(inc, Q(3 if wide else 1,10), 5 if wide else 3)
    rings = {}
    for row in sorted(rows, key=lambda v:Q(v[2])):
        r = Q(row[2])*100
        if r.denominator != 1 or r in rings or Q(row[1]) != distance_mpc:
            raise ValueError('unexpected catalogue radius or distance')
        b = baryons(row,wide)
        if r >= max(30,gap) and b[0] > 0:
            branches = [[wave(v,j) for v in b] for j in range(2)]
            rings[int(r)] = b, branches

    positives = []
    for j in range(2):
        outer = classify(rings, gap, geometry, j, True)
        inner = classify(rings, gap, geometry, j, False)
        # Inner feasible tuples form a subset of outer feasible tuples,
        # so equal counts also prove equality tuple by tuple.
        if outer != inner:
            raise ValueError('unresolved search or joint shell feasibility')
        positives.append(outer[0])
    _, first, pairs, triples, *_ = outer
    counts = [pairs,pairs,triples,pairs]
    passes = [0]*4
    best = {'monotone': (0,1,first), 'cusp': (0,4,first)}
    for code, radii in sorted(positives[0] & positives[1]):
        passes[code-1] += 1
        model = 'cusp' if code == 4 else 'monotone'
        m = margin(rings,geometry,code,radii)
        if m == best[model][0]:
            raise ValueError('unresolved ranking')
        if m > best[model][0]:
            best[model] = (m,code,radii)
    for model,(m,code,radii) in best.items():
        def mask(v):
            return [0,0,0,v[3]] if model=='cusp' else v[:3]+[0]
        yield dict(model=model,m=m,code=code,r=[Q(r,100) for r in radii],
                   counts=mask(counts),passing=mask(passes))


def verify_sweeps():
    saved = json.loads((ROOT/'design.json').read_text(),parse_float=Q)
    galaxies = {v[0]:(Q(v[2]),Q(v[5]),[]) for v in tab('SPARC_Lelli2016c.mrt',98,175,19)
                if v[0]!='CamB' and 40<=Q(v[5])<=75 and int(v[17]) in (1,2)}
    if len(galaxies) != saved['eligible']:
        raise ValueError('eligible galaxies')
    for row in models():
        if row[0] in galaxies:
            galaxies[row[0]][2].append(row)
    for key in ('standard','stress'):
        found = []
        for name,(d,i,rows) in galaxies.items():
            split = ('engineering','replay')[sha256(name.encode('ascii')).digest()[0]%2]
            for candidate in replay(rows,d,i,key=='stress'):
                found.append(dict(candidate,name=name,split=split))
        found.sort(key=lambda v:(-v['m'],v['name'],v['code'],v['r']))
        if found != saved[key]:
            raise ValueError('exact search differs: '+key)
        counts = [sum(v) for v in zip(*(r['counts'] for r in found))]
        passes = [sum(v) for v in zip(*(r['passing'] for r in found))]
        print(f'PASS exact {key} search and joint feasibility: {passes} of {counts}')
