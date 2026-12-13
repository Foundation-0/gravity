"""Regression and falsification checks for the committed summary-data audit."""
import json
import math
import runpy
import unittest
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = runpy.run_path(str(HERE / "empirical.py"))
REPORT = json.loads((HERE / "empirical.json").read_text())


class EmpiricalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rar, cls.groups = AUDIT["inputs"]()

    def test_wave3_chi_square(self):
        expected = json.loads((HERE.parents[1] / AUDIT["R3"]).read_text())["fit_1_sparc_rar_14_bins"]
        fit = REPORT["datasets"]["rar"]["fits"]["wls"]["mls"]
        a = fit["params"]["a0_SI"]
        chi2 = 0
        for r in self.rar:
            gb = 10**r["x"]
            yhat = math.log10(gb / (1 - math.exp(-math.sqrt(gb/a))))
            chi2 += ((yhat - r["y"])/r["sigma"])**2
        self.assertAlmostEqual(chi2, fit["chi2"], places=7)
        self.assertEqual(round(chi2, 3), expected["fixed_ds1_chi2"])
        self.assertEqual(round(a*1e10, 3), expected["fixed_ds1_best_a0_1e10_m_s2"])

    def test_rar_inversion_and_alias(self):
        for model in ("mls", "simple", "superfluid", "standard"):
            for r in self.rar:
                a = AUDIT["inverse_scale"](model, r)
                self.assertAlmostEqual(AUDIT["rar_predict"](model, r["x"], a), r["y"], places=12)
        for fits in REPORT["datasets"]["rar"]["fits"].values():
            self.assertEqual(fits["simple"], fits["superfluid"])

    def test_wave9_force_balance(self):
        # Reconstruct g_bar from the residual excess alone and check the
        # other branch of the force sum without repeating its bisection.
        for sj in (180, 185.59):
            for r in self.groups:
                s = r["sig_kms"]
                result = AUDIT["trapped"](s, sj)
                if s <= sj:
                    self.assertEqual(result, 0)
                    continue
                gt = 2*(1000*s)**2 / (250*3.085677581491367e19)
                g_rar = gt / 10**result
                gb = (gt - g_rar) / ((1 - (sj/s)**2) * 0.895 / 0.105)
                self.assertAlmostEqual(gb / g_rar, 1 - math.exp(-math.sqrt(gb/1.2e-10)), places=11)

    def test_fold_partition(self):
        for rows, n in ((self.rar, 14), (self.groups, 124)):
            seen = []
            for train, test in list(AUDIT["folds"](rows))[1:]:
                train_ids = {rows[i]["group"] for i in train}
                test_ids = {rows[i]["group"] for i in test}
                self.assertEqual(len(test_ids), 1)
                self.assertEqual(len(train_ids), n-1)
                self.assertTrue(train_ids.isdisjoint(test_ids))
                seen.extend(test)
            self.assertEqual(sorted(seen), list(range(len(rows))))

    def test_held_out_response_cannot_affect_fit(self):
        for m in AUDIT["METHODS"]:
            clean = self.rar
            altered = [dict(r, y=r["y"] + 1) if i == 0 else r for i, r in enumerate(clean)]
            for fit in (AUDIT["power"], lambda rows, method: AUDIT["rar_fit"](rows, "mls", method)):
                self.assertEqual(fit(clean, m)["loo"][0], fit(altered, m)["loo"][0])
            # Both measurements of the same object leave the training set.
            group = "NGC5044"
            altered = [dict(r, y=r["y"] + 1) if r["group"] == group else r for r in self.groups]
            curves = dict(AUDIT["group_models"](self.groups))["trapped_dust"]
            loo = AUDIT["profile"](altered, curves, m)["loo"]
            reference = REPORT["datasets"]["groups"]["fits"][m]["trapped_dust"]["loo"]
            for i, r in enumerate(self.groups):
                if r["group"] == group:
                    self.assertEqual(round(loo[i], 9), reference[i])

    def test_vertical_chords(self):
        tied = [r for r in self.groups if r["sig_kms"] == 85]
        self.assertGreater(len(tied), 1)
        with self.assertRaises(ValueError):
            AUDIT["line"](tied, "chords")
        # Removing vertical pairs still gives an order-invariant jet.
        self.assertEqual(AUDIT["line"](self.groups, "chords"), AUDIT["line"](self.groups[::-1], "chords"))

    def test_sharp_sparc_replacement_bounds(self):
        rows = json.loads((HERE / "empirical.json").read_text(), parse_float=Q)["datasets"]["rar"]["rows"]
        expected = {
            14: [("43/65", "43/65"), ("7/11", "132/193"), ("5/8", "61/85"), ("13/22", "16/21")],
            7: [("53/86", "53/86"), ("58/107", "54/85")],
        }
        for n, bounds in expected.items():
            pairs = {(i, j): (rows[i]["y"]-rows[j]["y"])/(rows[i]["x"]-rows[j]["x"])
                     for i, j in combinations(range(n), 2)}
            rank = len(pairs)//2
            for count, (left, right) in enumerate(bounds):
                affected = len(pairs) - math.comb(n-count, 2)
                lower, upper = [], []
                for clean in combinations(range(n), n-count):
                    values = sorted(pairs[key] for key in combinations(clean, 2))
                    lower.append(values[rank-affected])
                    upper.append(values[rank])
                self.assertEqual((min(lower), max(upper)), (Q(left), Q(right)))
            self.assertLessEqual(math.comb(n-len(bounds), 2), rank)

    def test_actual_contamination_rates(self):
        for result in REPORT["stress"].values():
            self.assertEqual([r["pct"] for r in result["rates"]], [0, 5, 10, 15, 25])
            for r in result["rates"]:
                p = Q(str(r["upper_probability"]))
                lo, hi = r["counts"]
                self.assertEqual((lo*(1-p)+hi*p)*100, result["n"]*r["pct"])
                for m in AUDIT["METHODS"]:
                    bounds = [interval[m] for interval in result["extrema_by_count"]]
                    clean = bounds[0][0]

                    def change(index):
                        return max(abs(v-clean) for v in bounds[index])

                    self.assertAlmostEqual((1-p)*change(lo) + p*change(hi),
                                           r["worst_mean_abs_change"][m], places=8)


def nonnegative_cubic(f, lo, hi, depth=0):
    """EXACT-Q independent bound via cubic Bernstein coefficients from four values."""
    left, right = f(lo), f(hi)
    if min(left, right) < 0:
        return False
    u = 27*f((2*lo+hi)/3) - 8*left - right
    v = 27*f((lo+2*hi)/3) - left - 8*right
    if min(2*u-v, 2*v-u) >= 0:
        return True
    if depth >= 64:
        raise ArithmeticError("unresolved shape bound")
    mid = (lo+hi)/2
    return (nonnegative_cubic(f, lo, mid, depth+1)
            and nonnegative_cubic(f, mid, hi, depth+1))


class ShapeTests(unittest.TestCase):
    def test_minimax_bounds(self):
        # No shared search code. Check each rational bound as a polynomial
        # inequality using the source curves and a separate extremum witness.
        directory = HERE.parents[1] / "acceleration-evolution"
        source = json.loads((directory / "evidence.json").read_text(), parse_float=Q)
        spec = json.loads((directory / "results.json").read_text(), parse_float=Q)
        report = json.loads((HERE / "empirical.json").read_text(), parse_float=Q)["evolution"]
        om = spec["parameters"]["omega_m"]
        lo, hi = source["primary_source"]["sample_redshift_limits"]
        for curve in source["published_linear_curves"]:
            models = report["curves"][curve["id"]]["models"]
            for model in spec["models"]:
                lower, upper = map(Q, models[model["label"]]["factor_fourth_bounds"])
                self.assertTrue(1 <= lower <= upper < lower + Q(1, 10**12))

                def density(z):
                    return (1-om + om*(1+z)**3)**int(model["q"])

                def square(z):
                    return (curve["intercept_m_s2"] + z*curve["slope_m_s2_per_redshift"])**2

                floor = min(square(t)/density(t) for t in (lo, hi))
                self.assertTrue(nonnegative_cubic(lambda z: square(z) - floor*density(z), lo, hi))
                self.assertTrue(nonnegative_cubic(lambda z: upper*floor*density(z) - square(z), lo, hi))
                # Endpoints witness equality for the constant. Otherwise
                # find a point above the lower bound by ternary search.
                x, y = lo, hi
                for _ in range(60):
                    u, v = (2*x+y)/3, (x+2*y)/3
                    if square(u)*density(v) < square(v)*density(u):
                        x = u
                    else:
                        y = v
                self.assertGreaterEqual(max(square(z)/density(z) for z in (lo, hi, x, y)), floor*lower)


if __name__ == "__main__":
    unittest.main()
