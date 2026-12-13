"""Corrupt evidence deliberately and check independent replay fails closed."""
import ast
import json
from fractions import Fraction as Q
from pathlib import Path
import runpy
import unittest

HERE = Path(__file__).resolve().parent
checker = runpy.run_path(str(HERE / "verify.py"))
read = checker["read"]
cases = read("boxes.json")


class ReplayTests(unittest.TestCase):
    def test_committed_reductions(self):
        source = HERE.parent / "aest-response-gate-20261112/results.json"
        response = json.loads(source.read_text(), parse_float=Q)
        for row in response["minkowski"]:
            k = row["k_over_Q0"]
            h = checker["hessian"]((k, Q(0), Q(1), Q(1)))
            fast = checker["det"]([r[:2] for r in h[:2]])
            self.assertEqual(h[0][0], 6*k*k)
            self.assertEqual(fast, (3*k*k+8)/4)
            self.assertLess(abs(fast-row["omega_over_Q0"]**2), Q(1, 10**12))
            self.assertEqual(checker["det"](h), (k*k-8)/(16*k*k))
            self.assertEqual(checker["det"](h) > 0, row["positive_hessian"])

        # The tabulated G_AA diagnostic fixes Q=1. The evolving rhs_red
        # uses Q=1+q instead. At Q=1 the diagnostic equals -4r times the
        # vacuum Schur complement, including on the near-zero row.
        path = HERE.parents[1] / "studies/expedition-aest-helmholtz-probes/probe1_aest_results.json"
        results = json.loads(path.read_text(), parse_float=Q)
        for row in results["coupled_baryon_aest_6state_verification"]:
            k = row["k_over_Q0"]
            h = checker["hessian"]((k, Q(0), Q(1), row["lam_s"]))
            ratio = -4*k*k*checker["schur"](h)
            self.assertLess(abs(ratio-row["G_AA_at_a1"]), Q(1, 10**14))

        path = HERE.parents[1] / "results/wave10_covariant_jeans_certificates.json"
        wave = json.loads(path.read_text(), parse_float=Q)["claim_c25_linear_sound_speed_nogo"]
        self.assertEqual(wave["target_halo_dispersion_kms"], 185)
        for k in read("curves.json")["wave10"][0]["k"]:
            self.assertEqual(round(Q(k), 4), wave["homogeneous_z0_comoving_kJ_Mpc_inv"])

    def test_partitions(self):
        proofs = read("certificates.json")
        result = checker["verify"](cases, proofs)
        self.assertEqual(len(result), 22)
        self.assertEqual(sum(len(x) for x in result.values()), 24)
        self.assertEqual(result["aest_uv"], ["stable"]*3)
        del proofs["aest_uv"]["left"]["right"]
        with self.assertRaises(ValueError):
            checker["verify"](cases, proofs)
        for axis in [False, 4, -1, "3"]:
            bad = dict(read("certificates.json")["aest_uv"], axis=axis)
            with self.assertRaises(ValueError):
                checker["verify"](cases, dict(proofs, aest_uv=bad))

    def test_witness_tampering(self):
        proofs = read("certificates.json")
        proof = proofs["aest_crossing"]
        for change in [dict(schur="0"), dict(inertia=[2, False, 1]),
                       dict(inertia=[3, 0, 0]), dict(point=["1", "0", "1", "1"]),
                       dict(point=["4", "0", "1", "1"]), dict(point=[2, "0", "1", "1"]),
                       dict(point=["2.0", "0", "1", "1"]), dict(verdict="unknown")]:
            with self.assertRaises(ValueError):
                checker["verify"](cases, dict(proofs, aest_crossing=dict(proof, **change)))
        with self.assertRaises(ValueError):
            checker["verify"](cases, dict(proofs, extra=proof))
        with self.assertRaises(ValueError):
            checker["unique"]([("verdict", "binding"), ("verdict", "stable")])

    def test_false_stable_and_unknown(self):
        proofs = read("certificates.json")
        for name, proof in proofs.items():
            if "point" in proof:
                with self.subTest(name=name), self.assertRaises(ValueError):
                    checker["verify"]({name: cases[name]}, {name: {"verdict": "stable"}})
        with self.assertRaises(ValueError):
            checker["verify"](cases, dict(proofs, aest_uv={"verdict": "unknown"}))
        with self.assertRaises(ValueError):
            checker["point_verdict"]("aest", [Q(4), Q(0), Q(1), 1.0])

    def test_curve_signs(self):
        checker["verify_curves"](read("curves.json"))
        for name in ("dark", "vacuum", "wave10"):
            damaged = read("curves.json")
            damaged[name][0]["k"] = ["1", str(1+Q(1, 2**48))]
            with self.assertRaises(ValueError):
                checker["verify_curves"](damaged)

    def test_exact_code(self):
        for name in ("search", "verify", "curves"):
            tree = ast.parse((HERE / (name+".py")).read_text())
            for node in ast.walk(tree):
                self.assertNotIsInstance(node, ast.Assert)
                if isinstance(node, ast.Constant):
                    self.assertNotIsInstance(node.value, float)
                if isinstance(node, ast.Name):
                    self.assertNotEqual(node.id, "float")
                if name == "verify" and isinstance(node, ast.ImportFrom):
                    self.assertIn(node.module, {"fractions", "itertools", "pathlib"})
                if name == "verify" and isinstance(node, ast.Import):
                    self.assertEqual([a.name for a in node.names], ["json"])

    def test_grids(self):
        grid = read("grids.json")
        for key in ("aest_roundoff", "aest_superluminal", "wave10_roundoff"):
            self.assertEqual(grid[key]["endpoints"], [0]*3)
        self.assertEqual(grid["aest_thin"]["centres"], [0]*3)
        self.assertEqual(grid["aest_thin"]["endpoints"], [1]*3)
        self.assertEqual(grid["coupled_uv"]["endpoints"], [n*n for n in [16, 32, 64]])


if __name__ == "__main__":
    unittest.main()
