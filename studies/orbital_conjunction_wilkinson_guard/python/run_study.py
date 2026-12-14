"""
Full study driver, independent exact-Fraction cross-verifier, condition-number
analyzer, exact McNemar/Fisher/Holm-Bonferroni statistical engine, and
preregistered Kill-Gate checker for LEO orbital conjunction screening.

Dependencies: Python standard library only (zero third-party packages, zero bare asserts).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

_HERE = str(Path(__file__).resolve().parent)
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from exact_oracle import (
    PERMS6,
    exact_cond2_log10,
    exact_cond3_log10,
    exact_ellipsoid3_fraction,
    exact_mahalanobis2_fraction,
    fisher_exact_two_sided_log10,
    holm_bonferroni_log10,
    mcnemar_exact_log10_p,
    mcnemar_exact_two_sided,
    py_m5_guard_2d,
    unpack_cases_stream,
)

BUCKET_ORDER = (
    "A_leo_bplane_grazing",
    "B_near_collinear_bplane",
    "C_3d_ellipsoid_pencil_s3",
    "D_hbr_mahalanobis_boundary",
    "E_well_conditioned_nulls",
)

BUCKET_KEYS = {"A": BUCKET_ORDER[0], "B": BUCKET_ORDER[1], "C": BUCKET_ORDER[2], "D": BUCKET_ORDER[3], "E": BUCKET_ORDER[4]}

METHOD_KEYS = (
    "M1_naive_f64_cholesky",
    "M2_f64_fma_adjugate",
    "M3_dyadic_congruence_f64",
    "M4_dyadic_equivariant_dekker",
    "M5_adaptive_wilkinson_exact_guard",
)


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise RuntimeError(msg)


def _run_bytes(cmd: Sequence[str]) -> bytes:
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"command failed (rc={proc.returncode}): {' '.join(cmd)}\n{err}")
    return proc.stdout


def _summarize_cond(pairs: Sequence[Tuple[float, float]]) -> Dict[str, float]:
    raw = [p[0] for p in pairs]
    dy = [p[1] for p in pairs]
    drops = [p[0] - p[1] for p in pairs]
    return {
        "n": len(pairs),
        "raw_mean_log10_kappa": round(statistics.mean(raw), 4),
        "raw_median_log10_kappa": round(statistics.median(raw), 4),
        "raw_max_log10_kappa": round(max(raw), 4),
        "dyadic_mean_log10_kappa": round(statistics.mean(dy), 4),
        "dyadic_median_log10_kappa": round(statistics.median(dy), 4),
        "dyadic_max_log10_kappa": round(max(dy), 4),
        "mean_log10_kappa_drop": round(statistics.mean(drops), 4),
        "median_log10_kappa_drop": round(statistics.median(drops), 4),
        "min_log10_kappa_drop": round(min(drops), 4),
        "max_log10_kappa_drop": round(max(drops), 4),
    }


def _permute_3d_case(
    S1: Sequence[Sequence[float]],
    S2: Sequence[Sequence[float]],
    r: Sequence[float],
    perm: Tuple[int, int, int],
) -> Tuple[List[List[float]], List[List[float]], List[float]]:
    S1p = [[S1[perm[i]][perm[j]] for j in range(3)] for i in range(3)]
    S2p = [[S2[perm[i]][perm[j]] for j in range(3)] for i in range(3)]
    rp = [r[perm[i]] for i in range(3)]
    return S1p, S2p, rp


def _format_p_str(p_float: float, log10_p: float) -> str:
    if log10_p >= -1e-12:
        return "1.0"
    if p_float > 0.0 and log10_p > -300.0:
        return f"{p_float:.3e}"
    exp_i = math.floor(log10_p)
    mant = 10.0 ** (log10_p - exp_i)
    return f"{mant:.3f}e{exp_i:+d}"


def run_study(c11_bin: str, parity_only: bool = False) -> Dict[str, Any]:
    c11_args = [c11_bin, "--parity-only"] if parity_only else [c11_bin]
    c11_data = json.loads(_run_bytes(c11_args).decode("utf-8"))

    raw_cases = _run_bytes([c11_bin, "--dump-cases"])
    bA, bB, bC, bD, bE, py_input_sha = unpack_cases_stream(raw_cases, n_bucket=1000)
    _require(
        py_input_sha == c11_data["input_sha256"],
        f"input SHA-256 mismatch: Python={py_input_sha} vs C11={c11_data['input_sha256']}",
    )

    verdict_lines = _run_bytes([c11_bin, "--dump-verdicts"]).decode("utf-8").strip().splitlines()
    _require(len(verdict_lines) == 5000, f"expected 5000 verdict rows, got {len(verdict_lines)}")

    parsed_rows: Dict[str, List[Tuple[int, List[int]]]] = {k: [] for k in BUCKET_KEYS}
    for line in verdict_lines:
        parts = line.split(",")
        _require(len(parts) == 8, f"malformed verdict row: {line}")
        b_ch = parts[0]
        idx = int(parts[1])
        c11_tr = int(parts[2])
        preds = [int(parts[3 + m]) for m in range(5)]
        _require(idx == len(parsed_rows[b_ch]), f"index order mismatch in bucket {b_ch}: {idx}")
        parsed_rows[b_ch].append((c11_tr, preds))

    # 0. Exact boundary & tangency self-tests (double-root touching vs strict separation)
    I3 = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    eps_t = math.ldexp(1.0, -30)
    _require(
        exact_ellipsoid3_fraction(I3, I3, [2.0, 0.0, 0.0]) == 1,
        "3D exact tangency boundary failed (r=(2,0,0) must be ALERT=1)",
    )
    _require(
        exact_ellipsoid3_fraction(I3, I3, [2.0 + eps_t, 0.0, 0.0]) == 0,
        "3D exact separation boundary failed (r=(2+2^-30,0,0) must be CLEAR=0)",
    )
    _require(
        exact_ellipsoid3_fraction(I3, I3, [2.0 - eps_t, 0.0, 0.0]) == 1,
        "3D exact overlap boundary failed (r=(2-2^-30,0,0) must be ALERT=1)",
    )
    _require(
        exact_mahalanobis2_fraction(1.0, 0.0, 1.0, 1.0, 0.0, 1.0) == 1,
        "2D exact boundary failed (d_M^2 == tau^2 must be ALERT=1)",
    )

    # 1. Independent exact Fraction oracle verification across ALL 5,000 encounters
    truth_hash = hashlib.sha256()
    oracle_matches = 0
    py_m5_2d_wrong = 0
    py_m5_2d_fn = 0
    py_m5_2d_swap_breaks = 0
    py_m5_2d_tier_counts = {1: 0, 2: 0, 3: 0}
    py_m5_null_tier1 = 0
    py_m5_null_wrong = 0

    for b_ch, cases_2d in (("A", bA), ("B", bB), ("D", bD), ("E", bE)):
        for idx, (a, b, c, x, y, tau2) in enumerate(cases_2d):
            tr_py = exact_mahalanobis2_fraction(a, b, c, x, y, tau2)
            c11_tr = parsed_rows[b_ch][idx][0]
            _require(
                tr_py == c11_tr and tr_py in (0, 1),
                f"2D exact oracle mismatch at {b_ch}[{idx}]: py={tr_py}, c11={c11_tr}",
            )
            oracle_matches += 1
            truth_hash.update(bytes([tr_py]))

            # Pure-Python M5 Adaptive Wilkinson-Tube Guard + coordinate swap check
            v0, t0 = py_m5_guard_2d(a, b, c, x, y, tau2)
            v1, _ = py_m5_guard_2d(c, b, a, y, x, tau2)
            py_m5_2d_tier_counts[t0] += 1
            if v0 != tr_py:
                py_m5_2d_wrong += 1
                if tr_py == 1:
                    py_m5_2d_fn += 1
            if v0 != v1:
                py_m5_2d_swap_breaks += 1
            if b_ch == "E":
                if t0 == 1:
                    py_m5_null_tier1 += 1
                if v0 != tr_py:
                    py_m5_null_wrong += 1

    # 3D exact symbolic Q[lambda] Sturm oracle across ALL 1,000 Bucket C cases
    # Plus exact S3 6-permutation invariance audit on deterministic 100-case strided subsample
    s3_oracle_checks = 0
    for idx, (S1, S2, r) in enumerate(bC):
        tr_py = exact_ellipsoid3_fraction(S1, S2, r)
        c11_tr = parsed_rows["C"][idx][0]
        _require(
            tr_py == c11_tr and tr_py in (0, 1),
            f"3D exact oracle mismatch at C[{idx}]: py={tr_py}, c11={c11_tr}",
        )
        oracle_matches += 1
        truth_hash.update(bytes([tr_py]))

        if idx % 10 == 0:
            for perm in PERMS6:
                S1p, S2p, rp = _permute_3d_case(S1, S2, r, perm)
                tr_p = exact_ellipsoid3_fraction(S1p, S2p, rp)
                _require(
                    tr_p == tr_py,
                    f"3D exact oracle S3 invariance failed at C[{idx}] perm={perm}",
                )
                s3_oracle_checks += 1

    _require(oracle_matches == 5000, f"expected 5000 oracle matches, got {oracle_matches}")
    _require(py_m5_2d_wrong == 0, f"pure-Python M5 2D had {py_m5_2d_wrong} errors")
    _require(py_m5_2d_swap_breaks == 0, f"pure-Python M5 2D had {py_m5_2d_swap_breaks} swap breaks")
    py_truth_sha = truth_hash.hexdigest()

    # 2. High-precision (80-digit Decimal) condition-number analysis BEFORE & AFTER Dyadic D Sigma D
    cond_A = [exact_cond2_log10(a, b, c) for (a, b, c, _, _, _) in bA]
    cond_B = [exact_cond2_log10(a, b, c) for (a, b, c, _, _, _) in bB]
    cond_C1 = [exact_cond3_log10(S1) for (S1, _, _) in bC[:500]]
    cond_C2 = [exact_cond3_log10(S1) for (S1, _, _) in bC[500:]]
    cond_D = [exact_cond2_log10(a, b, c) for (a, b, c, _, _, _) in bD]
    cond_E = [exact_cond2_log10(a, b, c) for (a, b, c, _, _, _) in bE]

    cond_summary = {
        "A_leo_bplane_grazing": _summarize_cond(cond_A),
        "B_near_collinear_bplane": _summarize_cond(cond_B),
        "C1_3d_leo_ric_anisotropic": _summarize_cond(cond_C1),
        "C2_3d_rotated_eccentric": _summarize_cond(cond_C2),
        "D_hbr_mahalanobis_boundary": _summarize_cond(cond_D),
        "E_well_conditioned_nulls": _summarize_cond(cond_E),
    }

    # 3. Aggregate adversarial (A+B+C+D = 4,000) and per-bucket exact McNemar + Fisher + Holm-Bonferroni
    adv_rows = parsed_rows["A"] + parsed_rows["B"] + parsed_rows["C"] + parsed_rows["D"]
    _require(len(adv_rows) == 4000, "adversarial cohort must have 4000 encounters")

    # Build family of comparisons: overall (M5 vs M1..M4) + per-bucket (M5 vs M1..M4) = 20 hypotheses
    comp_specs: List[Tuple[str, int, List[Tuple[int, List[int]]]]] = []
    for m_idx in range(4):
        comp_specs.append(("ALL_ADV_4000", m_idx, adv_rows))
    for b_ch in ("A", "B", "C", "D"):
        for m_idx in range(4):
            comp_specs.append((BUCKET_KEYS[b_ch], m_idx, parsed_rows[b_ch]))

    raw_stats: List[Dict[str, Any]] = []
    mcnemar_log10s: List[float] = []
    fisher_log10s: List[float] = []

    for scope_name, m_idx, rows in comp_specs:
        n_tot = len(rows)
        # Paired discordant counts:
        # b_disc = M5 correct & Mk wrong; c_disc = M5 wrong & Mk correct
        b_disc = 0
        c_disc = 0
        mk_wrong = 0
        m5_wrong = 0
        mk_fn = 0
        m5_fn = 0
        for truth, preds in rows:
            ok_k = preds[m_idx] == truth
            ok_5 = preds[4] == truth
            if ok_5 and not ok_k:
                b_disc += 1
            elif ok_k and not ok_5:
                c_disc += 1
            if not ok_k:
                mk_wrong += 1
                if truth == 1:
                    mk_fn += 1
            if not ok_5:
                m5_wrong += 1
                if truth == 1:
                    m5_fn += 1

        mc_p = mcnemar_exact_two_sided(b_disc, c_disc)
        mc_lp = mcnemar_exact_log10_p(b_disc, c_disc)
        # 2x2 Fisher table: [[m5_wrong, n_tot - m5_wrong], [mk_wrong, n_tot - mk_wrong]]
        fi_p, fi_lp = fisher_exact_two_sided_log10(m5_wrong, n_tot - m5_wrong, mk_wrong, n_tot - mk_wrong)
        mcnemar_log10s.append(mc_lp)
        fisher_log10s.append(fi_lp)
        raw_stats.append(
            {
                "scope": scope_name,
                "baseline_method": METHOD_KEYS[m_idx],
                "n": n_tot,
                "m5_wrong": m5_wrong,
                "baseline_wrong": mk_wrong,
                "m5_fn_miss": m5_fn,
                "baseline_fn_miss": mk_fn,
                "mcnemar_b_m5_wins": b_disc,
                "mcnemar_c_baseline_wins": c_disc,
                "mcnemar_p_str": _format_p_str(mc_p, mc_lp),
                "mcnemar_log10_p": round(mc_lp, 4),
                "fisher_p_str": _format_p_str(fi_p, fi_lp),
                "fisher_log10_p": round(fi_lp, 4),
            }
        )

    mc_holm = holm_bonferroni_log10(mcnemar_log10s)
    fi_holm = holm_bonferroni_log10(fisher_log10s)
    for idx, entry in enumerate(raw_stats):
        entry["mcnemar_p_holm_str"] = _format_p_str(mc_holm[idx][0], mc_holm[idx][1])
        entry["mcnemar_log10_p_holm"] = round(mc_holm[idx][1], 4)
        entry["fisher_p_holm_str"] = _format_p_str(fi_holm[idx][0], fi_holm[idx][1])
        entry["fisher_log10_p_holm"] = round(fi_holm[idx][1], 4)

    # Aggregate 4,000-encounter summary table across M1..M5
    adv_totals: Dict[str, Dict[str, int]] = {}
    for mk in METHOD_KEYS:
        agg = {
            "total": 0,
            "wrong": 0,
            "fn_miss": 0,
            "fp_alert": 0,
            "breakdowns": 0,
            "chirality_breaks": 0,
            "tier1": 0,
            "tier2": 0,
            "tier3": 0,
            "uncertified": 0,
        }
        for bk in BUCKET_ORDER[:4]:
            st_b = c11_data["buckets"][bk]["methods"][mk]
            for field in agg:
                agg[field] += int(st_b[field])
        adv_totals[mk] = agg

    null_m5 = c11_data["buckets"]["E_well_conditioned_nulls"]["methods"]["M5_adaptive_wilkinson_exact_guard"]
    adv_m5 = adv_totals["M5_adaptive_wilkinson_exact_guard"]
    m5_vs_m1_all = raw_stats[0]
    _require(
        m5_vs_m1_all["scope"] == "ALL_ADV_4000" and m5_vs_m1_all["baseline_method"] == METHOD_KEYS[0],
        "unexpected statistical entry index 0",
    )

    # 4. Preregistered Kill-Gate Evaluation
    kg1_pass = (
        adv_m5["wrong"] == 0
        and adv_m5["fn_miss"] == 0
        and adv_m5["chirality_breaks"] == 0
        and adv_m5["uncertified"] == 0
        and null_m5["wrong"] == 0
        and null_m5["chirality_breaks"] == 0
        and null_m5["uncertified"] == 0
        and m5_vs_m1_all["mcnemar_log10_p_holm"] < -10.0
        and m5_vs_m1_all["fisher_log10_p_holm"] < -10.0
    )

    c1_psd_bits_u = int(c11_data["bareiss3_c1_ric_psd_max_bits_unscaled"])
    c1_psd_bits_d = int(c11_data["bareiss3_c1_ric_psd_max_bits_dyadic"])
    a_bits_u = int(c11_data["buckets"]["A_leo_bplane_grazing"]["bareiss_max_pivot_bits_unscaled"])
    a_bits_d = int(c11_data["buckets"]["A_leo_bplane_grazing"]["bareiss_max_pivot_bits_dyadic"])

    kg2_det_pass = (
        cond_summary["A_leo_bplane_grazing"]["mean_log10_kappa_drop"] >= 6.0
        and cond_summary["C1_3d_leo_ric_anisotropic"]["mean_log10_kappa_drop"] >= 6.0
        and a_bits_d < a_bits_u
        and c1_psd_bits_d < c1_psd_bits_u
    )

    kill_gates: Dict[str, Any] = {
        "KG1_zero_silent_wrong_and_significant": {
            "pass": kg1_pass,
            "m5_adv_wrong": adv_m5["wrong"],
            "m5_adv_fn_miss": adv_m5["fn_miss"],
            "m5_adv_chirality_breaks": adv_m5["chirality_breaks"],
            "m5_null_wrong": null_m5["wrong"],
            "m1_adv_wrong": adv_totals["M1_naive_f64_cholesky"]["wrong"],
            "m1_adv_fn_miss": adv_totals["M1_naive_f64_cholesky"]["fn_miss"],
            "m5_vs_m1_mcnemar_p_holm": m5_vs_m1_all["mcnemar_p_holm_str"],
            "m5_vs_m1_fisher_p_holm": m5_vs_m1_all["fisher_p_holm_str"],
        },
        "KG2_dyadic_kappa_and_bareiss_reduction": {
            "pass": kg2_det_pass,
            "bucket_A_mean_log10_kappa_drop": cond_summary["A_leo_bplane_grazing"]["mean_log10_kappa_drop"],
            "bucket_C1_ric_mean_log10_kappa_drop": cond_summary["C1_3d_leo_ric_anisotropic"]["mean_log10_kappa_drop"],
            "bucket_A_bareiss_max_bits_unscaled": a_bits_u,
            "bucket_A_bareiss_max_bits_dyadic": a_bits_d,
            "bucket_C1_bareiss3_psd_max_bits_unscaled": c1_psd_bits_u,
            "bucket_C1_bareiss3_psd_max_bits_dyadic": c1_psd_bits_d,
        },
    }

    if not parity_only:
        perf = c11_data["performance_c11"]
        kg2_speed_pass = (
            kg2_det_pass
            and float(perf["bareiss2d_A_dyadic_speedup"]) > 1.0
            and float(perf["bareiss3d_C1_psd_dyadic_speedup"]) > 1.0
        )
        kill_gates["KG2_dyadic_kappa_and_bareiss_reduction"]["pass"] = kg2_speed_pass
        kill_gates["KG2_dyadic_kappa_and_bareiss_reduction"]["bareiss2d_A_dyadic_speedup"] = perf["bareiss2d_A_dyadic_speedup"]
        kill_gates["KG2_dyadic_kappa_and_bareiss_reduction"]["bareiss3d_C1_psd_dyadic_speedup"] = perf["bareiss3d_C1_psd_dyadic_speedup"]
        kill_gates["KG2_dyadic_kappa_and_bareiss_reduction"]["bareiss3d_C1_sturm_dyadic_speedup"] = perf["bareiss3d_C1_sturm_dyadic_speedup"]

        kg3_pass = (
            float(perf["null_m5_overhead_vs_m1"]) < 2.0
            and float(perf["null_m5_encounters_per_sec"]) >= 100000.0
            and adv_m5["uncertified"] == 0
            and null_m5["uncertified"] == 0
            and null_m5["tier1"] == 1000
            and null_m5["tier3"] == 0
        )
        kill_gates["KG3_fast_path_throughput_and_certification"] = {
            "pass": kg3_pass,
            "null_m5_overhead_vs_m1": perf["null_m5_overhead_vs_m1"],
            "null_m5_encounters_per_sec": perf["null_m5_encounters_per_sec"],
            "adv2d_m5_encounters_per_sec": perf["adv2d_m5_encounters_per_sec"],
            "null_tier1_count": null_m5["tier1"],
            "null_tier3_escalations": null_m5["tier3"],
            "total_uncertified_exits": adv_m5["uncertified"] + null_m5["uncertified"],
        }

    report: Dict[str, Any] = {
        "schema_version": "orbital_conjunction_wilkinson_guard.v1",
        "seed": c11_data["seed"],
        "input_sha256": py_input_sha,
        "c11_verdict_sha256": c11_data["verdict_sha256"],
        "py_fraction_truth_sha256": py_truth_sha,
        "cross_oracle_verification": {
            "total_encounters_checked": oracle_matches,
            "exact_matches_c11_bigint_vs_py_fraction": oracle_matches,
            "py_3d_s3_permutation_exact_checks": s3_oracle_checks,
            "py_m5_2d_total_checked": 4000,
            "py_m5_2d_wrong": py_m5_2d_wrong,
            "py_m5_2d_fn_miss": py_m5_2d_fn,
            "py_m5_2d_swap_breaks": py_m5_2d_swap_breaks,
            "py_m5_2d_tier_counts": {str(k): v for k, v in py_m5_2d_tier_counts.items()},
            "py_m5_null_tier1": py_m5_null_tier1,
            "py_m5_null_wrong": py_m5_null_wrong,
        },
        "adversarial_4000_totals": adv_totals,
        "buckets": c11_data["buckets"],
        "bareiss3_c1_ric_psd": {
            "max_bits_unscaled": c11_data["bareiss3_c1_ric_psd_max_bits_unscaled"],
            "max_bits_dyadic": c11_data["bareiss3_c1_ric_psd_max_bits_dyadic"],
            "mean_bits_unscaled": c11_data["bareiss3_c1_ric_psd_mean_bits_unscaled"],
            "mean_bits_dyadic": c11_data["bareiss3_c1_ric_psd_mean_bits_dyadic"],
        },
        "condition_number_analysis_log10": cond_summary,
        "statistical_tests_exact": raw_stats,
        "kill_gates": kill_gates,
    }
    if not parity_only:
        report["performance_c11"] = c11_data["performance_c11"]

    for kg_name, kg_obj in kill_gates.items():
        _require(bool(kg_obj["pass"]), f"Kill gate failed: {kg_name} -> {kg_obj}")

    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="LEO Orbital Conjunction Wilkinson-Tube Guard verifier.")
    parser.add_argument("--c11-bin", required=True, help="Path to compiled orbital_bench C11 binary.")
    parser.add_argument("--parity-only", action="store_true", help="Emit deterministic parity-only JSON (no timings).")
    parser.add_argument("--out-report", default="", help="Optional path to write full JSON report.")
    parser.add_argument("--out-parity", default="", help="Optional path to write deterministic parity digest JSON.")
    args = parser.parse_args(argv)

    rep = run_study(args.c11_bin, parity_only=args.parity_only)
    canonical = json.dumps(rep, indent=2, sort_keys=True) + "\n"

    if args.out_report:
        Path(args.out_report).write_text(canonical, encoding="utf-8")
    if args.out_parity:
        parity_payload = {
            "seed": rep["seed"],
            "input_sha256": rep["input_sha256"],
            "c11_verdict_sha256": rep["c11_verdict_sha256"],
            "py_fraction_truth_sha256": rep["py_fraction_truth_sha256"],
            "cross_oracle_matches": rep["cross_oracle_verification"]["exact_matches_c11_bigint_vs_py_fraction"],
            "py_3d_s3_permutation_exact_checks": rep["cross_oracle_verification"]["py_3d_s3_permutation_exact_checks"],
            "adversarial_4000_totals": rep["adversarial_4000_totals"],
            "null_1000_m5": rep["buckets"]["E_well_conditioned_nulls"]["methods"]["M5_adaptive_wilkinson_exact_guard"],
            "canonical_report_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        }
        Path(args.out_parity).write_text(json.dumps(parity_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if not args.out_report and not args.out_parity:
        sys.stdout.write(canonical)
    else:
        summary = {
            "input_sha256": rep["input_sha256"],
            "c11_verdict_sha256": rep["c11_verdict_sha256"],
            "py_fraction_truth_sha256": rep["py_fraction_truth_sha256"],
            "oracle_matches": rep["cross_oracle_verification"]["exact_matches_c11_bigint_vs_py_fraction"],
            "kill_gates_all_pass": all(bool(v["pass"]) for v in rep["kill_gates"].values()),
        }
        sys.stdout.write(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
