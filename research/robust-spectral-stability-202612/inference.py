"""EMPIRICAL-FIT. Matched, conditional comparisons of frozen out-of-fold predictions."""
import argparse
import hashlib
import json
import random
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb, lcm
from pathlib import Path

HERE = Path(__file__).resolve().parent
DRAWS = 2**14 - 1
SEED = 20261212


def holm(probabilities):
    """Step down, retaining the running maximum even across tied p-values."""
    out = [None] * len(probabilities)
    bound = Q(0)
    for rank, i in enumerate(sorted(range(len(out)), key=probabilities.__getitem__)):
        p = probabilities[i]
        if not Q(0) <= p <= Q(1):
            raise ValueError("invalid probability")
        bound = max(bound, min(Q(1), (len(out) - rank)*p))
        out[i] = bound
    return out


@cache
def bootstrap_ranks(n):
    """Equal-tail percentiles of the lower median of n draws with replacement.

    The event that the resampled order statistic is <= sorted[j-1] is a
    binomial tail with success probability j/n. Work entirely in counts.
    """
    k = (n+1)//2
    ranks = []
    for j in range(1, n+1):
        ways = sum(comb(n, i)*j**i*(n-j)**(n-i) for i in range(k, n+1))
        if 40*ways >= (1 if not ranks else 39)*n**n:
            ranks.append(j-1)
            if len(ranks) == 2:
                break
            if 40*ways >= 39*n**n:
                ranks.append(j-1)
                break
    return ranks


def paired_p(deltas):
    """Two-sided sign permutations on loss sums. Integer sums preserve ties."""
    n = len(deltas)
    denominator = lcm(*(x.denominator for x in deltas))
    units = [int(x*denominator) for x in deltas]
    total = sum(units)
    if total == 0:
        return Q(1)
    # Table of every subset sum for each byte. Bit i swaps predictions of
    # the entire i-th holdout group. Reuse masks across methods and pairs.
    tables = []
    for start in range(0, n, 8):
        sums = [0]
        for value in units[start:start+8]:
            sums += [v+value for v in sums]
        tables.append(sums)
    rng = random.Random(SEED)
    masks = (range(1, 1 << n) if n <= 14
             else (rng.getrandbits(n) for _ in range(DRAWS)))
    exceed = 1  # identity
    trials = 1
    for mask in masks:
        swapped = 0
        for table in tables:
            swapped += table[mask & 255]
            mask >>= 8
        exceed += abs(total-2*swapped) >= abs(total)
        trials += 1
    return Q(exceed, trials)


def group_sum(labels, values):
    sums = {}
    for label, v in zip(labels, values, strict=True):
        sums[label] = sums.get(label, Q(0)) + v
    return list(sums.values())


def source_blocks(rows):
    """Keep an object shared by catalogues in the same sign block."""
    parent = {r["source"]: r["source"] for r in rows}
    seen = {}
    for row in rows:
        source = row["source"]
        previous = seen.setdefault(row["group"], source)
        a, b = parent[source], parent[previous]
        parent = {s: a if name == b else name for s, name in parent.items()}
    return [parent[r["source"]] for r in rows]


def envelope(y, sigma, a, b):
    """Sharp attainable range of one matched absolute-loss difference."""
    if sigma <= 0:
        raise ValueError("non-positive scale")
    left, right = y-sigma, y+sigma
    # Difference of absolute values is monotone between and flat outside a,b.
    edge = [abs(t-a) - abs(t-b) for t in (left, right)]
    return min(edge), max(edge)


def compare(rows, pred_a, pred_b):
    n = len(rows)
    lo = hi = radius = joint = Q(0)
    delta = []
    for row, a, b in zip(rows, pred_a, pred_b, strict=True):
        y, s = row["y"], row["sigma"]
        low, high = envelope(y, s, a, b)
        lo += low
        hi += high
        radius = max(radius, abs(a-b)/(2*s))
        joint = max(joint, abs(y-a)/s, abs(y-b)/s)
        delta.append(abs(y-a)-abs(y-b))
    groups = [r["group"] for r in rows]
    sums = group_sum(groups, delta)
    sizes = group_sum(groups, [1]*n)
    means = sorted(v/count for v, count in zip(sums, sizes))
    sources = group_sum(source_blocks(rows), delta)
    return dict(delta_mae=sum(delta)/n, p=paired_p(sums),
                source_swap_p=paired_p(sources), groups=len(sums), blocks=len(sources),
                bootstrap_lower_median=[means[i] for i in bootstrap_ranks(len(means))],
                mae_range=[lo/n, hi/n], overlap_radius=radius, joint_radius=joint)


def replacement_bounds(rows):
    """EXACT-Q finite-sample slope enclosures for arbitrary two-axis errors.

    At most J chord positions involve a replaced row. At most J original
    slopes disappear and at most J are inserted, even if vertical ties change.
    """
    n = len(rows)
    slopes = sorted((b["y"]-a["y"])/(b["x"]-a["x"])
                    for a, b in combinations(rows, 2) if b["x"] != a["x"])
    m = len(slopes)
    bounds = []
    for count in range(n+1):
        affected = comb(n, 2) - comb(n-count, 2)
        left = (m-1)//2 - affected
        if left < 0:
            break
        bounds.append([slopes[left], slopes[m-1-left]])
    return dict(rows=n, nonvertical=m, by_replacements=bounds)


def analyse(blob):
    data = json.loads(blob, parse_float=Q, parse_int=Q)["datasets"]
    tests = []
    for dataset, entry in sorted(data.items()):
        for method, fits in sorted(entry["fits"].items()):
            for a, b in combinations(sorted(fits), 2):
                result = compare(entry["rows"], fits[a]["loo"], fits[b]["loo"])
                tests.append(dict(sample=dataset, estimator=method, pair=[a, b], **result))
    for t, p in zip(tests, holm([t["p"] for t in tests]), strict=True):
        t["holm"] = p
        t["winner"] = t["pair"][int(t["delta_mae"] > 0)] if p < Q(1, 20) else None
    bounds = {sample: replacement_bounds(entry["rows"]) for sample, entry in data.items()}
    bounds["rar_low"] = replacement_bounds(
        [r for r in data["rar"]["rows"] if r["x"] <= -Q(52, 5)])
    return dict(slope_bounds=bounds, status="EMPIRICAL-FIT", empirical_sha256=hashlib.sha256(blob).hexdigest(),
                B=DRAWS, seed=SEED, m=len(tests), comparisons=tests)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = analyse((HERE / "empirical.json").read_bytes())
    payload = json.dumps(result, default=str, sort_keys=True, indent=2) + "\n"
    path = HERE / "comparisons.json"
    if args.check:
        if payload.encode() != path.read_bytes():
            raise SystemExit("stale paired comparisons")
    else:
        path.write_text(payload)
    print("Holm rejections", sum(t["winner"] is not None for t in result["comparisons"]),
          "of", result["m"])


if __name__ == "__main__":
    main()
