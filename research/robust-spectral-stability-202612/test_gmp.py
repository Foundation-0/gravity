"""Cross-check independent GMP proofs and witnesses against the rational replay."""

from fractions import Fraction
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import time
import unittest

HERE = Path(__file__).resolve().parent
SANITIZE = False


def build(directory, sanitize=False):
    exe = Path(directory) / "certify"
    flags = ["-std=c11", "-pedantic", "-Wall", "-Wextra", "-Werror", "-O3"]
    if sanitize:
        flags.extend(["-g", "-fno-omit-frame-pointer", "-fsanitize=address,undefined",
                      "-fno-sanitize-recover=all", "-no-pie"])
    subprocess.run([os.environ.get("CC", "cc"), *flags, HERE / "certify.c",
                    "-lgmp", "-o", exe], check=True)
    return exe


def run(exe, spec, repeats=1):
    args = [exe, spec["model"], str(spec["depth"]), str(repeats)]
    args.extend(q for axis in spec["box"] for q in axis)
    words = subprocess.check_output(args, text=True).split()
    verdict, cells, peak, *point = words
    return verdict, int(cells), int(peak), tuple(map(Fraction, point))


class TestGMP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.exe = build(temp.name, SANITIZE)
        cls.boxes = json.loads((HERE / "boxes.json").read_text())

    def test_crosscheck(self):
        replay = runpy.run_path(str(HERE / "verify.py"))
        certificates = replay["read"]("certificates.json")
        summary = replay["verify"](self.boxes, certificates)
        for name, spec in self.boxes.items():
            with self.subTest(name=name):
                verdict, cells, _, point = run(self.exe, spec)
                self.assertGreaterEqual(cells, 1)
                self.assertNotEqual(verdict, "unknown")
                self.assertEqual(verdict == "stable", set(summary[name]) == {"stable"})
                if verdict == "stable":
                    self.assertFalse(point)
                else:
                    self.assertEqual(len(point), 4)
                    for coordinate, (lo, hi) in zip(point, spec["box"], strict=True):
                        self.assertLessEqual(Fraction(lo), coordinate)
                        self.assertLessEqual(coordinate, Fraction(hi))
                    self.assertEqual(verdict, replay["point_verdict"](spec["model"], point))

    def test_budget_and_reuse(self):
        spec = self.boxes["aest_uv"]
        for depth in (0, 1):
            verdict, _, _, point = run(self.exe, dict(spec, depth=depth))
            self.assertEqual((verdict, point), ("unknown", ()))
        verdict, cells, _, _ = run(self.exe, spec)
        self.assertEqual(verdict, "stable")
        self.assertGreater(cells, 1)
        self.assertEqual(run(self.exe, spec, 7)[:2], (verdict, 7 * cells))

    def test_interior_kinetic_witness(self):
        # An algebraic test of the Wave 11 polynomial. The endpoints and
        # midpoint are positive, but the left child's midpoint is negative.
        spec = {"model": "wave11", "depth": 0,
                "box": [["1", "1"], ["0", "0"], ["1", "1"], ["-1", "5"]]}
        self.assertEqual(run(self.exe, spec)[:2], ("unknown", 1))
        verdict, cells, _, point = run(self.exe, dict(spec, depth=1))
        self.assertEqual((verdict, cells, point[-1]), ("kinetic", 2, Fraction(1, 2)))

    def test_flrw_principal_speed(self):
        # At B=1 the FLRW test includes both limiting principal speeds.
        model = {"model": "flrw", "depth": 0,
                 "box": [["6", "24"], ["-1/2", "0"], ["1", "1"], ["-2", "2"]]}
        self.assertEqual(run(self.exe, model)[0], "stable")
        for lam, expected in [("-3", "gradient"), ("3", "superluminal")]:
            model["box"][-1] = [lam, lam]
            self.assertEqual(run(self.exe, model)[0], expected)

    def test_invalid(self):
        base = ["aest", "6", "1", "3", "5", "-1/2", "0", "1", "1", "1", "1"]
        invalid = [
            (0, "other"), (1, "-1"), (1, "65"), (2, "0"), (3, "0"), (3, "6"),
            (3, "3.0"), (3, "3/0"), (3, "3/-2"), (3, "1/4/2"), (3, "1" * 513),
            (4, ""), (5, "-1"), (6, "NaN"), (7, "0"), (8, "2"),
        ]
        for index, value in invalid:
            with self.subTest(index=index, value=value):
                args = base.copy()
                args[index] = value
                result = subprocess.run([self.exe, *args], capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertNotIn(b"Sanitizer", result.stderr)
        for model, index, value in [
            ("coupled", 5, "-3/4"), ("coupled", 6, "1/8"),
            ("coupled", 9, "-1"), ("wave10", 10, "2"), ("wave10", 7, "1/2"),
            ("wave11", 3, "2"), ("flrw", 5, "-3/4"), ("flrw", 6, "1/2"),
        ]:
            with self.subTest(model=model, index=index):
                args = base.copy()
                args[0], args[index] = model, value
                self.assertEqual(subprocess.run([self.exe, *args]).returncode, 2)


def benchmark(repeats=1000):
    boxes = json.loads((HERE / "boxes.json").read_text())
    peak = cells = 0
    with tempfile.TemporaryDirectory() as directory:
        exe = build(directory)
        start = time.perf_counter_ns()
        for name, spec in boxes.items():
            verdict, count, rss, _ = run(exe, spec, repeats)
            if verdict == "unknown" or count < repeats:
                raise ValueError(f"unresolved benchmark {name}")
            peak = max(peak, rss)
            cells += count
        elapsed = time.perf_counter_ns() - start
    print(f"{len(boxes)} boxes x {repeats}, {cells} cells, {elapsed} ns, "
          f"{cells * 10**9 // elapsed} cells/s, peak {peak} KiB")


if __name__ == "__main__":
    if sys.argv[1:] == ["--benchmark"]:
        benchmark()
    else:
        if "--sanitize" in sys.argv:
            sys.argv.remove("--sanitize")
            SANITIZE = True
        unittest.main()
