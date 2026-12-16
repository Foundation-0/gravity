"""Unit-free gas-force shape audit, not a model fit. See MAP_LOCK.md."""
from functools import lru_cache
from collections import defaultdict
from hashlib import sha256
import gzip
import math
import struct
from shell import ROOT, ARC, dump, read_design
from score import targets

PIN = 'c14ffdbfe8f99069dc49665469c23b0f2abd3e23d2b9a269defc947ec4b619e5'


def pixels():
    # Minimal reader ONLY for this hash-pinned 2D, unscaled, float32 FITS.
    data = gzip.decompress((ROOT/'data/NGC1003-HR_coldens.fits.gz').read_bytes())
    if sha256(data).hexdigest()!=PIN:
        raise ValueError('HALOGAS source')
    keys = {}
    for i in range(0,len(data),80):
        card = data[i:i+80].decode('ascii')
        if card.startswith('END     '):
            offset = (i+80+2879)//2880*2880
            break
        if card[8:10]=='= ':
            keys[card[:8].strip()] = card[10:].split('/')[0].strip()
    if tuple(float(keys[k]) for k in ('BITPIX','NAXIS','NAXIS1','NAXIS2','BSCALE','BZERO')) != (-32,2,1024,1024,1,0):
        raise ValueError('FITS layout')
    sx,sy = [3600*float(keys[k]) for k in ('CDELT1','CDELT2')]
    cx,cy = [float(keys[k])-1 for k in ('CRPIX1','CRPIX2')]
    out = []
    for j,(col,) in enumerate(struct.iter_unpack('>f',data[offset:offset+4*1024**2])):
        if math.isfinite(col) and col!=0:
            out.append(((j%1024-cx)*sx,(j//1024-cy)*sy,col/1e20))
    return out


@lru_cache(None)
def angles(n):
    return tuple(math.cos((i+.5)*2*math.pi/n) for i in range(n//2))


@lru_cache(None)
def kernel(R,a,h,n):
    # Symmetry doubles the first half of a midpoint cosine rule.
    c,d = R**2+a**2+h**2, 2*R*a
    return math.fsum((R-a*u)/(c-d*u)**1.5 for u in angles(n))*2/n


def calc(g,r,pix,inc=67.,east=0.,h=.6,step=1.,n=2048):
    pa = math.radians(276.3)
    sp,cp = math.sin(pa),math.cos(pa)
    ci = math.cos(math.radians(inc))
    rings = defaultdict(float)
    for x,y,col in pix:
        x -= east
        if x*x+y*y>800**2:
            continue
        a = math.hypot(x*sp+y*cp,(x*cp-y*sp)/ci)
        rings[int(a/step)] += col
    # Summing projected columns already gives mass weights up to a constant.
    radii = [(j+.5)*step*g['D']/ARC for j in rings]
    accel = [math.fsum(m*kernel(R,a,h,n) for m,a in zip(rings.values(),radii)) for R in r]
    compare = [g['rings'][R][0]*abs(g['rings'][R][0])/R for R in r]
    ratio = [u/v for u,v in zip(accel,compare)]
    lo,hi = min(ratio),max(ratio)
    if lo<=0:
        raise ValueError('no common positive force shape')
    residual = [u*2/(hi+lo)-1 for u in ratio]
    return dict(i=inc,east=east,h=h,step=step,n=n,relative_to_first=[u/ratio[0] for u in ratio],
                best_fractional_errors=residual,error=(hi-lo)/(hi+lo),pass_5pct=hi-lo<=.05*(hi+lo))


def gas_audit():
    g = read_design()['NGC1003']
    r = next(x['r'] for x in targets() if x['name']=='NGC1003')
    pix = pixels()
    trials = [calc(g,r,pix,i,east,h) for i in (64,67,70,70.4)
              for east in (0,10) for h in (.3,.6,1.)]
    return dict(name='NGC1003',r=r,nominal=calc(g,r,pix),fine=calc(g,r,pix,step=.5,n=4096),
                range_error=[fn(x['error'] for x in trials) for fn in (min,max)],
                pass_count=sum(x['pass_5pct'] for x in trials),trials=trials)


if __name__ == '__main__':
    result = gas_audit()
    (ROOT/'gasmap.json').write_text(dump(result))
    print(dump({k:v for k,v in result.items() if k!='trials'}))
