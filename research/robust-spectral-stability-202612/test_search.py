"""Unit and algebraic consistency checks for the untrusted exact search."""
from fractions import Fraction as Q
from itertools import product
import json
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
engine = runpy.run_path(str(HERE / "search.py"))
cases = json.loads((HERE / "boxes.json").read_text())


def proof(name):
    return engine["search"](*engine["parse"](cases[name]))


class ExactTests(unittest.TestCase):
    def test_split_and_budget(self):
        model, box, depth = engine["parse"](cases["aest_uv"])
        self.assertEqual(engine["search"](model, box, 0), {"verdict": "unknown"})
        tree = engine["search"](model, box, depth)
        stable = {"verdict": "stable"}
        self.assertEqual(tree, {"axis": 3, "left": {"axis": 3, "left": stable,
                         "right": stable}, "right": stable})

    def test_strict_domain(self):
        _, box, depth = engine["parse"](cases["aest_uv"])
        with self.assertRaises(ValueError):
            engine["search"]("unknown", box, depth)
        with self.assertRaises(ValueError):
            engine["hessian"](1, Q(1), Q(1))
        for axis, endpoints in enumerate([["0", "1"], ["-1", "0"],
                                           ["1", "2"], ["2", "1"]]):
            spec = cases["aest_uv"].copy()
            spec["box"] = spec["box"].copy()
            spec["box"][axis] = endpoints
            with self.assertRaises(ValueError):
                engine["parse"](spec)
        for bad in [True, 17, -1, "1"]:
            with self.assertRaises(ValueError):
                engine["parse"](dict(cases["aest_uv"], depth=bad))
        for bad in [1, True, "2/2", "1.0"]:
            spec = cases["wave10_pressure"].copy()
            spec["box"] = spec["box"][:3] + [[bad, "1"]]
            with self.assertRaises(ValueError):
                engine["parse"](spec)

    def test_inertia_pivot_and_null_block(self):
        inertia = engine["inertia"]
        self.assertEqual(inertia([[Q(0), Q(3)], [Q(3), Q(0)]]), [1, 0, 1])
        self.assertEqual(inertia([[Q(1), Q(1)], [Q(1), Q(1)]]), [1, 1, 0])
        self.assertEqual(inertia([[Q(x) for x in row] for row in
                                 [[0, 1, 2], [1, 0, 3], [2, 3, 0]]]), [1, 0, 2])
        for bad in [[[Q(1)], []], [[True]], [[Q(1), Q(0)], [Q(1), Q(1)]]]:
            with self.assertRaises(ValueError):
                inertia(bad)

    def test_reduced_hessian_at_threshold(self):
        for r, expected in [(7, [2, 0, 1]), (8, [2, 1, 0]), (9, [3, 0, 0])]:
            h = engine["hessian"](Q(r), Q(1), Q(1))
            self.assertEqual(engine["inertia"](h), expected)
        # At r=1 the (p,P) restriction is indefinite, yet P is conserved
        # and H_pp remains strictly positive for the oscillator.
        h = engine["hessian"](Q(1), Q(1), Q(1))
        self.assertEqual(engine["inertia"]([row[1:] for row in h[1:]]), [1, 0, 1])
        self.assertGreater(h[1][1], 0)
        self.assertEqual(engine["witness"]("aest", (Q(1),)*4)["verdict"], "binding")

    def test_minors_and_schur(self):
        for B, lam, r in product([Q(9, 10), Q(1), Q(11, 10)],
                                 [Q(-3, 2), Q(0), Q(1)], [Q(2), Q(8), Q(13)]):
            h = engine["hessian"](r, B, lam)
            b = 2 - B
            fast = r*(2+B*lam) + 4*(1+lam)
            self.assertEqual(h[0][0]*h[1][1]-h[0][1]**2, b*fast/(4*B))
            if fast:
                schur = engine["eliminate"](engine["eliminate"](h, 1), 0)[0][0]
                self.assertEqual(schur, (b*r*lam-4*(1+lam))/(4*r*fast))

    def test_mode_labels(self):
        self.assertEqual(proof("flrw_tracking")["verdict"], "stable")
        self.assertEqual(proof("flrw_gradient")["verdict"], "gradient")
        # At zero principal speed the expanding-branch kinetic and gradient
        # test passes, whereas the vacuum oscillator has a negative mass term.
        point = (Q(6), Q(0), Q(1), Q(-2))
        self.assertIsNone(engine["witness"]("flrw", point))
        self.assertEqual(engine["witness"]("aest", point)["verdict"], "tachyon")
        for label in ["gradient", "tachyon", "superluminal"]:
            self.assertEqual(proof("aest_"+label)["verdict"], label)
        self.assertEqual(proof("aest_schur_zero")["verdict"], "marginal")
        self.assertEqual(proof("aest_roundoff")["verdict"], "binding")
        self.assertEqual(proof("aest_luminal")["verdict"], "stable")
        self.assertEqual(proof("wave10_roundoff")["verdict"], "jeans")
        self.assertEqual(proof("wave10_boundary")["verdict"], "marginal")
        self.assertEqual(proof("wave11_origin")["verdict"], "kinetic")
        self.assertEqual(proof("wave11_crossing")["verdict"], "kinetic")
        self.assertEqual(proof("wave11_branch")["verdict"], "stable")

    def test_baryon_growth_survives_repulsive_dark_response(self):
        g = engine["growth_form"](Q(50), Q(0), Q(1))
        self.assertLess(g[1][1], 0)
        self.assertEqual(engine["inertia"](g), [1, 0, 1])
        self.assertEqual(proof("coupled_uv")["verdict"], "growth")


if __name__ == "__main__":
    unittest.main()
