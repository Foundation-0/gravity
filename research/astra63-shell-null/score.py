"""Descriptive archive scoring and prospective (not measured) power."""
import hashlib
import json
from statistics import NormalDist
from shell import ROOT, ALPHA, distance, dot, dump, models

LOCK = '337a2016ae9bea978b4838b5274fb8a42fc923e88c96f10d33e4dbad0b67cd2c'
DESIGN = '0042d2c092328e3b00455a94b81f9dfc4bb75f740563ec5835111681d69416d1'


def targets(*, parse_float=float):
    for path,pin in [('LOCK.md',LOCK),('design.json',DESIGN)]:
        raw = (ROOT/path).read_bytes()
        if hashlib.sha256(raw).hexdigest() != pin:
            raise ValueError('analysis lock changed at '+path)
    return json.loads(raw, parse_float=parse_float)['targets']


def forecast(m,k):
    normal = NormalDist()
    q = normal.inv_cdf(1-ALPHA/(2*k))
    q90 = normal.inv_cdf(1-.10/(2*k))
    forecasts = []
    for delta in (0,.5,1,2):
        def power(sig):
            return max(0.,1.-2*k*normal.cdf(q-(m-2*delta)/sig))
        forecasts.append(dict(delta=delta,
            sigma90_max=(m-2*delta)/(q+q90) if m>2*delta else None,
            lower_power={str(sig):power(sig) for sig in (.5,1,2,5)}))
    return dict(q=q,q90=q90,delta_ceiling=m/2,forecasts=forecasts)


def scores():
    rows = targets()
    wanted = {(x['name'],r) for x in rows for r in x['r']}
    archive = {(x[0],float(x[2])):(float(x[3]),float(x[4]))
               for x in models() if (x[0],float(x[2])) in wanted}
    out = []
    for x in rows:
        name, r, d = x['name'], x['r'], x['standard']
        vals = [archive[name,y] for y in r]
        v,err = zip(*vals)
        # Recompute c without rounding for evaluation on public velocities.
        from shell import contrast
        a = [c/y for c,y in zip(contrast(x['code'],r),r)]
        out.append(dict(name=name,split=x['split'],model=x['model'],r=r,
            m=x['m'],**forecast(x['m'],len(r)),
            retrospective_only=dict(V=v,error=err,T=dot(a,[z*z for z in v]),
                                    M=distance(d['U'],a,v))))
    return out


if __name__ == '__main__':
    result = scores()
    (ROOT/'scores.json').write_text(dump(result))
    print(dump(result))
