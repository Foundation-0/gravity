"""EXACT-Q. Produce dyadic partition proofs or rational counterexamples.

The trusted replay program is separate. All arithmetic here uses integers and
Fractions. A witness refutes a universal statement, it need not describe the
rest of its cell.
"""
import argparse
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Interval:
    lo: Q
    hi: Q

    def __post_init__(self):
        if type(self.lo) is not Q or type(self.hi) is not Q or self.lo > self.hi:
            raise ValueError("expected ordered rational endpoints")

    def __add__(self, x):
        return Interval(self.lo + x.lo, self.hi + x.hi)

    def __sub__(self, x):
        return Interval(self.lo - x.hi, self.hi - x.lo)

    def __mul__(self, x):
        corners = (self.lo*x.lo, self.lo*x.hi, self.hi*x.lo, self.hi*x.hi)
        return Interval(min(corners), max(corners))

    def centre(self):
        return (self.lo + self.hi) / 2


ONE, TWO, FOUR = (Interval(Q(i), Q(i)) for i in (1, 2, 4))


def parse(spec):
    if type(spec) is not dict or spec.keys() != {"model", "box", "depth"}:
        raise ValueError("invalid case")
    model, raw, depth = spec["model"], spec["box"], spec["depth"]
    if type(raw) is not list or len(raw) != 4:
        raise ValueError("expected four axes")

    def endpoint(s):
        if type(s) is not str or str(Q(s)) != s:
            raise ValueError("expected a canonical rational string")
        return Q(s)

    def axis(pair):
        if type(pair) is not list or len(pair) != 2:
            raise ValueError("invalid interval")
        return Interval(*(endpoint(s) for s in pair))

    box = tuple(map(axis, raw))
    validate(model, box, depth)
    return model, box, depth


def validate(model, box, depth):
    if type(depth) is not int or not 0 <= depth <= 16:
        raise ValueError("invalid subdivision budget")
    if type(box) is not tuple or len(box) != 4 or any(type(x) is not Interval for x in box):
        raise ValueError("expected four rational intervals")
    k, z, B, lam = box
    if k.lo <= 0 or z.lo <= -1 or B.lo <= 0 or B.hi >= 2:
        raise ValueError("outside scalar parameter domain")
    if model == "coupled":
        if B != ONE or lam.lo < Q(-1, 2) or z.lo < Q(-1, 2) or z.hi > 0:
            raise ValueError("outside reduced growth benchmark")
    elif model == "flrw":
        if z.lo < Q(-1, 2) or z.hi > 0:
            raise ValueError("outside expanding tracking interval")
    elif model == "wave10":
        if B != ONE or lam != ONE:
            raise ValueError("unused axes must equal one")
    elif model == "wave11":
        if k != ONE or B != ONE or z != Interval(Q(0), Q(0)):
            raise ValueError("expected (1,0,1,u) for the homogeneous scalar")
    elif model != "aest":
        raise ValueError("unknown equation")


def uniform(model, box):
    """Sufficient interval tests after clearing strictly positive denominators."""
    k, z, B, lam = box
    if model == "wave10":
        return (185*k.lo)**2 > Q(42903, 20)*(1+z.hi)
    if model == "wave11":
        return 3*(lam * lam).lo > 1
    if model == "coupled":
        return False  # pressureless baryons always give a growth direction
    physical = k * (ONE + z)
    r = physical * physical
    b = TWO - B
    d = TWO + B * lam
    speed_numerator = b * d
    if model == "flrw":
        a_min = 1 / (1 + z.hi)
        first = 8*a_min**3
        second = first * (2*a_min*B.lo*k.lo**2)
        return (first > 0 and second > 0 and speed_numerator.lo >= 0
                and speed_numerator.hi <= 4*B.lo)
    fast = r * d + FOUR * (ONE + lam)
    slow = b * r * lam - FOUR * (ONE + lam)
    return (speed_numerator.lo > 0 and speed_numerator.hi <= 4*B.lo
            and fast.lo > 0 and slow.lo > 0)


def exact(*values):
    if not all(type(x) is Q for x in values):
        raise ValueError("point inputs must be Fractions")


def hessian(r, B, lam):
    """Minkowski Hamiltonian, in the original (chi,p,P) basis."""
    exact(r, B, lam)
    u = (2-B) / B
    v = 1 / (2*B*r)
    return [[2*r*u*(2+B*lam), -u, -u],
            [-u, Q(1, 8)+v, v],
            [-u, v, v-1/(4*r)]]


def eliminate(matrix, pivot):
    indices = [j for j in range(len(matrix)) if j != pivot]
    return [[matrix[i][j] - matrix[i][pivot]*matrix[pivot][j]/matrix[pivot][pivot]
             for j in indices] for i in indices]


def inertia(matrix):
    """Exact symmetric elimination, including a zero-diagonal 2x2 pivot."""
    n = len(matrix)
    if any(len(row) != n or any(type(v) is not Q for v in row) for row in matrix):
        raise ValueError("requires square rational matrix")
    if any(matrix[i][j] != matrix[j][i] for i in range(n) for j in range(i)):
        raise ValueError("requires symmetry")
    pos = neg = 0
    while matrix:
        indices = range(len(matrix))
        pivot = next((i for i in indices if matrix[i][i]), None)
        if pivot is not None:
            pos += matrix[pivot][pivot] > 0
            neg += matrix[pivot][pivot] < 0
            matrix = eliminate(matrix, pivot)
            continue
        pair = next(((i, j) for i in indices for j in range(i) if matrix[i][j]), None)
        if pair is None:
            break
        p, q = pair
        pos += 1
        neg += 1
        others = [i for i in indices if i not in pair]
        matrix = [[matrix[i][j] - (matrix[i][p]*matrix[q][j] +
                                   matrix[i][q]*matrix[p][j])/matrix[p][q]
                   for j in others] for i in others]
    return [pos, len(matrix), neg]


def growth_form(k, z, lam):
    """Symmetric form of twice the source operator in probe1.rhs_red."""
    exact(k, z, lam)
    qi, fb = Q(1, 10000), Q(313, 2000)
    q = qi * (1+z)**3
    rb = (4*qi + 2*qi**2) * fb/(1-fb) * (1+z)**3
    ra = 4*q + 2*q*q
    r = (k*(1+z))**2
    base = 4*(1+q)**2*(1+lam)
    g = (base-lam*r) / (base+(2+lam)*r)
    return [[rb**2, rb*ra], [rb*ra, ra**2*g]]


def witness(model, point):
    exact(*point)
    k, z, B, lam = point

    def report(verdict, **fields):
        return {"verdict": verdict, "point": list(map(str, point)), **fields}

    if model == "wave11":
        return report("kinetic") if 3*lam**2 < 1 else None
    if model == "wave10":
        margin = (185*k)**2 - Q(42903, 20)*(1+z)
        if margin <= 0:
            return report("jeans" if margin < 0 else "marginal")
        return None
    if model == "coupled":
        if inertia(growth_form(k, z, lam)) != [1, 0, 1]:
            raise ArithmeticError("growth determinant sign")
        return report("growth")
    if model == "flrw":
        a = 1 / (1+z)
        kinetic = [[8*a**3, Q(0)], [Q(0), 2*a*B*k**2]]
        if inertia(kinetic) != [2, 0, 0]:
            return report("kinetic")
        speed2 = (2-B)*(2+B*lam)/(4*B)
        if speed2 < 0:
            return report("gradient")
        return report("superluminal") if speed2 > 1 else None

    r = (k*(1+z))**2
    h = hessian(r, B, lam)
    if h[1][1] <= 0:
        return report("kinetic")
    speed2 = h[0][0]/(8*r)
    if speed2 < 0:
        return report("gradient")
    if speed2 > 1:
        return report("superluminal")
    omega2 = h[0][0]*h[1][1] - h[0][1]**2
    if omega2 <= 0:
        return report("tachyon" if omega2 < 0 else "marginal")
    schur = eliminate(eliminate(h, 1), 0)[0][0]
    if schur < 0:
        return report("binding", inertia=inertia(h), schur=str(schur))
    if schur == 0:
        return report("marginal")
    return None


def search(model, box, depth):
    validate(model, box, depth)
    if uniform(model, box):
        return {"verdict": "stable"}
    centre = tuple(x.centre() for x in box)
    failure = witness(model, centre)
    if failure:
        return failure
    for vertex in product(*[(x.lo, x.hi) if x.lo < x.hi else (x.lo,) for x in box]):
        failure = witness(model, vertex)
        if failure:
            return failure
    axis = max(range(len(box)), key=lambda i: box[i].hi - box[i].lo)
    x = box[axis]
    if depth == 0 or x.lo == x.hi:
        return {"verdict": "unknown"}

    def child(interval):
        return search(model, box[:axis] + (interval,) + box[axis+1:], depth-1)

    return {"axis": axis, "left": child(Interval(x.lo, x.centre())),
            "right": child(Interval(x.centre(), x.hi))}


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate key")
    return data


def invalid_number(s):
    raise ValueError(f"expected integer or rational string, received {s}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    cases = json.loads((HERE / "boxes.json").read_text(), object_pairs_hook=unique,
                       parse_float=invalid_number, parse_constant=invalid_number)
    proofs = {name: search(*parse(case)) for name, case in cases.items()}
    text = json.dumps(proofs, indent=2, sort_keys=True) + "\n"
    path = HERE / "certificates.json"
    if args.check:
        if path.read_bytes() != text.encode():
            raise SystemExit("certificate regeneration mismatch")
    else:
        path.write_bytes(text.encode())
    print(f"EXACT-Q search generated {len(proofs)} proof trees")


if __name__ == "__main__":
    main()
