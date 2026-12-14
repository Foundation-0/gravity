# Wilkinson-Tube Guard for LEO Orbital Conjunction Assessment

An exact, formally verified screening architecture for two-dimensional B-plane Mahalanobis miss-distance gating and three-dimensional anisotropic ellipsoid-overlap screening under extreme orbital covariance anisotropy.

## Motivation and Problem Structure

In low-Earth-orbit (LEO) conjunction assessment, propagated position-error covariances are routinely elongated by orders of magnitude along the in-track direction relative to the radial and cross-track axes ($\sigma_T \sim 10^3\text{–}10^5\text{ m}$ against $\sigma_R \sim 1\text{–}10\text{ m}$). The resulting combined covariance matrices carry condition numbers $\kappa(\Sigma) \in [10^4, 10^{16}]$. When a grazing encounter sits near the hard-body-radius (HBR) threshold or near ellipsoid tangency, standard IEEE-754 `binary64` Cholesky factorisations, matrix inversions, and floating-point determinants enter the Wilkinson tube $T_\varepsilon(\Sigma)$ where rounding error overwhelms the sign of the decision functional.

Three distinct operational failures follow:

1. **Silent false-negative collision misses:** rounding pushes a genuine overlap or threshold exceedance across the boundary to `CLEAR`, or causes Cholesky breakdown on a genuinely positive-definite matrix.
2. **False manoeuvre alerts:** rounding flips a separated conjunction into `ALERT`.
3. **Coordinate-permutation and chirality breaks:** relabelling the B-plane $(x, y) \leftrightarrow (y, x)$ or applying one of the six $S_3$ axis permutations in 3D changes the binary decision of a supposedly frame-invariant geometric predicate.

This study braids three algebraic and numerical layers into a single certified guard (`M5`):

- **Division-free exact operators:** rewriting both the 2D B-plane Mahalanobis threshold and the 3D Rimon–Boyd / Alfano ellipsoid separation pencil in adjugate form eliminates floating-point division and matrix inversion completely.
- **Dyadic graded diagonal congruence ($D \Sigma D$, $D = \operatorname{diag}(2^{e_i})$):** exact power-of-two congruence scaling preserves positive-definiteness, signs, and overlap verdicts without a single rounding bit, collapses axis-aligned LEO condition numbers by over eleven orders of magnitude, and shrinks exact Bareiss pivot bit-widths.
- **Equivariant Dekker double-double arithmetic inside a certified 3-tier Wilkinson-tube guard:** fast `binary64` screening exits immediately when the certified error envelope proves the sign safe (Tier 1); borderline cases step up to $S_2$/$S_3$-equivariant Dekker double-double arithmetic with certified residual bounds (Tier 2); only encounters strictly inside the certified double-double Wilkinson tube escalate to exact arbitrary-precision integer arithmetic and Sturm root isolation (Tier 3).

## Exact Division-Free Formulation

### 2D B-Plane Mahalanobis Gate

For a symmetric combined B-plane covariance $\Sigma_B = \begin{pmatrix} a & b \\ b & c \end{pmatrix}$ with $a > 0$, $\det(\Sigma_B) = ac - b^2 > 0$, miss vector $r_B = (x, y)^\top$, and squared Mahalanobis threshold $\tau^2 \ge 0$,

$$d_M^2 = r_B^\top \Sigma_B^{-1} r_B \le \tau^2 \iff M_2(\Sigma_B, r_B, \tau^2) := \tau^2 (ac - b^2) - (c x^2 - 2 b x y + a y^2) \ge 0.$$

Under any nonzero diagonal congruence $D = \operatorname{diag}(d_0, d_1)$ with $d_i = 2^{e_i}$, both $\det(D \Sigma_B D)$ and $r_B^\top D \operatorname{adj}(D \Sigma_B D) D r_B$ scale by the strictly positive factor $(d_0 d_1)^2$, leaving positive-definiteness and the exact sign of $M_2$ invariant.

### 3D Anisotropic Ellipsoid-Overlap Pencil

For two symmetric positive-definite 3D covariances $\Sigma_1, \Sigma_2 \succ 0$ and relative separation vector $r \in \mathbb{R}^3$, the closed ellipsoids $\mathcal{E}_1 = \{z : z^\top \Sigma_1^{-1} z \le 1\}$ and $\mathcal{E}_2 = \{z : (z - r)^\top \Sigma_2^{-1} (z - r) \le 1\}$ are strictly disjoint if and only if there exists $\lambda \in (0, 1)$ such that the Rimon–Boyd / Alfano contact functional exceeds $1$:

$$f(\lambda) = r^\top \big(\lambda \Sigma_1^{-1} + (1 - \lambda) \Sigma_2^{-1}\big)^{-1} r = \lambda(1 - \lambda)\, r^\top P(\lambda)^{-1} r > 1, \qquad P(\lambda) := (1 - \lambda)\Sigma_1 + \lambda \Sigma_2.$$

Multiplying through by $\det(P(\lambda)) > 0$ yields a degree-4 polynomial in $\lambda$ with no divisions:

$$F(\lambda) := \lambda(1 - \lambda)\, r^\top \operatorname{adj}(P(\lambda)) r - \det(P(\lambda)).$$

Because $F(0) = -\det(\Sigma_2) < 0$, $F(1) = -\det(\Sigma_1) < 0$, and $f(\lambda)$ is strictly concave on $(0, 1)$, strict separation ($F(\lambda) > 0$ somewhere on $(0, 1)$) holds if and only if the square-free part of $F$ has **exact root count $2$** in $(0, 1)$. Exact boundary tangency (such as two unit spheres at $r = (2, 0, 0)$, where $F(\lambda) = -(2\lambda - 1)^2$) produces a single double root (`n_roots == 1`) and correctly evaluates to `ALERT` (touching).

The C11 exact Tier-3 engine evaluates $F(\lambda)$ via exact zero-float `BigInt` dyadic-scaled Vandermonde interpolation at $\lambda \in \{0, 1, 2, 3, 4\}$ followed by exact integer Sturm root counting, whereas the independent Python oracle constructs $F(\lambda) \in \mathbb{Q}[\lambda]$ symbolically from first principles using `fractions.Fraction` polynomial arithmetic and exact rational Sturm sequences with zero shared code or algorithm.

## Experimental Protocol and Results

All 5,000 encounters are generated deterministically (seed `2026121401`) across four adversarial buckets (`N = 4,000`) and one well-conditioned null control cohort (`N = 1,000`):

- **Bucket A (`1,000`):** Ultra-anisotropic LEO B-plane near-threshold grazing ($\kappa \in [10^{10}, 10^{16}]$).
- **Bucket B (`1,000`):** Near-collinear / near-singular B-plane covariances targeting Cholesky breakdown and silent false negatives.
- **Bucket C (`1,000`):** 3D anisotropic ellipsoid-overlap pencils (`500` axis-aligned LEO RIC `C1` + `500` obliquely rotated eccentric `C2`), tested across all `6` coordinate permutations in $S_3$.
- **Bucket D (`1,000`):** Near-miss HBR Mahalanobis boundary ($|d_M^2 - \tau^2| \le 10^{-12} \tau^2$).
- **Bucket E (`1,000`):** Well-conditioned isotropic null controls ($\kappa \le 10^2$) verifying zero false alerts and pure fast-path pass-through.

### Five-Method Comparison (Adversarial `N = 4,000` and Null Controls `N = 1,000`)

| Method | Adv. Wrong (`/4,000`) | FN Collision Miss | FP Manoeuvre Alert | Breakdowns | Chirality Breaks | Null Wrong (`/1,000`) | Tier Split (Adv. T1 / T2 / T3) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `M1` Naive `binary64` Cholesky / `inv` | 628 | 438 | 137 | 86 | 751 | 0 | — |
| `M2` `binary64` FMA adjugate | 696 | 505 | 132 | 351 | 305 | 0 | — |
| `M3` Dyadic congruence `binary64` (`D Σ D`) | 797 | 538 | 164 | 393 | 281 | 0 | — |
| `M4` Dyadic + Equivariant Dekker fast-path | 287 | 287 | 0 | 0 | **0** | 0 | 0 / 4,000 / 0 |
| **`M5` Adaptive Wilkinson-Tube Exact Guard** | **0** | **0** | **0** | **0** | **0** | **0** | 21 / 3,013 / 966 |

Two structural observations stand out from this ablation:

1. **Why dyadic congruence alone (`M3`) does not cure Wilkinson-tube cancellation:** away from IEEE-754 exponent overflow and underflow, exact power-of-two scaling shifts exponents without increasing the 53-bit significand budget. `M3` eliminates 2D coordinate-swap asymmetry (`0` swap breaks on Buckets A, B, and D), yet still suffers `797` wrong decisions (`538` false negatives) when catastrophic cancellation eats the significand. Its real numerical payoff appears in condition-number collapse and exact integer pivot compaction (below).
2. **Why uncertified double-double (`M4`) still fails in 3D:** `M4` achieves `0 / 3,000` errors across all adversarial 2D buckets and `0 / 4,000` chirality breaks overall, but forming the 3D pencil matrix $P(\lambda) = (1 - \lambda)\Sigma_1 + \lambda \Sigma_2$ in `binary64` introduces $O(2^{-53})$ rounding before Dekker evaluation, causing `287` false negatives on Bucket C. `M5` catches every single one of those cases with its pre-cancellation `M_abs` guard and escalates cleanly to Tier 3 (`766` escalations on Bucket C, `200` on Bucket D, `0` on Bucket E nulls, `0` uncertified exits across all `5,000` encounters).

### Exact Statistical Significance (`M5` vs Baselines, 20-Hypothesis Holm–Bonferroni)

| Comparison (`ALL_ADV_4000`, `n = 4,000`) | `M5` Wins (`b`) | Baseline Wins (`c`) | Exact McNemar $p_{\mathrm{Holm}}$ | Exact Fisher $p_{\mathrm{Holm}}$ |
| :--- | ---: | ---: | ---: | ---: |
| `M5` vs `M1` (Naive `binary64` Cholesky) | 628 | 0 | $3.232 \times 10^{-188}$ | $7.904 \times 10^{-200}$ |
| `M5` vs `M2` (`binary64` FMA adjugate) | 696 | 0 | $1.156 \times 10^{-208}$ | $4.583 \times 10^{-223}$ |
| `M5` vs `M3` (Dyadic `binary64`) | 797 | 0 | $4.799 \times 10^{-239}$ | $3.295 \times 10^{-258}$ |
| `M5` vs `M4` (Dyadic + Dekker uncertified) | 287 | 0 | $1.126 \times 10^{-85}$ | $5.106 \times 10^{-88}$ |

### Dyadic Graded Congruence: Condition-Number Collapse and Exact Bareiss Compaction

| Cohort | Raw Mean $\log_{10}\kappa$ | Dyadic Mean $\log_{10}\kappa$ | Mean Drop (orders) | Exact Bareiss Max Pivot Bits (Unscaled $\to$ Dyadic) | Exact Bareiss Speedup |
| :--- | ---: | ---: | ---: | :---: | ---: |
| Bucket A (LEO B-plane, `n=1,000`) | 13.0102 | **0.5933** | **12.4169** | `159` $\to$ **`133`** (`mean 145.4 -> 106.9`) | **`1.1826×`** (`0.221 -> 0.187 us`) |
| Bucket C1 (3D LEO RIC, `n=500`) | 12.0373 | **0.5187** | **11.5186** | `329` $\to$ **`259`** (`mean 300.0 -> 223.1`) | **`10.6847×`** PSD (`2.083 -> 0.195 us`) / **`1.0465×`** full Sturm |
| Bucket B (Near-collinear 2D, `n=1,000`) | 15.7874 | 15.5825 | 0.2048 | `66` $\to$ `62` | — |
| Bucket C2 (Obliquely rotated 3D, `n=500`) | 12.6148 | 12.0651 | 0.5497 | — | — |
| Bucket D (HBR boundary, `n=1,000`) | 8.2511 | 7.6953 | 0.5559 | `95` $\to$ `104` (`mean 50.3 -> 47.9`) | — |
| Bucket E (Isotropic nulls, `n=1,000`) | 0.5284 | 0.3806 | 0.1477 | `127` $\to$ `127` | — |

The `10.6847×` speedup on exact 3×3 Bareiss PSD (`Bucket C1`) occurs because dyadic congruence strips extreme diagonal exponent spread before integer conversion, collapsing the leading Bareiss pivot $M_{00}$ into a single 64-bit limb rather than a multi-limb big integer. Equally important is the negative boundary: obliquely rotated or near-collinear frames (`Buckets B and C2`) are structurally invariant to diagonal congruence (`0.20–0.55` orders drop), which is precisely why the full braid requires combining dyadic congruence with equivariant Dekker arithmetic and certified exact fallback.

### C11 Fast-Path Throughput and Overhead

- **Well-conditioned nulls (Bucket E, `1,000/1,000` Tier-1 exits, `0` Tier-3 escalations):** `M5` achieves **`234.10M` encounters/sec** vs `M1` naive Cholesky at `188.31M` encounters/sec — an overhead ratio of **`0.8044×`** (roughly 20% faster than naive Cholesky because the Tier-1 division-free adjugate guard avoids `sqrt` and division entirely).
- **Adversarial 2D cohort (Buckets A + B + D, `3,000` encounters):** `M5` achieves **`11.78M` encounters/sec** while certifying every single decision (`0` wrong, `0` uncertified).

## Formal Verification (`Lean 4.36.0`, Pure `Init`)

[`lean/OrbitalConjunctionCerts.lean`](lean/OrbitalConjunctionCerts.lean) establishes **28 public theorems** over `Int` using pure Lean 4.36.0 `Init` only — zero `Mathlib`, zero `sorry`, zero `axiom`, zero `omega`, zero `native_decide`, zero `Classical.choice`, zero `Quot.sound` (`axioms ⊆ {propext}`), audited by [`lean/VerifyAxioms.lean`](lean/VerifyAxioms.lean) and independently kernel-checked with `leanchecker --fresh` (`RC=0`):

- **2D Mahalanobis & Sylvester (`6` theorems):** `mahalanobis2_sigma_adj_identity`, `mahalanobis2_adjugate_lagrange_identity`, `mahalanobis2_quad_nonneg`, `mahalanobis2_division_free_iff`, `mahalanobis2_pos_scale_iff`, `mahalanobis2_zero_miss_alert`.
- **2D Dyadic Congruence (`4` theorems):** `dyadic_congruence2_det`, `dyadic_congruence2_quad`, `dyadic_congruence2_margin`, `dyadic_congruence2_pd_and_sign_invariant`.
- **2D Orthogonal & Swap Invariance (`3` theorems):** `orthogonal2_det_invariant`, `orthogonal2_quad_invariant`, `swap2_margin_invariant`.
- **Equivariant Dekker `det2x2` & 3-Tier Adaptive Guard (`6` theorems):** `dekker_det2x2_row_antisymmetric`, `dekker_det2x2_col_antisymmetric`, `dekker_det2x2_transpose_invariant`, `wilkinson_tube_positive_cert_sound`, `wilkinson_tube_negative_cert_sound`, `adaptive_guard_3tier_zero_false_decisions`.
- **3D Bareiss, Sylvester PSD, Adjugate, Dyadic/$S_3$ Invariance & Rimon–Boyd Primal–Dual Separation (`9` theorems):** `bareiss3_pivot_identity`, `sylvester3_quad_lagrange_identity`, `sylvester3_psd_sound`, `sym3_mul_adj_eq_det_id`, `sylvester3_adj_quad_nonneg`, `dyadic_congruence3_det_and_pencil_invariant`, `s3_permutations_det3_quad3_invariant`, `primal_ellipsoid_overlap_refutes_dual`, `rimon_boyd_dual_separation_sound`.

## Verification, Parity, and Mutation Testing

Running `bash check.sh` inside this directory reproduces every claim from scratch with zero third-party Python or C libraries:

- **Independent Cross-Oracle:** `5,000 / 5,000` exact verdict matches between zero-float C11 `BigInt` and pure-Python symbolic `Fraction` (`py_fraction_truth_sha256: 6ddc6c5a7c97b1a2047afa3f699e9de05a6c218ddd9e0461cb5d5e95b56e8702`), plus `600 / 600` exact $S_3$ permutation checks on Bucket C, exact 3D double-root tangency boundary checks, and `4,000 / 4,000` exact matches for the pure-Python `M5` 2D port.
- **5-Way Runtime Parity:** byte-for-byte identical `parity_digest.json` across `python3 -I -B`, `python3 -I -O -B`, `python3 -I -B -W error`, C11 `-O2`, and C11 `ASan+UBSan` (`-std=c11 -ffp-contract=off -Wall -Wextra -Werror`).
- **Source-Level Mutation Suite:** **`18 / 18` (`100%`)** semantic mutants killed (`9` C11 + `9` Python, covering inequality boundaries, dyadic scaling, Bareiss pivots, Sturm root thresholds, Dekker signs, Wilkinson-tube thresholds, $S_3$ sorting symmetry, 3D dual `M_abs` gating, Veltkamp residuals, exact McNemar statistics, and throughput gates).

```bash
cd studies/orbital_conjunction_wilkinson_guard
bash check.sh
```

To verify the Lean `4.36.0` formal proofs locally:

```bash
cd studies/orbital_conjunction_wilkinson_guard/lean
LEAN_NUM_THREADS=1 lake build
LEAN_PATH=".lake/build/lib/lean" leanchecker --fresh OrbitalConjunctionCerts
LEAN_PATH=".lake/build/lib/lean" leanchecker --fresh VerifyAxioms
lake env lean VerifyAxioms.lean
```

## Prior Art and Physical Scope Boundary

### Prior Art

The underlying conjunction formulations, ellipsoid separation criteria, error-free transformations, and fraction-free elimination identities are established classical results:

- Foster & Estes (1992), *A Parametric Analysis of Orbital Debris Collision Probability and Maneuver Rate for Space Vehicles*, NASA JSC-25898.
- Akella & Alfriend (2000), *Probability of Collision Between Space Objects*, Journal of Guidance, Control, and Dynamics 23(5):769–772.
- Chan (2008), *Spacecraft Collision Probability*, The Aerospace Press.
- Alfano (2005), *A Numerical Implementation of Spherical Object Collision Probability*, Journal of the Astronautical Sciences 53(1):103–109 (and subsequent 2005–2009 conjunction-screening analyses).
- Rimon & Boyd (1997), *Obstacle Collision Detection Using Best Ellipsoid Fit*, Journal of Intelligent and Robotic Systems 18:105–126.
- Bareiss (1968), *Sylvester's Identity and Multistep Integer-Preserving Gaussian Elimination*, Mathematics of Computation 22(103):565–578.
- Dekker (1971), *A Floating-Point Technique for Extending the Available Precision*, Numerische Mathematik 18:224–242.
- Shewchuk (1997), *Adaptive Precision Floating-Point Arithmetic and Fast Robust Geometric Predicates*, Discrete & Computational Geometry 18:305–363.
- Higham (2002), *Accuracy and Stability of Numerical Algorithms* (2nd ed., SIAM).

The contribution here is strictly engineering and formal synthesis: composing dyadic graded diagonal congruence, $S_2$/$S_3$-equivariant Dekker arithmetic, and certified Wilkinson-tube exact escalation into a single division-free C11/Python conjunction screener backed by pure-`Init` Lean 4.36.0 theorems and adversarial verification.

### Formal and Physical Scope Boundary

Two scope boundaries keep the guarantees exact:

- **Algebraic vs floating-point verification:** The Lean `4.36.0` development formally certifies the integer-level algebraic identities, dyadic congruence invariances, $S_2$/$S_3$ and orthogonal symmetries, Rimon–Boyd primal–dual separation, and the abstract 3-tier Wilkinson-tube sign-certification logic (`axioms ⊆ {propext}`). The hand-derived IEEE-754 Tier-1 and Tier-2 error-envelope constants in `src/orbital_guard.h` ($2^{-47}$, $2^{-92}$, $2^{-42}$, $2^{-88}$) are not formalised in IEEE-754 floating-point semantics; they are conservative engineering bounds validated empirically through `5,000 / 5,000` cross-oracle parity, `600 / 600` $S_3$ permutation checks, and the `18 / 18` mutation suite.
- **Numerical vs physical orbit realism:** Exact linear-algebraic collision screening eliminates *numerical* false negatives, false alerts, Cholesky breakdowns, and frame-permutation artefacts for the supplied covariance matrices, miss vectors, and thresholds. It does **not** validate physical orbit-determination covariance realism, non-Gaussian orbital state propagation, curvilinear encounter geometry, or atmospheric drag and solar-flux modelling errors; those remain upstream physical assumptions outside the algebraic predicate.
