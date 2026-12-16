"""Conditional prospective calculator. Use only after the documented feasibility checks."""
import argparse
import math
from shell import dump, read_design, frozen, distance_bounds, dot
from score import forecast, targets
from statistics import NormalDist


def decide(name,v,sigma,bias):
    x = next(r for r in targets() if r['name']==name)
    k = len(x['r'])
    if len(v)!=k or not all(math.isfinite(z) for z in [*v,sigma,bias]) or sigma<0 or bias<0:
        raise ValueError(f'need {k} finite speeds, nonnegative sigma and bias')
    d = frozen(read_design()[name],x)
    m = d['margin']
    a = [c/r for c,r in zip(d['c'],x['r'])]
    projected = [max(0.,vi) for vi in v]
    m_lo, m_hi = distance_bounds(d['U'],a,projected)
    q = forecast(m,k)['q']
    radius = bias+q*sigma
    power = max(0.,1-2*k*NormalDist().cdf(q-(m-2*bias)/sigma)) if sigma else float(m>2*bias)
    reject_halo = m_lo > radius
    reject_wave = m_hi < m - radius
    return dict(conditional_on_all_gates=True,name=name,model=x['model'],radii_kpc=x['r'],
                speeds=projected,sigma=sigma,bias=bias,margin=m,M=m_lo,M_lower=m_lo,M_upper=m_hi,
                T=dot(a,[z*z for z in projected]),halo_ceiling=d['U'],
                reject_halo_above=radius,reject_wave_below=m-radius,
                reject_halo=reject_halo,reject_wave=reject_wave,
                undecided=not reject_halo and not reject_wave,power_floor=power)


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('galaxy',choices=['NGC1003','UGC00731'])
    p.add_argument('speeds',type=float,nargs='+',help='catalogue km/s, increasing radius')
    p.add_argument('--sigma',required=True,type=float,help='Gaussian marginal SD cap in km/s')
    p.add_argument('--bias',required=True,type=float,help='absolute bias cap in km/s')
    args = p.parse_args()
    print(dump(decide(args.galaxy,args.speeds,args.sigma,args.bias)))
