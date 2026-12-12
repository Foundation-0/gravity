"""Offline CPU verifier. It never rewrites data, outputs or manifests."""
from decimal import Decimal as D, localcontext
from hashlib import sha256
import itertools
import json
import math
import runpy
import sys
from pathlib import Path

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from sweep import verify_sweeps
from witness import verify_witnesses
from certify import verify_certificates

from shell import ROOT, SI, BRANCHES, design, distance, dump, wave
from score import scores
from overlap import extension
from gasmap import gas_audit
from diagnostics import diagnostics
from decide import decide


def require(check,msg):
    if not check:
        raise ValueError(msg)


def near(a,b,tol,msg):
    require(abs(float(a)-float(b))<=tol, f'{msg}: {a} vs {b}')


def sine(deg):
    pi = D('3.1415926535897932384626433832795028841971693993751')
    x = deg*pi/180
    return sum((-1)**i*x**(2*i+1)/math.factorial(2*i+1) for i in range(28))


def independent(target,score):
    """Re-read fixed-width rows, enumerate component corners, solve the quadratic."""
    name = target['name']
    r = list(map(lambda a:D(str(a)),target['r']))
    raw = (ROOT/'data/MassModels_Lelli2016c.mrt').read_text().splitlines()[25:]
    lines = {D(x[19:25]):x for x in raw if x[:11].strip()==name}
    if len(r)==2:
        c = [-D(1),D(1)]
    else:
        x,y,z = r
        c = [(x/y)**2*(z**3-y**3)/(z**3-x**3),-D(1),(z/y)**2*(y**3-x**3)/(z**3-x**3)]
    i = D(str(target['inc']))
    sm = D('.9')*(sine(i-3)/sine(i))**2
    sp = D('1.1')*(sine(i+3)/sine(i))**2
    comps = []
    for y in r:
        row = lines[y]
        vals = [D(row[j:j+6]) for j in (39,46,53)]
        comps.append([v*abs(v)/y for v in vals])
    vertex = list(itertools.product((D('.95'),D('1.05')),(D('.45'),D('.55')),(D('.63'),D('.77'))))
    choices = [sorted(set(sum(t*u for t,u in zip(g,v)) for v in vertex)) for g in comps]
    for rr,bb in zip(choices,target['standard']['b_bounds']):
        near(rr[0],bb[0],1e-7,'lower baryon corner')
        near(rr[-1],bb[1],1e-7,'upper baryon corner')
    def T(g):
        return sum(ci*gi for ci,gi in zip(c,g))
    U = max(s*T(b) for b in itertools.product(*choices) for s in (sm,sp))
    require(U>0,'winner ceiling must be positive')
    near(U,target['standard']['U'],1e-7,'independent halo ceiling')
    V = [D(lines[y][26:32]) for y in r]
    raw_T = T([z*z/y for z,y in zip(V,r)])
    near(raw_T,score['retrospective_only']['T'],1e-7,'archive T')
    require(raw_T<U and score['retrospective_only']['M']==0,'archive illustration')
    margins = []
    for (ds,a0),entry in zip(BRANCHES,target['standard']['branches']):
        p = D(str(ds))/(1+D(str(ds)))
        a = D(str(a0))*D('1e-10')*D('3.085677581491367e19')/D('1e6')
        W = [[v/(1-(-(v/a)**p).exp()) for v in opts] for opts in choices]
        result,corner = min((s*T(f),[s*y for y in f]) for f in itertools.product(*W) for s in (sm,sp))
        near(entry['lower_T'],result,1e-7,'independent Wave lower bound')
        require(result>U,'failed strict separation')
        # P(t)-U = C-2Bt+At^2 before clipping, stable root C/(B+sqrt(B²-AC)).
        A = sum(ci/y for ci,y in zip(c,r))
        B = sum(abs(ci)*(g/y).sqrt() for ci,g,y in zip(c,corner,r))
        C = result-U
        root = C/(B+(B*B-A*C).sqrt())
        require(0<root<min((y*g).sqrt() for y,g in zip(r,corner)),'invalid quadratic segment')
        near(root,entry['m'],1e-7,'independent branch distance')
        margins.append(root)
    near(min(margins),target['m'],1e-7,'independent margin')
    print(f'PASS independent high-precision {name} U={float(U):.6f}, m={float(min(margins)):.6f}')


def validate_witness(x):
    s = x['stress_witness']
    radii = s['rH']
    if s['nfw']:
        rs,A = s['nfw']['rs_kpc'],s['nfw']['A']
        def mass(y):
            return A*rs**2*(math.log(1+y/rs)-y/(rs+y))
        reconstructed = [mass(y)/y**2 for y in radii]
    else:
        p = s['slopes']
        require(p[0]>=p[1]>=p[2]>=0,'negative or inverted shells')
        edges = [0]+[y**3 for y in radii]
        shells = [z*(b-a) for z,(a,b) in zip(p,itertools.pairwise(edges))]
        reconstructed = [sum(shells[:j+1])/y**2 for j,y in enumerate(radii)]
    for j,(h,y) in enumerate(zip(reconstructed,x['r'])):
        vh = math.sqrt(s['sH']*y*(h+s['bH'][j]))
        vw = math.sqrt(s['sW']*y*wave(s['bW'][j],*x['branch']))
        near(vh,vw,2e-6,'reconstructed equal-speed witness')
    require(not x['design']['intersects_closure'] and x['stress']['intersects_closure'],
            'overlap classification')


def validate_wave3():
    path = ROOT.parent.parent/'wave3_empirical_audit.py'
    if not path.is_file():
        print('INFO standalone dossier. Optional repository parity not available.')
        return
    require(sha256(path.read_bytes()).hexdigest()=='b60038ff0cec5f2ff108c98b8db04420dbc564abde4350482c225fc4a4d343ba',
            'unexpected Wave 3 source')
    ref = runpy.run_path(str(path))['pred_log10_gobs']
    for z in range(-145,-80):
        for ds,a0 in BRANCHES:
            b = 10**(z/10)/SI
            near(math.log10(wave(b,ds,a0)*SI),ref(z/10,ds,a0*1e-10),1e-11,'Wave 3 parity')
    print('PASS parity at 130 fixed accelerations with pinned repository function')


def main():
    require(sys.argv[1:] in ([],['--negative']),'usage: python3 -B verify.py [--negative]')
    saved = json.loads((ROOT/'design.json').read_text())
    archive = json.loads((ROOT/'scores.json').read_text())
    if '--negative' in sys.argv:
        # Inject an incorrect halo ceiling in a copy, leaving files and hashes intact.
        saved['targets'][1]['standard']['U'] += 1
    with localcontext() as ctx:
        ctx.prec = 45
        for j in (1,2):
            independent(saved['targets'][j],archive[j])
    require('--negative' not in sys.argv,'corruption was missed')
    for x in json.loads((ROOT/'overlap.json').read_text()):
        validate_witness(x)
    print('PASS independently reconstructed four equal-speed examples')
    validate_wave3()
    # Negative ceiling with minimum at an interior scale: (2L-t)^2-(L+t)^2.
    near(distance(-3.,(1.,-1.),(2.,1.),(.25,4.)),1.,1e-11,'interior calibration optimum')
    near(distance(0.,(1.,-1.),(11.,5.)),3.,1e-11,'analytic speed distance')
    near(distance(-9.,(1.,-1.),(1.,0.)),3.,1e-11,'clipped positive term')
    for file,fn in [('design',design),('scores',scores),('overlap',extension),
                    ('diagnostics',diagnostics),('gasmap',gas_audit)]:
        fresh = fn()
        require((ROOT/(file+'.json')).read_text()==dump(fresh),'replay differs: '+file)
        if file=='diagnostics':
            for x in fresh:
                d=x['injection']
                for model in ('H','W'):
                    trial = decide(x['name'],d['truth_'+model],d['sigma'],d['delta'])
                    require(trial['reject_halo']==(model=='W') and trial['reject_wave']==(model=='H'),
                            'synthetic decision')
                require(min(d['H_false_power'],d['W_false_power'])>.9 and
                        max(d['H_size'],d['W_size'])<.0125,'injection failure')
        if file=='gasmap':
            require(abs(fresh['fine']['error']-fresh['nominal']['error'])<.001,'gas quadrature')
        print('PASS complete replay ' + file)
    verify_witnesses()
    verify_certificates()
    verify_sweeps()
    print('PASS all checks')


if __name__=='__main__':
    try:
        main()
    except ValueError as exc:
        print('FAIL',exc,file=sys.stderr)
        sys.exit(1)
