"""Generate and independently verify the exact certificate on standard output."""

from fractions import Fraction as F
from itertools import permutations
from math import prod
import json
import sys


def require(ok, label):
    if not ok:
        raise ValueError(label)


def pair(x):
    return [x.numerator, x.denominator]


def fluids():
    for m in (2, 3, 4):
        c = (1, 4, 9, 16)[:m]
        for k in (m - 1, m, m + 1):
            yield k, c, c
    yield 3, (1, 2, 7), (3, 1, 2)  # zero first minor
    yield 5, (2, 3, 5, 7), (1, 0, 9, 2)
    yield 2, (1, 3), (0, 0)
    for delta in (-1, 1):
        yield 1, (2, 2**54), (1, 2**53 + delta)


FLUIDS = tuple(fluids())
STEPS = tuple((h, w) for h in (-3, -1, 0, 1, 2) for w in (0, 1, 3, 7))
VIRIAL = tuple((t, u) for t in (0, 1, 7, 29) for u in sorted({-2*t, -t, -3*t-1, 2}))
TRAPS = (-1, 1)


def subsets(m):
    for mask in range(1, 1 << m):
        yield [i for i in range(m) if mask & (1 << i)]


def jeans(k, c, a):
    d = [k*x for x in c]
    minors = []
    for indices in subsets(len(c)):
        p, b = 1, 0
        for i in indices:
            p, b = p*d[i], b*d[i] + p*a[i]
        minors.append(p-b)
    # The full mask comes last. Its determinant is p minus the numerator.
    p = prod(d)
    b = p-minors[-1]
    r = F(b, p)
    return dict(k2=k, c2=list(c), a=list(a), minors=minors,
                threshold=pair(k*r), margin=pair(1-r), witness=pair(r*(1-r)),
                inertia=[len(c)-int(b >= p), int(b == p), int(b > p)])


def maps(h, w):
    z = h*h*w
    return dict(h=h, w=w, verlet=[4-2*z, 4*h, -h*w*(4-z), 4-2*z, 4],
                cayley=[4-z, 4*h, -4*h*w, 4-z, 4+z], euler=1+z,
                shadow=[w*(4-z), 4])


def virial(t, u):
    return dict(t=t, u=u, energy=t+u, acceleration=4*t+2*u)


def round_ratio(n, d):
    q, r = divmod(n, d)
    return q + int(2*r > d or (2*r == d and q % 2 == 1))


def trap(delta):
    # Binary64 spacings below and above 1/2 are 2^-54 and 2^-53.
    scale = 2**54
    half = scale//2
    step = 1 if delta < 0 else 2
    term = round_ratio(half+delta, step)*step
    step = 2 if term < half else 4
    total = round_ratio(half+term, step)*step
    return dict(delta=delta, exact=[-delta, scale], rounded=[scale-total, scale])


def generate():
    return dict(jeans=[jeans(*args) for args in FLUIDS],
                maps=[maps(*args) for args in STEPS],
                virial=[virial(*args) for args in VIRIAL],
                binary64=[trap(delta) for delta in TRAPS])


def determinant(d, a, indices):
    # Leibniz expansion on D - 1 aᵀ. No division or choice of pivot.
    value = 0
    for perm in permutations(indices):
        inv = sum(x > y for i, x in enumerate(perm) for y in perm[i+1:])
        value += (-1)**inv * prod((d[i] if i == j else 0)-a[j]
                                  for i, j in zip(indices, perm))
    return value


def fields(row, names):
    require(type(row) is dict and set(row) == set(names.split()), "fields")
    for value in row.values():
        require(type(value) is int or
                (type(value) is list and all(type(v) is int for v in value)), "type")


def check_jeans(row, args):
    fields(row, "k2 c2 a minors threshold margin witness inertia")
    k, c, a = args
    require([row["k2"], row["c2"], row["a"]] == [k, list(c), list(a)], "medium")
    require(k > 0 and min(c) > 0 and min(a) >= 0, "domain")
    d = [k*x for x in c]
    m = len(c)
    require(len(row["minors"]) == (1 << m)-1, "minor count")
    for minor, ids in zip(row["minors"], subsets(m)):
        partial = sum(F(a[i], d[i]) for i in ids)
        expected = prod(d[i] for i in ids)*(1-partial)
        require(minor == determinant(d, a, ids) == expected,
                "principal determinant")
    r = sum(F(b, x) for b, x in zip(a, d))
    threshold = sum(F(b, x) for b, x in zip(a, c))
    require(row["threshold"] == pair(threshold) and threshold == k*r, "threshold")
    require(row["margin"] == pair(1-r), "margin")
    diag = sum(x*b*F(1, x)**2 for x, b in zip(d, a))
    require(row["witness"] == pair(diag-r*r) == pair(r*(1-r)), "witness")
    sign = row["minors"][-1]
    require(row["inertia"] == [m-int(sign <= 0), int(sign == 0), int(sign < 0)],
            "inertia")
    # Evaluate both triangular completions on x_i = (i+1)u_i.
    t = sum(x*b*i*i for i, (x, b) in enumerate(zip(d, a), 1))
    s = sum(i*b for i, b in enumerate(a, 1))
    for z in (s, -3):
        residual = sum(F(b, x)*(x*i-z)**2 for i, (x, b) in enumerate(zip(d, a), 1))
        require(t-s*s+(z-s)**2 == residual+(1-r)*z*z, "border")


def mm(x, y):
    a, b, c, d = x
    e, f, g, h = y
    return [a*e+b*g, a*f+b*h, c*e+d*g, c*f+d*h]


def check_maps(row, args):
    fields(row, "h w verlet cayley euler shadow")
    h, w = args
    require([row["h"], row["w"]] == [h, w], "oscillator")
    kick = [2, 0, -h*w, 2]
    drift = [1, h, 0, 1]
    require(row["verlet"] == mm(kick, mm(drift, kick)) + [4], "kick drift kick")
    require(row["shadow"] == [4*w-h*h*w*w, 4], "shadow coefficients")
    require(row["cayley"][-1:] == [4+h*h*w], "midpoint denominator")
    for key, (k, b) in (("verlet", row["shadow"]), ("cayley", (w, 1))):
        mat = row[key][:4]
        a, f, c, d = mat
        n = row[key][4]
        require(len(row[key]) == 5 and n > 0, "matrix size")
        if key == "cayley":
            require(mm([2, -h, h*w, 2], mat) == [2*n, h*n, -h*w*n, 2*n], "midpoint")
        tr = [a, c, f, d]
        require(mm(tr, mm([0, 1, -1, 0], mat)) == [0, n*n, -n*n, 0], "canonical")
        require(a*d-f*c == n*n, "area")
        require(mm(tr, mm([k, 0, 0, b], mat)) == [k*n*n, 0, 0, b*n*n], "invariant")
    require(row["euler"] == 1-h*(-h*w) and (row["euler"] > 1) == (h*w != 0), "Euler")


def check_virial(row, args):
    fields(row, "t u energy acceleration")
    t, u = args
    e, i = row["energy"], row["acceleration"]
    require([row["t"], row["u"]] == [t, u] and e == t+u, "total energy")
    require(i == 2*(t+e) == 2*(2*t+u), "moment")
    require((i == 0) == (e == -t), "stationary")
    require(e != 0 or t == 0 or i == 2*t > 0, "zero energy")


def check_trap(row, delta):
    fields(row, "delta exact rounded")
    scale = 2**54
    require(row["delta"] == delta and row["rounded"] == [0, scale], "rounded sign")
    exact = 1-F(1, 2)-F(2**53+delta, scale)
    require(row["exact"] == pair(exact) and exact != 0, "exact sign")
    # Each exact sum lies in the closed rounding cell of the even significand 1.
    require(1-F(1, scale) <= 1-exact <= 1+F(2, scale), "rounding interval")


CHECKS = dict(jeans=(FLUIDS, check_jeans), maps=(STEPS, check_maps),
              virial=(VIRIAL, check_virial), binary64=(TRAPS, check_trap))


def verify(data):
    require(type(data) is dict and data.keys() == CHECKS.keys(), "sections")
    for key, (inputs, check) in CHECKS.items():
        rows = data[key]
        require(type(rows) is list and len(rows) == len(inputs), "coverage")
        for row, args in zip(rows, inputs):
            check(row, args)
    for row, control in zip(data["jeans"][-2:], data["binary64"]):
        require(row["minors"][-1] == -2*control["delta"], "perturbed determinant")
        require(row["margin"] == control["exact"], "control linkage")


def mutations(row):
    for key, value in row.items():
        if type(value) is int:
            yield {**row, key: value+1}
        else:
            for i, x in enumerate(value):
                yield {**row, key: value[:i]+[x+1]+value[i+1:]}
        yield {k: v for k, v in row.items() if k != key}
    yield {**row, "extra": 0}
    yield {**row, next(iter(row)): True}


def challenge(data):
    count = 0
    for key, (inputs, check) in CHECKS.items():
        for row, args in zip(data[key], inputs):
            for bad in mutations(row):
                try:
                    check(bad, args)
                except ValueError:
                    count += 1
                else:
                    raise RuntimeError(f"accepted mutation in {key}: {bad}")
    require(count >= 80, "mutation coverage")
    return count


def encode(data):
    return "{\n" + ",\n".join(
        f'  "{key}":[\n' + ",\n".join("    "+json.dumps(row, separators=(",", ":"))
                                      for row in rows) + "\n  ]"
        for key, rows in data.items()) + "\n}\n"


def main():
    data = generate()
    payload = encode(data)
    decoded = json.loads(payload)
    verify(decoded)
    count = challenge(decoded)
    print(f"{sum(map(len, data.values()))} records, {count}/{count} mutants rejected, "
          "0 false accepts", file=sys.stderr)
    sys.stdout.write(payload)


if __name__ == "__main__":
    main()
