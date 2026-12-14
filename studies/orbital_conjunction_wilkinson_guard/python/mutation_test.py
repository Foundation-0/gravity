"""
18-mutant source-level mutation testing harness (9 C11 + 9 Python mutants).
Verifies that every critical algebraic, equivariance, Wilkinson-tube, Bareiss,
Sturm, statistical, and Kill-Gate invariant is caught by the verification suite.

Dependencies: Python standard library only (zero third-party packages, zero bare asserts).
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple


@dataclass(frozen=True)
class MutantSpec:
    mutant_id: str
    lang: str  # "c11" or "python"
    rel_file: str
    target: str
    replacement: str
    full_mode: bool = False


MUTANTS: Tuple[MutantSpec, ...] = (
    # ================= 9 C11 Source Mutants =================
    MutantSpec(
        mutant_id="C01_mahalanobis_strict_ineq",
        lang="c11",
        rel_file="exact_bigint.h",
        target="res.verdict = (cmp >= 0) ? 1 : 0;",
        replacement="res.verdict = (cmp > 0) ? 1 : 0;",
    ),
    MutantSpec(
        mutant_id="C02_dyadic_shift_zeroed",
        lang="c11",
        rel_file="exact_bigint.h",
        target="    return -half;\n}",
        replacement="    (void)half;\n    return 0;\n}",
    ),
    MutantSpec(
        mutant_id="C03_bareiss3_b11_sign_flip",
        lang="c11",
        rel_file="exact_bigint.h",
        target="    bi_sub(&B11, &p1, &p2);",
        replacement="    bi_add(&B11, &p1, &p2);",
    ),
    MutantSpec(
        mutant_id="C04_sturm_root_threshold",
        lang="c11",
        rel_file="exact_bigint.h",
        target="    res.verdict = (n_roots == 2) ? 0 : 1;",
        replacement="    res.verdict = (n_roots >= 1) ? 0 : 1;",
    ),
    MutantSpec(
        mutant_id="C05_dekker_det2x2_sign_flip",
        lang="c11",
        rel_file="orbital_guard.h",
        target="    return dd_sub(p1, p2);\n}",
        replacement="    return dd_add(p1, p2);\n}",
    ),
    MutantSpec(
        mutant_id="C06_tier1_wilkinson_tube_disabled",
        lang="c11",
        rel_file="orbital_guard.h",
        target="    const double EPS_M1   = 7.105427357601002e-15;   /* 2^-47 */",
        replacement="    const double EPS_M1   = 0.0;                     /* MUTANT */",
    ),
    MutantSpec(
        mutant_id="C07_tier2_wilkinson_tube_bypass",
        lang="c11",
        rel_file="orbital_guard.h",
        target="            const double EPS_M2   = 2.019483917365790e-28; /* 2^-92 */",
        replacement="            const double EPS_M2   = -1.0;                  /* MUTANT */",
    ),
    MutantSpec(
        mutant_id="C08_s3_sort_symmetry_broken",
        lang="c11",
        rel_file="orbital_guard.h",
        target="    if (dd_gt(*a, *b)) { t = *a; *a = *b; *b = t; }\n    if (dd_gt(*b, *c)) { t = *b; *b = *c; *c = t; }\n    if (dd_gt(*a, *b)) { t = *a; *a = *b; *b = t; }",
        replacement="    (void)t; (void)a; (void)b; (void)c;",
    ),
    MutantSpec(
        mutant_id="C09_3d_dual_mabs_guard_disabled",
        lang="c11",
        rel_file="orbital_guard.h",
        target="                const double EPS_DUAL_P = 2.2737367544323206e-13; /* 2^-42 */",
        replacement="                const double EPS_DUAL_P = 0.0;                    /* MUTANT */",
    ),
    # ================= 9 Python Source Mutants =================
    MutantSpec(
        mutant_id="P01_py_mahalanobis_strict_ineq",
        lang="python",
        rel_file="exact_oracle.py",
        target="    return 1 if ft * det - q >= 0 else 0",
        replacement="    return 1 if ft * det - q > 0 else 0",
    ),
    MutantSpec(
        mutant_id="P02_py_mahalanobis_cross_term",
        lang="python",
        rel_file="exact_oracle.py",
        target="    q = fc * fx * fx - 2 * fb * fx * fy + fa * fy * fy",
        replacement="    q = fc * fx * fx + 2 * fb * fx * fy + fa * fy * fy",
    ),
    MutantSpec(
        mutant_id="P03_py_sturm_root_threshold",
        lang="python",
        rel_file="exact_oracle.py",
        target="    return 0 if roots_in_01 == 2 else 1",
        replacement="    return 0 if roots_in_01 >= 1 else 1",
    ),
    MutantSpec(
        mutant_id="P04_py_sturm_rem_sign_flip",
        lang="python",
        rel_file="exact_oracle.py",
        target="        chain.append(_poly_scale(r_rem, Fraction(-1)))",
        replacement="        chain.append(_poly_scale(r_rem, Fraction(1)))",
    ),
    MutantSpec(
        mutant_id="P05_py_dyadic_shift_zeroed",
        lang="python",
        rel_file="exact_oracle.py",
        target="    return -(floor_log2 // 2)",
        replacement="    return 0",
    ),
    MutantSpec(
        mutant_id="P06_py_m5_tier1_guard_disabled",
        lang="python",
        rel_file="exact_oracle.py",
        target="    EPS_M1 = math.ldexp(1.0, -47)",
        replacement="    EPS_M1 = 0.0",
    ),
    MutantSpec(
        mutant_id="P07_py_veltkamp_residual_dropped",
        lang="python",
        rel_file="exact_oracle.py",
        target="    e = ((a_hi * b_hi - p) + a_hi * b_lo + a_lo * b_hi) + a_lo * b_lo\n    return p, e",
        replacement="    return p, 0.0",
    ),
    MutantSpec(
        mutant_id="P08_py_mcnemar_nullified",
        lang="python",
        rel_file="exact_oracle.py",
        target="    log10_p = (1.0 + math.log2(num) - n) * math.log10(2.0)\n    return min(0.0, log10_p)",
        replacement="    return 0.0",
    ),
    MutantSpec(
        mutant_id="P09_py_kg3_overhead_gate_tripped",
        lang="python",
        rel_file="run_study.py",
        target='            float(perf["null_m5_overhead_vs_m1"]) < 2.0',
        replacement='            float(perf["null_m5_overhead_vs_m1"]) < 0.05',
        full_mode=True,
    ),
)


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def _apply_unique_patch(path: Path, target: str, replacement: str) -> None:
    src = path.read_text(encoding="utf-8")
    cnt = src.count(target)
    _require(cnt == 1, f"mutant patch target in {path.name} matched {cnt} times (expected 1)")
    path.write_text(src.replace(target, replacement, 1), encoding="utf-8")


def run_mutations(
    study_dir: Path,
    baseline_c11_bin: Path,
    baseline_parity_path: Path,
    workdir: Path | None,
) -> Dict[str, Any]:
    baseline_parity = baseline_parity_path.read_text(encoding="utf-8")
    src_dir = study_dir / "src"
    py_dir = study_dir / "python"
    run_study_py = py_dir / "run_study.py"

    created_tmp = False
    if workdir is None:
        base_tmp = Path(tempfile.mkdtemp(prefix="orbital_mut_"))
        created_tmp = True
    else:
        workdir.mkdir(parents=True, exist_ok=True)
        base_tmp = workdir / "mut_run"
        if base_tmp.exists():
            shutil.rmtree(base_tmp)
        base_tmp.mkdir(parents=True, exist_ok=True)

    results: List[Dict[str, Any]] = []
    killed_count = 0

    try:
        for spec in MUTANTS:
            m_dir = base_tmp / spec.mutant_id
            m_dir.mkdir(parents=True, exist_ok=True)
            killed = False
            reason = "SURVIVED"

            if spec.lang == "c11":
                m_src = m_dir / "src"
                shutil.copytree(src_dir, m_src)
                _apply_unique_patch(m_src / spec.rel_file, spec.target, spec.replacement)
                m_bin = m_dir / "orbital_bench_mut"
                comp = subprocess.run(
                    [
                        "gcc",
                        "-std=c11",
                        "-O2",
                        "-ffp-contract=off",
                        "-Wall",
                        "-Wextra",
                        "-Werror",
                        str(m_src / "orbital_bench.c"),
                        "-lm",
                        "-o",
                        str(m_bin),
                    ],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    check=False,
                )
                _require(
                    comp.returncode == 0,
                    f"C11 mutant {spec.mutant_id} failed to compile (must be a semantic runtime kill!):\n"
                    f"{comp.stderr.decode('utf-8', errors='replace')}",
                )
                out_p = m_dir / "mut_parity.json"
                cmd = [sys.executable, "-I", "-B", str(run_study_py), "--c11-bin", str(m_bin)]
                if not spec.full_mode:
                    cmd.extend(["--parity-only", "--out-parity", str(out_p)])
                proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
                if proc.returncode != 0:
                    killed = True
                    reason = "RUNTIME_GATE_OR_ORACLE_FAIL"
                elif not spec.full_mode and out_p.read_text(encoding="utf-8") != baseline_parity:
                    killed = True
                    reason = "PARITY_DIGEST_DIFF"
            else:
                m_py = m_dir / "python"
                shutil.copytree(py_dir, m_py)
                _apply_unique_patch(m_py / spec.rel_file, spec.target, spec.replacement)
                out_p = m_dir / "mut_parity.json"
                cmd = [sys.executable, "-I", "-B", str(m_py / "run_study.py"), "--c11-bin", str(baseline_c11_bin)]
                if not spec.full_mode:
                    cmd.extend(["--parity-only", "--out-parity", str(out_p)])
                proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
                if proc.returncode != 0:
                    killed = True
                    reason = "RUNTIME_GATE_OR_ORACLE_FAIL"
                elif not spec.full_mode and out_p.read_text(encoding="utf-8") != baseline_parity:
                    killed = True
                    reason = "PARITY_DIGEST_DIFF"

            if killed:
                killed_count += 1
            results.append(
                {
                    "mutant_id": spec.mutant_id,
                    "lang": spec.lang,
                    "file": spec.rel_file,
                    "killed": killed,
                    "kill_reason": reason,
                }
            )
            shutil.rmtree(m_dir, ignore_errors=True)
    finally:
        if created_tmp:
            shutil.rmtree(base_tmp, ignore_errors=True)
        else:
            shutil.rmtree(base_tmp, ignore_errors=True)

    summary = {
        "total_mutants": len(MUTANTS),
        "killed": killed_count,
        "survived": len(MUTANTS) - killed_count,
        "kill_rate": round(killed_count / len(MUTANTS), 4),
        "all_killed": killed_count == len(MUTANTS),
        "mutants": results,
    }
    _require(summary["all_killed"], f"Mutation suite incomplete: {killed_count}/{len(MUTANTS)} killed -> {summary}")
    return summary


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="18-mutant source mutation tester (9 C11 + 9 Python).")
    parser.add_argument("--c11-bin", required=True, help="Baseline compiled orbital_bench binary.")
    parser.add_argument("--baseline-parity", required=True, help="Baseline parity_digest.json path.")
    parser.add_argument("--workdir", default="", help="Optional scratch directory for mutant builds.")
    parser.add_argument("--out", default="", help="Optional path to write mutation summary JSON.")
    args = parser.parse_args(argv)

    study_dir = Path(__file__).resolve().parent.parent
    wd = Path(args.workdir) if args.workdir else None
    summary = run_mutations(study_dir, Path(args.c11_bin), Path(args.baseline_parity), wd)
    payload = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.out:
        Path(args.out).write_text(payload, encoding="utf-8")
    sys.stdout.write(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
