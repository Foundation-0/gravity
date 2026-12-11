"""Design-only sensitivity and seeded power controls. No catalogue Vobs."""
import math
import random
from statistics import NormalDist
from shell import ALPHA, ROOT, dump, evaluate, read_design, ring
from score import targets, forecast


def scenario(g,row,dd,di,wide):
    I = math.radians(g['inc'])
    s = [(1+sign*dd)*(math.sin(I+sign*math.radians(di))/math.sin(I))**2
         for sign in (-1,1)]
    radii = row['r']
    fields = {r:ring(g,r,wide) for r in radii}
    result = evaluate(row['code'],radii,fields,s,True)
    m = result['margin']
    return dict(dd=dd,di=di,wide=wide,m=m,
                sigma90_zero_bias=forecast(m,len(radii))['forecasts'][0]['sigma90_max'])


def inject(row,N=20000):
    """Stress the test at its boundary under perfectly sign-aligned errors.
    Tests compare a quadratic evaluated at the critical distance to U.
    """
    d = row['standard']
    r = row['r']
    k = len(r)
    c = d['c']
    u = d['U']
    a = [ci/ri for ci,ri in zip(c,r)]
    # H boundary = constant density sphere or limit of flat halo acceleration.
    h = [400*y/r[-1] if k==3 else 400. for y in r]
    halo = [math.sqrt(d['s'][1]*y*(b[int(ci>0)]+z)) for y,b,ci,z in zip(r,d['b_bounds'],c,h)]
    w = min(d['branches'],key=lambda b:b['m'])
    alt = [math.sqrt(d['s'][0])*v for v in w['corner_speeds_s1']]
    m = row['m']
    delta,sigma = (.05,.08) if k==3 else (.5,.45)
    q = NormalDist().inv_cdf(1-ALPHA/(2*k))
    cut = delta+q*sigma
    lower = max(0.,1-2*k*NormalDist().cdf(q-(m-2*delta)/sigma))
    rng = random.Random(630032+k)
    z = [sigma*rng.gauss(0,1) for _ in range(N)]

    def passed(v,x):
        # With fixed sign pattern, shift x in the direction of decreasing T.
        return sum(ai*max(0.,vi-math.copysign(1.,ai)*x)**2 for ai,vi in zip(a,v))>u

    def trial(v,bias):
        hrej = sum(passed(v,cut-bias-e) for e in z)
        wrej = sum(not passed(v,m-cut-bias-e) for e in z)
        return dict(reject_H=hrej/N,reject_W=wrej/N)
    # For each truth, use different signs of systematic bias to challenge
    # size and power separately. These are diagnostic examples, not proofs.
    cases = dict(H_size=trial(halo,delta)['reject_H'],H_false_power=trial(alt,-delta)['reject_H'],
                 W_size=trial(alt,-delta)['reject_W'],W_false_power=trial(halo,delta)['reject_W'])
    return dict(delta=delta,sigma=sigma,cut_H_above=cut,cut_W_below=m-cut,
                power_floor=lower,draws=N,seed=630032+k,truth_H=halo,truth_W=alt,**cases)


def diagnostics():
    gs = read_design()
    out = []
    for row in targets():
        if row['name'] in ('NGC1003','UGC00731'):
            grid = [scenario(gs[row['name']],row,dd,di,wide)
                    for wide in (False,True) for dd in (.05,.10,.30) for di in (3,5)]
            out.append(dict(name=row['name'],sensitivity=grid,injection=inject(row)))
    return out


if __name__=='__main__':
    result = diagnostics()
    (ROOT/'diagnostics.json').write_text(dump(result))
    print(dump([x['injection'] for x in result]))
