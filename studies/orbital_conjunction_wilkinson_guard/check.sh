#!/usr/bin/env bash
set -euo pipefail

export CUDA_VISIBLE_DEVICES=""
export PYTHONDONTWRITEBYTECODE=1

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

TMPDIR_RUN="$(mktemp -d)"
trap 'rm -rf "$TMPDIR_RUN"' EXIT

echo "[1/6] Compiling ISO C11 binaries (-O2 and ASan+UBSan, -ffp-contract=off, -Werror)..."
gcc -std=c11 -O2 -ffp-contract=off -Wall -Wextra -Werror \
  src/orbital_bench.c -lm -o "$TMPDIR_RUN/orbital_bench_o2"
gcc -std=c11 -O1 -g -ffp-contract=off -fsanitize=address,undefined -fno-omit-frame-pointer \
  -Wall -Wextra -Werror src/orbital_bench.c -lm -o "$TMPDIR_RUN/orbital_bench_asan"

echo "[2/6] Verifying 5-way R4 parity (python3 -I -B, -I -O -B, -I -B -W error, C11 -O2, C11 ASan+UBSan)..."
python3 -I -B python/run_study.py --c11-bin "$TMPDIR_RUN/orbital_bench_o2" \
  --parity-only --out-parity "$TMPDIR_RUN/p_ib.json"
python3 -I -O -B python/run_study.py --c11-bin "$TMPDIR_RUN/orbital_bench_o2" \
  --parity-only --out-parity "$TMPDIR_RUN/p_iob.json"
python3 -I -B -W error python/run_study.py --c11-bin "$TMPDIR_RUN/orbital_bench_o2" \
  --parity-only --out-parity "$TMPDIR_RUN/p_werr.json"
python3 -I -B python/run_study.py --c11-bin "$TMPDIR_RUN/orbital_bench_asan" \
  --parity-only --out-parity "$TMPDIR_RUN/p_asan.json"

diff -u results/parity_digest.json "$TMPDIR_RUN/p_ib.json"
diff -u "$TMPDIR_RUN/p_ib.json" "$TMPDIR_RUN/p_iob.json"
diff -u "$TMPDIR_RUN/p_ib.json" "$TMPDIR_RUN/p_werr.json"
diff -u "$TMPDIR_RUN/p_ib.json" "$TMPDIR_RUN/p_asan.json"
echo "  5-way R4 parity: 100% byte-identical."

echo "[3/6] Running live full study and verifying all deterministic metrics & kill gates..."
python3 -I -B python/run_study.py --c11-bin "$TMPDIR_RUN/orbital_bench_o2" \
  --out-report "$TMPDIR_RUN/live_report.json"

python3 -I -B - "$TMPDIR_RUN/live_report.json" "results/study_report.json" <<'PY'
import json, sys
live = json.loads(open(sys.argv[1], encoding="utf-8").read())
ref = json.loads(open(sys.argv[2], encoding="utf-8").read())
for k in (
    "schema_version",
    "seed",
    "input_sha256",
    "c11_verdict_sha256",
    "py_fraction_truth_sha256",
    "cross_oracle_verification",
    "adversarial_4000_totals",
    "buckets",
    "bareiss3_c1_ric_psd",
    "condition_number_analysis_log10",
    "statistical_tests_exact",
):
    if live[k] != ref[k]:
        raise SystemExit(f"Deterministic study_report mismatch in field {k!r}")
for kg_name, kg_obj in live["kill_gates"].items():
    if not kg_obj.get("pass"):
        raise SystemExit(f"Live kill gate failed: {kg_name} -> {kg_obj}")
print("  Live study report & all 3 kill gates verified.")
PY

echo "[4/6] Running 18-mutant source-level mutation suite (9 C11 + 9 Python)..."
python3 -I -B python/mutation_test.py \
  --c11-bin "$TMPDIR_RUN/orbital_bench_o2" \
  --baseline-parity results/parity_digest.json \
  --workdir "$TMPDIR_RUN/mut" \
  --out "$TMPDIR_RUN/mut_report.json"

python3 -I -B - "$TMPDIR_RUN/mut_report.json" "results/mutation_report.json" <<'PY'
import json, sys
live = json.loads(open(sys.argv[1], encoding="utf-8").read())
ref = json.loads(open(sys.argv[2], encoding="utf-8").read())
if live != ref or not live.get("all_killed") or live.get("killed") != 18:
    raise SystemExit(f"Mutation report mismatch or incomplete: live={live}")
print(f"  Mutation suite: {live['killed']}/{live['total_mutants']} killed (100%).")
PY

echo "[5/6] Running static AST, Lean hygiene, and file-size checks..."
python3 -I -B - <<'PY'
import ast, pathlib, re

root = pathlib.Path(".")
for p in root.rglob("*"):
    if "__pycache__" in p.parts or p.suffix == ".pyc":
        raise SystemExit(f"Unexpected bytecode artifact: {p}")
    if p.is_file():
        sz = p.stat().st_size
        if sz >= 700 * 1024:
            raise SystemExit(f"File exceeds 700 KiB limit: {p} ({sz} bytes)")

for py_file in sorted((root / "python").glob("*.py")):
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    for node in ast.walk(tree):
        if isinstance(node, ast.Assert):
            raise SystemExit(f"Bare assert found in {py_file}:{node.lineno}")

lean_main = (root / "lean" / "OrbitalConjunctionCerts.lean").read_text(encoding="utf-8")
lean_ax = (root / "lean" / "VerifyAxioms.lean").read_text(encoding="utf-8")
for pat_name, pat in (
    ("sorry", r"\bsorry\b"),
    ("axiom", r"(?m)^\s*axiom\b"),
    ("omega", r"\bomega\b"),
    ("native_decide", r"\bnative_decide\b"),
    ("Mathlib", r"\bMathlib\b"),
    ("Classical", r"\bClassical\b"),
):
    if re.search(pat, lean_main):
        raise SystemExit(f"Forbidden token {pat_name!r} in OrbitalConjunctionCerts.lean")

thms = re.findall(r"(?m)^theorem\s+([A-Za-z0-9_]+)\b", lean_main)
if len(thms) < 20:
    raise SystemExit(f"Expected >= 20 public Lean theorems, found {len(thms)}")
for thm in thms:
    if f"#print axioms OrbitalConjunctionCerts.{thm}" not in lean_ax:
        raise SystemExit(f"Theorem {thm} missing from VerifyAxioms.lean")
print(f"  Static hygiene OK: 0 bare asserts, 0 forbidden Lean tokens, {len(thms)} public theorems audited.")
PY

echo "[6/6] Verifying SHA256SUMS integrity..."
sha256sum -c SHA256SUMS --quiet
echo "ALL CHECKS PASSED."
