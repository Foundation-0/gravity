"""Frozen design and scoring core. Units are km/s, kpc, (km/s)^2/kpc."""
from __future__ import annotations
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent
PINS = {
    'MassModels_Lelli2016c.mrt':'9108994b12cc401b94a1768beca61c53ec354779385c9c9cc571049f3043244c',
    'SPARC_Lelli2016c.mrt':'5aa0501f6b0d881fa579030e315e7b5b6ef561a5bd3a07472f9929c7e5728243',
}
BRANCHES = ((0.94, 1.253), (1.0, 1.179))
SI = 1e6/3.085677581491367e19
ARC = 180*3600/math.pi/1000
SPLITS = ('engineering','replay')
MODELS = ('monotone','cusp')
ALPHA = 0.0125


def tab(name, skip, n, width):
    raw = (ROOT/'data'/name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[name]:
        raise ValueError('source checksum: '+name)
    rows = [line.split() for line in raw.decode('ascii').splitlines()[skip:]]
    if len(rows) != n or any(len(x) != width for x in rows):
        raise ValueError('schema')
    return rows


def models():
    return tab('MassModels_Lelli2016c.mrt',25,3391,10)


def read_design():
    # Whitelist fields. Neither velocity, velocity error nor Vflat enters the design.
    gs = {}
    for x in tab('SPARC_Lelli2016c.mrt',98,175,19):
        name = x[0]
        gs[name] = dict(name=name, split=SPLITS[hashlib.sha256(name.encode('ascii')).digest()[0]%2],
                        D=float(x[2]), inc=float(x[5]), Q=int(x[17]), rings={})
    for x in models():
        g = gs[x[0]]
        r = float(x[2])
        if g['D'] != float(x[1]) or r in g['rings'] or r <= 0:
            raise ValueError('radius/distance')
        g['rings'][r] = tuple(float(x[j]) for j in (5,6,7))
    return gs


def wave(b, ds, a):
    z = (b*SI/(a*1e-10))**(ds/(1+ds))
    return -b/math.expm1(-z)


def scales(g, stress=False):
    dd, di = (.3,5) if stress else (.1,3)
    s = lambda deg: math.sin(math.radians(deg))
    i = g['inc']
    return tuple((1+j*dd)*(s(i+j*di)/s(i))**2 for j in (-1,1))


def ring(g, r, stress=False):
    gas, disk, bulge = [v*abs(v)/r for v in g['rings'][r]]
    errg, errs = (.15,.40) if stress else (.05,.10)
    b = gas+.5*disk+.7*bulge
    e = errg*abs(gas)+errs*(.5*abs(disk)+.7*abs(bulge))
    if b-e <= 0:
        return None
    # entries [0],[1] at lower/upper baryon corners
    return tuple((x,)+tuple(math.sqrt(r*wave(x,*p)) for p in BRANCHES) for x in (b-e,b+e))


def contrast(code, r):
    if code == 1:
        return ((r[0]/r[1])**2,-1.)
    if code == 2:
        return (-r[1]/r[0],1.)
    if code == 3:
        x,y,z = r
        w = (y**3-x**3)/(z**3-x**3)
        return ((1-w)*(x/y)**2,-1.,w*(z/y)**2)
    if code == 4:
        return (-1.,1.)
    raise ValueError(code)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


def distance_bounds(u, a, v, s=(1.,1.)):
    """Lower and upper bounds on the minimum distance over sqrt(s) * v to
    sum(a V²) <= u in the max norm. The lower endpoint is known infeasible and
    the upper endpoint feasible, so the true distance lies between them.
    Piecewise quadratic minimization in lambda=sqrt(s) is exact up to roundoff.
    Also handles a negative ceiling. Every contrast has a negative term.
    """
    lo, hi = map(math.sqrt,s)
    at_zero = dot(a,[x*x for x in v])
    if min(s[0]*at_zero,s[1]*at_zero) <= u:
        return 0., 0.

    def feasible(t):
        def value(lam):
            return sum(c*(max(0.,lam*x-t) if c>0 else lam*x+t)**2
                       for c,x in zip(a,v)) <= u
        if value(lo) or value(hi):
            return True
        # u >= 0 implies the smallest lambda minimizes distance by rescaling.
        if u >= 0 or lo == hi:
            return False
        cuts = [lo]+sorted(t/x for c,x in zip(a,v) if c>0 and x>0 and lo<t/x<hi)+[hi]
        for left,right in itertools.pairwise(cuts):
            active = [(c,x) for c,x in zip(a,v) if c<0 or (left+right)*x>2*t]
            aa = sum(c*x*x for c,x in active)
            if aa > 0:
                vertex = t*sum(abs(c)*x for c,x in active)/aa
                if left<vertex<right and value(vertex):
                    return True
            if value(left):
                return True
        return False

    low,high = 0.,1.
    while not feasible(high):
        high *= 2
    for _ in range(48):
        mid = (low+high)/2
        if feasible(mid):
            high = mid
        else:
            low = mid
    return low, high


def distance(u, a, v, s=(1.,1.)):
    """Lower endpoint of distance_bounds, kept for callers that only need it."""
    return distance_bounds(u, a, v, s)[0]


def evaluate(code, r, rings, s, details=False):
    c = contrast(code,r)
    a = tuple(x/y for x,y in zip(c,r))
    bmax = [rings[y][int(x>0)][0] for x,y in zip(c,r)]
    u0 = dot(c,bmax)
    u = max(si*u0 for si in s)
    vals = [rings[y][int(x<0)] for x,y in zip(c,r)]
    dscores = []
    for j in (1,2):
        v = tuple(row[j] for row in vals)
        m = distance(u,a,v,s)
        if not details and not m:
            return 0.
        f0 = dot(a,[x*x for x in v])
        dscores.append(dict(branch=BRANCHES[j-1],m=m,corner_speeds_s1=v,
                            lower_T=min(si*f0 for si in s)))
    if details:
        return dict(s=s,c=c,U=u,b_bounds=[[z[0] for z in rings[y]] for y in r],
                    branches=dscores,margin=min(d['m'] for d in dscores))
    return min(d['m'] for d in dscores)


def eligible(g):
    return g['name'] != 'CamB' and 40<=g['inc']<=75 and g['Q'] in (1,2)


def rank(x):
    return (-x['m'],x['name'],x['code'],x['r'])


def search(gs, stress=False):
    best = []
    for name, g in sorted(gs.items()):
        if not eligible(g):
            continue
        gap = max(.25,6*g['D']/ARC)
        s = scales(g,stress)
        rings = {r:b for r in sorted(g['rings']) if r+1e-12>=max(.3,gap)
                 and (b:=ring(g,r,stress)) is not None}
        for model,codes in zip(MODELS,((1,2,3),(4,))):
            top, counts, passing = None,[0]*4,[0]*4
            for code in codes:
                for r in itertools.combinations(rings,3 if code==3 else 2):
                    if any(y-x+1e-12<gap for x,y in itertools.pairwise(r)):
                        continue
                    counts[code-1] += 1
                    m = evaluate(code,r,rings,s)
                    if m>0:
                        passing[code-1] += 1
                    if top is None or m>top['m']:
                        top = dict(model=model,split=g['split'],name=name,code=code,r=r,m=m)
            if top is not None:
                best.append(dict(top,counts=counts,passing=passing))
    return sorted(best,key=rank)


def winners(best):
    return [min((x for x in best if x['split']==sp and x['model']==mod),key=rank)
            for mod in MODELS for sp in SPLITS]


def frozen(g, row, stress=False):
    r = row['r']
    rings = {y:ring(g,y,stress) for y in r}
    if None in rings.values():
        return dict(invalid='baryonic lower bound nonpositive')
    return evaluate(row['code'],r,rings,scales(g,stress),True)


def clean(obj):
    if isinstance(obj,float):
        return round(obj,8)
    if isinstance(obj,(tuple,list)):
        return list(map(clean,obj))
    if isinstance(obj,dict):
        return {k:clean(v) for k,v in obj.items()}
    return obj


def dump(obj):
    return json.dumps(clean(obj),sort_keys=True,allow_nan=False,indent=2)+'\n'


def design():
    gs = read_design()
    result = {'eligible':sum(eligible(g) for g in gs.values())}
    for stress,key in ((False,'standard'),(True,'stress')):
        best = search(gs,stress)
        result[key] = best
        result[key+'_summary'] = [
            dict(model=mod, split=sp, galaxies=len(sub),
                 positive=sum(x['m']>0 for x in sub),
                 tests=[sum(x['counts'][i] for x in sub) for i in range(4)],
                 passes=[sum(x['passing'][i] for x in sub) for i in range(4)])
            for mod in MODELS for sp in SPLITS
            for sub in [[x for x in best if x['model']==mod and x['split']==sp]]]
    result['targets'] = []
    for x in winners(result['standard']):
        g = gs[x['name']]
        result['targets'].append(dict(x, D=g['D'],inc=g['inc'],Q=g['Q'],
            arcsec=[r*ARC/g['D'] for r in x['r']],
            standard=frozen(g,x),stress=frozen(g,x,True)))
    return result


if __name__ == '__main__':
    result = design()
    (ROOT/'design.json').write_text(dump(result))
    print(dump({key:val for key,val in result.items() if 'summary' in key or key=='targets'}))
