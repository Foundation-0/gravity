"""EXACT-Q proof replay. Reads only JSON. No dependency on either solver."""
import json
from fractions import Fraction as Q
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rational(value):
    require(type(value) is str, "expected rational string")
    q = Q(value)
    require(str(q) == value, "expected canonical rational")
    return q


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "duplicate key")
    return dict(pairs)


def reject(number):
    raise ValueError(f"non-integer JSON number {number}")


def read(name):
    return json.loads((HERE / name).read_text(), parse_float=reject,
                      parse_constant=reject, object_pairs_hook=unique)


def domain(model, point):
    require(len(point) == 4 and all(type(x) is Q for x in point), "bad point")
    k, z, B, lam = point
    require(k > 0 and z > -1 and 0 < B < 2, "outside scalar domain")
    if model == "coupled":
        require(B == 1 and lam >= -Q(1, 2) and -Q(1, 2) <= z <= 0,
                "outside cold baryon benchmark")
    elif model == "flrw":
        require(-Q(1, 2) <= z <= 0, "outside expanding branch")
    elif model == "wave11":
        require(k == B == 1 and z == 0, "unexpected kinetic control axes")
    elif model == "wave10":
        require(B == lam == 1, "unexpected couplings")
    else:
        require(model == "aest", "unknown model")


def det(a):
    """Leibniz expansion on matrices of order at most three."""
    n = len(a)
    out = Q(0)
    for p in permutations(range(n)):
        term = Q(1)
        for i, j in enumerate(p):
            term *= a[i][j] * (-1)**sum(t > j for t in p[:i])
        out += term
    return out


def hessian(point):
    """Polarise probe1's Legendre transform in the original canonical basis."""
    k, z, B, lam = point
    r, b = k**2 * (1+z)**2, 2-B

    def energy(chi, p, charge):
        gamma = p/8
        phi = charge/(4*r)
        field = ((p+charge)/(2*r)-b*chi)/B
        lagrangian = 4*gamma**2 + r*(-2*phi**2 + B*field**2 + 2*b*field*chi
                                    - b*(1+lam)*chi**2)
        return p*(gamma+phi) + (p+charge)*(field-phi) - lagrangian

    units = [tuple(Q(int(i == j)) for i in range(3)) for j in range(3)]
    values = [energy(*e) for e in units]
    return [[energy(*(x+y for x, y in zip(e, f))) - values[i] - values[j]
             for j, f in enumerate(units)] for i, e in enumerate(units)]


def schur(h):
    """Eliminate chi then p by congruence, without dividing by a determinant."""
    a, b, c = h[0]
    d = h[1][1] - b*b/a
    e = h[1][2] - b*c/a
    return h[2][2] - c*c/a - e*e/d


def coupled(point):
    k, z, _, lam = point
    q0, fb = Q(1, 10000), Q(313, 2000)
    q = q0*(1 + z)**3
    b = (4*q0 + 2*q0**2)*fb/(1-fb)*(1+z)**3
    a = 4*q + 2*q*q
    r = (k*(1 + z))**2
    screen = 4*(1+q)**2*(1+lam)/(2+lam)
    response = 1 - r*screen/(2*(1+q)**2*(r+screen))
    # Multiply each reduced growth equation by its positive background density.
    return [[b*b/2, b*a/2], [b*a/2, a*a*response/2]]


def point_verdict(model, point):
    domain(model, point)
    k, z, B, lam = point
    if model == "coupled":
        require(det(coupled(point)) < 0, "growth eigenvalues must straddle zero")
        return "growth"
    if model == "wave11":
        curvature = 12*lam**2 - 4
        return "stable" if curvature > 0 else ("kinetic" if curvature < 0 else "marginal")
    if model == "wave10":
        # Omega_m h^2 from the three density terms, in units of 10^-5.
        w = (185*k)**2 - Q(3, 20)*(2237+12000+64)*(1+z)
        return "stable" if w > 0 else ("jeans" if w < 0 else "marginal")
    if model == "flrw":
        a = 1/(1+z)
        velocity = [[8*a**3, Q(0)], [Q(0), 2*a*B*k**2]]
        require(velocity[0][0] > 0 and det(velocity) > 0, "non-positive kinetic form")
    # k_phys^2 coefficient of the canonical fast-pair frequency squared.
    speed2 = (2/B-1)*(2+B*lam)/4
    if speed2 < 0:
        return "gradient"
    if speed2 > 1:
        return "superluminal"
    if model == "flrw":
        return "stable"
    h = hessian(point)
    require(h[1][1] > 0, "non-positive fast momentum coefficient")
    fast = det([row[:2] for row in h[:2]])
    if fast < 0:
        return "tachyon"
    if fast == 0:
        return "marginal"
    full = det(h)
    require(h[0][0] > 0 and full == fast*schur(h), "Schur identity failed")
    if full == 0:
        return "marginal"
    return "stable" if full > 0 else "binding"


def stable_cell(model, bounds):
    """Check the worst corners by monotonicity, independently of interval search."""
    (k, _), (z, z_hi), (B, B_hi), (lam, lam_hi) = bounds
    if model == "flrw":
        # The domain makes both kinetic entries positive. Clear 4B in the
        # speed bounds and bound the remaining product on the full cell.
        products = [x*y for x, y in product(bounds[2], bounds[3])]
        return min(products) >= -2 and (2-B)*(2+max(products)) <= 4*B
    if model == "wave11":
        closest = max(lam, min(lam_hi, Q(0)))
        return point_verdict(model, (k, z, B, closest)) == "stable"
    if model == "wave10":
        return point_verdict(model, (k, z_hi, B, lam)) == "stable"
    if model != "aest" or lam <= 0:
        return False
    # For positive lambda the first two minors are positive. The sign of the
    # determinant is that of (2-B) r - 4 - 4/lambda. The speed squared falls
    # with B (derivative -1/B^2 - lambda/4) and rises with lambda.
    return all(point_verdict(model, p) == "stable"
               for p in [(k, z, B_hi, lam), (k, z, B, lam_hi)])


def replay(model, bounds, node, depth):
    require(type(node) is dict, "bad proof node")
    if "axis" in node:
        require(node.keys() == {"axis", "left", "right"} and depth > 0, "bad split")
        axis = node["axis"]
        require(type(axis) is int and 0 <= axis < 4, "bad axis")
        lo, hi = bounds[axis]
        require(lo < hi, "split of singleton")
        mid = (lo+hi)/2
        leaves = []
        for key, interval in (("left", (lo, mid)), ("right", (mid, hi))):
            child = bounds[:axis] + [interval] + bounds[axis+1:]
            leaves.extend(replay(model, child, node[key], depth-1))
        return leaves
    verdict = node.get("verdict")
    if verdict == "stable":
        require(node.keys() == {"verdict"} and stable_cell(model, bounds),
                "unsupported stable cell")
    else:
        fields = {"verdict", "point"}
        if verdict == "binding":
            fields.update(("inertia", "schur"))
        require(fields == node.keys() and type(node["point"]) is list, "incomplete proof")
        p = tuple(map(rational, node["point"]))
        require(len(p) == 4 and all(lo <= x <= hi for x, (lo, hi) in zip(p, bounds)),
                "point outside certified cell")
        require(verdict == point_verdict(model, p), "wrong witness classification")
        if verdict == "binding":
            inertia = node["inertia"]
            require(inertia == [2, 0, 1] and all(type(x) is int for x in inertia),
                    "incorrect inertia")
            require(rational(node["schur"]) == schur(hessian(p)), "wrong Schur value")
    return [verdict]


def verify(boxes, proofs):
    require(type(boxes) is dict and type(proofs) is dict and boxes and
            boxes.keys() == proofs.keys(), "missing or extraneous case")
    summary = {}
    for name, spec in boxes.items():
        require(spec.keys() == {"model", "box", "depth"}, "invalid specification")
        depth = spec["depth"]
        require(type(depth) is int and 0 <= depth <= 64, "invalid depth")
        box = spec["box"]
        require(type(box) is list and len(box) == 4 and
                all(type(pair) is list and len(pair) == 2 for pair in box), "bad bounds")
        bounds = [tuple(map(rational, pair)) for pair in box]
        require(all(a <= b for a, b in bounds), "inverted bounds")
        for corner in product(*bounds):
            domain(spec["model"], corner)
        summary[name] = replay(spec["model"], bounds, proofs[name], depth)
    return summary


def verify_curves(data):
    require(data.keys() == {"vacuum", "dark", "wave10"}, "unexpected curve set")
    for name, rows in data.items():
        expected = ([Q(0), Q(1), Q(2), Q(3), Q(1100)] if name == "wave10" else
                    [Q(-1, 2), Q(-3, 8), Q(-1, 4), Q(-1, 8), Q(0)])
        require([rational(row["z"]) for row in rows] == expected, "missing curve knot")
        for row, z in zip(rows, expected, strict=True):
            lo, hi = map(rational, row["k"])
            require(0 < lo < hi and hi-lo <= Q(1, 2**48), "invalid bracket")
            if name == "dark":
                # Symmetric growth form's dark diagonal changes sign. Its
                # full determinant remains negative on both sides.
                left, right = (coupled((k, z, Q(1), Q(1))) for k in (lo, hi))
                require(left[1][1] >= 0 >= right[1][1] and det(left) < 0 and det(right) < 0,
                        "incorrect dark self-response bracket")
            else:
                model = "aest" if name == "vacuum" else "wave10"
                first, last = (point_verdict(model, (k, z, Q(1), Q(1))) for k in (lo, hi))
                require(first in {"binding", "jeans", "marginal"} and
                        last in {"stable", "marginal"}, "incorrect threshold bracket")


if __name__ == "__main__":
    verify_curves(read("curves.json"))
    checked = verify(read("boxes.json"), read("certificates.json"))
    for case, labels in checked.items():
        print(case, len(labels), sorted(set(labels)))
