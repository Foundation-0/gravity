"""Independent counts, bounds and schema checks for the empirical comparison."""
import json
import runpy
import unittest
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
analysis = runpy.run_path(str(HERE / "inference.py"))
inputs = json.loads((HERE / "empirical.json").read_text(), parse_float=Q)["datasets"]
report = json.loads((HERE / "comparisons.json").read_text())


class ComparisonTests(unittest.TestCase):
    def test_exhaustive_relabelling(self):
        rar = inputs["rar"]
        fits = rar["fits"]["chords"]
        # Enumerate directly, separately from the byte-wise subset-sum loop.
        losses = [abs(row["y"]-a)-abs(row["y"]-b)
                  for row, a, b in zip(rar["rows"], fits["mls"]["loo"],
                                       fits["simple"]["loo"], strict=True)]
        integer = [int(d*10**9) for d in losses]
        threshold = abs(sum(integer))
        count = sum(abs(sum(x*s for x, s in zip(integer, signs))) >= threshold
                    for signs in product((-1, 1), repeat=len(losses)))
        self.assertEqual(analysis["paired_p"](losses), Q(count, 2**14))
        self.assertEqual(analysis["paired_p"]([Q(1)]*17), Q(1, 16384))

    def test_bootstrap_counts(self):
        for n in range(1, 6):
            samples = sorted(sorted(row)[(n-1)//2] for row in product(range(n), repeat=n))
            expected = [samples[(j*len(samples)-1)//40] for j in [1, 39]]
            self.assertEqual(analysis["bootstrap_ranks"](n), expected)

    def test_holm_and_identity(self):
        tests = report["comparisons"]
        self.assertEqual(len(tests), 90)
        self.assertEqual(report["m"], len(tests))
        self.assertGreaterEqual(report["B"], 500)
        bound = Q(0)
        for i, t in enumerate(sorted(tests, key=lambda row: Q(row["p"]))):
            p = Q(t["p"])
            bound = min(1, max(bound, p*(90-i)))
            self.assertEqual(Q(t["holm"]), bound)
            self.assertEqual(t["winner"] is not None, bound < Q(1, 20))
            self.assertLessEqual(Q(t["mae_range"][0]), Q(t["delta_mae"]))
            self.assertGreaterEqual(Q(t["mae_range"][1]), Q(t["delta_mae"]))
            self.assertLessEqual(Q(t["overlap_radius"]), Q(t["joint_radius"]))
            self.assertEqual(t["blocks"], 1 if t["sample"] == "rar" else 4)
            if t["pair"] == ["simple", "superfluid"]:
                self.assertEqual(p, 1)
                self.assertEqual(t["mae_range"], ["0", "0"])
                self.assertEqual(t["overlap_radius"], "0")
        self.assertEqual(analysis["holm"]([Q(3, 100), Q(1, 100), Q(1, 50)]),
                         [Q(1, 25), Q(3, 100), Q(1, 25)])

    def test_interval_attainability(self):
        rows = inputs["rar"]["rows"]
        fits = inputs["rar"]["fits"]["wls"]
        for row, a, b in zip(rows, fits["mls"]["loo"], fits["standard"]["loo"]):
            y, s = row["y"], row["sigma"]
            values = [abs(u-a)-abs(u-b) for u in (a, b, y, y-s, y+s) if abs(y-u) <= s]
            self.assertEqual(analysis["envelope"](y, s, a, b), (min(values), max(values)))
            self.assertEqual(analysis["envelope"](y, s, b, a), (-max(values), -min(values)))

    def test_breakdown(self):
        bounds = report["slope_bounds"]
        for sample, expected in [("rar", 3), ("rar_low", 1), ("groups", 36)]:
            values = bounds[sample]["by_replacements"]
            self.assertEqual(len(values)-1, expected)
            for small, large in zip(values, values[1:]):
                self.assertLessEqual(Q(large[0]), Q(small[0]))
                self.assertGreaterEqual(Q(large[1]), Q(small[1]))


if __name__ == "__main__":
    unittest.main()
