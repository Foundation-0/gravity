"""Binary64 grid diagnostics. Nothing in this file can authorise a proof."""
import argparse
from fractions import Fraction
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def linspace(interval, n, centres):
    a, b = interval
    if centres:
        return [a + (b-a)*((i+0.5)/n) for i in range(n)]
    return [a] + [a + (b-a)*(i/(n-1)) for i in range(1, n-1)] + [b]


def passes(model, k, z, B, lam, eigen):
    r = k*k*(1+z)*(1+z)
    if model == "wave10":
        return k*k*185**2 - 15000*0.14301*(1+z) > 0
    if model == "coupled":
        q0, fb = 1e-4, 0.1565
        q = q0*(1+z)**3
        ra = 4*q+2*q*q
        rb = (4*q0+2*q0*q0)*fb/(1-fb)*(1+z)**3
        base = 4*(1+q)**2*(1+lam)
        g = (base-lam*r)/(base+(2+lam)*r)
        # Real eigenvalues of the symmetrised source. Positive implies growth.
        a, b, d = rb*rb/2, rb*ra/2, ra*ra*g/2
        if eigen:
            return eigen([[a, b], [b, d]])[-1] <= 0
        return a+d+((a-d)**2+4*b*b)**0.5 <= 0
    b = 2-B
    speed2 = b*(2+B*lam)/(4*B)
    if not 0 <= speed2 <= 1:
        return False
    if model == "flrw":
        return 8/(1+z)**3 > 0 and 2*B*k*k/(1+z) > 0
    if model != "aest":
        raise ValueError(model)
    if eigen:
        u = 1/(2*B*r)
        return eigen([[2*r*b*(2+B*lam)/B, -b/B, -b/B],
                      [-b/B, 0.125+u, u],
                      [-b/B, u, u-1/(4*r)]])[0] > 0
    return (speed2 > 0 and r*(2+B*lam)+4*(1+lam) > 0
            and b*lam*r-4*(1+lam) > 0)


def sweep(spec, n, centres, eigen=None):
    k, z, B, lam = [[float(Fraction(x)) for x in axis] for axis in spec["box"]]
    # Fix couplings at the centre of their intervals for both grids.
    return sum(not passes(spec["model"], x, y, sum(B)/2, sum(lam)/2, eigen)
               for x in linspace(k, n, centres) for y in linspace(z, n, centres))


def benchmark(eigen=None):
    boxes = json.loads((HERE / "boxes.json").read_text())
    return {name: {layout: [sweep(spec, n, layout == "centres", eigen)
                            for n in (16, 32, 64)]
                   for layout in ("endpoints", "centres")}
            for name, spec in boxes.items()
            if all(a != b for a, b in spec["box"][:2])}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--eigen", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.eigen:
        from numpy.linalg import eigvalsh
        print(json.dumps(benchmark(eigvalsh), indent=2))
    else:
        payload = json.dumps(benchmark(), indent=2) + "\n"
        path = HERE / "grids.json"
        if args.check:
            if payload.encode() != path.read_bytes():
                raise SystemExit("binary64 counts differ from reference")
        else:
            path.write_text(payload)
