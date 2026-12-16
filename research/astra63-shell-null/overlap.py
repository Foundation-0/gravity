"""Supplement to LOCK.md, see EXTENSION.md. Uses design fields only."""
import itertools
import math
from shell import BRANCHES, ROOT, dump, read_design, ring, scales, wave
from score import targets


def box(g,r,expansion):
    # expansion = 0 at design, 1 at stress. This is linear in component errors.
    return [tuple((1-expansion)*a[0]+expansion*b[0] for a,b in
                  zip(ring(g,y,False),ring(g,y,True))) for y in r]


def calibration(g,dd,di):
    s = lambda deg: math.sin(math.radians(deg))
    return ((1-dd)/(1+dd))*(s(g['inc']-di)/s(g['inc']+di))**2


def interval(r,b,br,cusp=False,eps=0.):
    """Return closed q constraints, using only two radii for the NFW closure."""
    if cusp and len(r)!=2:
        raise ValueError('pair only')
    x = [0.]+[y**3 for y in r]
    # Store affine functions A*q-B as tuples (A,B).
    L = [(0.,0.)]+[(y*y*(1-eps)*wave(lo,*br),y*y*hi) for y,(lo,hi) in zip(r,b)]
    U = [(0.,0.)]+[(y*y*(1+eps)*wave(hi,*br),y*y*lo) for y,(lo,hi) in zip(r,b)]
    q0,q1 = 0.,math.inf
    def le(left,right):
        nonlocal q0,q1
        a = left[0]-right[0]
        v = left[1]-right[1]
        if a>0:
            q1 = min(q1,v/a)
        elif a<0:
            q0 = max(q0,v/a)
        elif v<0:
            q1 = -1.
    for j in range(1,len(x)):
        for i in range(j+1):
            le(L[i],U[j])
        for i in range(j):
            for k in range(j+1,len(x)):
                w = (x[j]-x[i])/(x[k]-x[i])
                le(tuple((1-w)*a+w*d for a,d in zip(L[i],L[k])),U[j])
    if cusp:
        # h2 <= h1. Together with M2>=M1 this characterizes the two-ring
        # closed NFW ratio cone; endpoint equality can require a limiting rs.
        le(L[2],tuple(t*(r[1]/r[0])**2 for t in U[1]))
    return q0,q1


def overlap(g,row,br,expansion=0,dd=.10,di=3,eps=0.):
    r = row['r']
    l,h = interval(r,box(g,r,expansion),br,row['model']=='cusp',eps)
    floor = calibration(g,dd,di)
    return dict(q_max=h if math.isfinite(h) else None, q_min=l, geometry_min=floor,
                intersects_closure=max(l,floor)<=min(h,1/floor))


def first_true(f,upper):
    lo,hi = 0.,upper
    if f(lo):
        return 0.
    if not f(hi):
        return None
    for _ in range(55):
        mid = (lo+hi)/2
        if f(mid):
            hi = mid
        else:
            lo = mid
    return hi


def nfw(r,h):
    """Fit the two strictly interior halo forces. H=A f(R/rs)."""
    def f(x):
        return (math.log1p(x)-x/(1+x))/x**2
    target = h[1]/h[0]
    if not (r[0]/r[1])**2 < target < 1:
        raise ValueError('unattainable NFW ratio')
    lo,hi = 1e-7,1e7
    for _ in range(100):
        rs = math.sqrt(lo*hi)
        if f(r[1]/rs)/f(r[0]/rs) < target:
            lo = rs
        else:
            hi = rs
    A = h[0]/f(r[0]/rs)
    return dict(rs_kpc=rs,A=A,H=[A*f(y/rs) for y in r])


def witness(g,row,br):
    r = row['r']
    box_wide = box(g,r,1.)
    if row['model']=='monotone':
        # SAME mass map, distance and inclination for both hypotheses.
        sw = sh = dh = 1.
        bw = bh = [(a+b)/2-.75*math.copysign((b-a)/2,c)
                   for (a,b),c in zip(box_wide,row['standard']['c'])]
    else:
        # Different latent parameters, each within the stress box.
        sw,sh = scales(g,True)
        dh = 1.30
        bw = [box_wide[0][1],box_wide[1][0]]
        bh = [box_wide[0][0],box_wide[1][1]]
    H = [sw/sh*wave(a,*br)-b for a,b in zip(bw,bh)]
    radii = [y*dh for y in r]
    pairs = [(0.,0.)]+list(zip(radii,H))
    slopes = [(y*y*k-x*x*j)/(y**3-x**3)
              for (x,j),(y,k) in itertools.pairwise(pairs)]
    if not all(p>=q>=0 for p,q in itertools.pairwise(slopes)):
        raise ValueError('nonphysical shell witness')
    nf = None
    if row['model']=='cusp':
        nf = nfw(radii,H)
        H = nf['H']
    vW = [math.sqrt(sw*y*wave(b,*br)) for y,b in zip(r,bw)]
    vH = [math.sqrt(sh*y*(b+h)) for y,b,h in zip(r,bh,H)]
    if any(abs(x-y)>1e-9 for x,y in zip(vW,vH)):
        raise ValueError('witness does not reproduce both speeds')
    return dict(sW=sw,sH=sh,bW=bw,bH=bh,rH=radii,H=H,slopes=slopes,
                V_wave=vW,V_halo=vH,nfw=nf)


def extension():
    gs = read_design()
    results = []
    for row in targets():
        if row['name'] not in ('NGC1003','UGC00731'):
            continue
        g = gs[row['name']]
        for br in BRANCHES:
            def calc(*args,**kw):
                return overlap(g,row,br,*args,**kw)
            def yes(*args,**kw):
                return calc(*args,**kw)['intersects_closure']
            results.append(dict(name=g['name'],r=row['r'],branch=br,
                design=calc(),stress=calc(1,.30,5),wide_map_only=calc(1),
                wide_geometry_only=calc(0,.30,5),
                threshold_all=first_true(lambda z:yes(z,.10+.20*z,3+2*z),1.),
                threshold_map_only=first_true(lambda z:yes(z),1.),
                threshold_law_fraction=first_true(lambda z:yes(eps=z),.99),
                threshold_D_wide_map_i5=first_true(lambda z:yes(1,z,5),.95),
                threshold_D_narrow_map_i3=first_true(lambda z:yes(0,z,3),.95),
                stress_witness=witness(g,row,br)))
    return results


if __name__ == '__main__':
    result = extension()
    (ROOT/'overlap.json').write_text(dump(result))
    print(dump(result))
