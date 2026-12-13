"""EXACT-Q dyadic enclosures for three distinct transition curves."""
import argparse
import json
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent


def square(kind, z):
    if kind == "wave10":
        return Q(42903, 20)*(1+z)/185**2
    background = 1 if kind == "vacuum" else 1 + (1+z)**3 / 10000
    return 8*(background/(1+z))**2


def enclose(value):
    unit = 2**48
    a = isqrt(value * unit**2 // 1)
    return [str(Q(a, unit)), str(Q(a+1, unit))]


def curves():
    out = {}
    for kind in ("vacuum", "dark", "wave10"):
        edges = ([Q(i) for i in [0, 1, 2, 3, 1100]] if kind == "wave10"
                 else [Q(i, 8) for i in range(-4, 1)])
        out[kind] = [{"z": str(z), "k": enclose(square(kind, z))} for z in edges]
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = HERE / "curves.json"
    text = json.dumps(curves(), indent=2) + "\n"
    if args.check:
        if path.read_bytes() != text.encode():
            raise SystemExit("stale curve bounds")
    else:
        path.write_text(text)
