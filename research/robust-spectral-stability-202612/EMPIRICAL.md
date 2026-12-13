# Acceleration and mass-discrepancy fits

**EMPIRICAL-FIT.** The unit held out is one reported SPARC bin or one identified
catalogue object. The data allow a comparison at that resolution. Shared
galaxies, common calibrations and earlier choices in building the catalogue
can correlate folds. A small mean absolute prediction error (MAE) alone
does not establish a preference or identify a mechanism.

## Measurements and scope

- [Wave 3](../../wave3_empirical_audit.py) contains the 14 SPARC bin means in
  log₁₀ SI acceleration, with 2,630 radial measurements behind them.
  The response is log₁₀ g_obs and the predictor is log₁₀ g_bar. The working scale
  is SD/√N. It ignores intra-galaxy covariance and can be optimistic.
- [Wave 7](../../wave7_group_cluster_threshold_audit.py) supplies all 126
  catalogue rows. These include six galaxy anchors and heterogeneous optical,
  X-ray and weak-lensing reconstructions. The response is log₁₀ R_MOND versus
  log₁₀ dispersion in km/s. We use the vertical scale
  √(sy² + (cov × sx)²) at fixed reported dispersion, as in Wave 7's bin
  weights. Here cov denotes the error slope. This diagnostic omits the
  orthogonal displacement fit. The ratios already depend on assumptions about
  stellar mass, gas, halo profiles and acceleration. Predicting those ratios
  cannot independently validate the assumptions. We hold both NGC4125 entries
  out together and do the same for NGC5044, leaving 124 folds. Further overlap
  is possible.
- The [Wave 3](../../results/wave3_empirical_certificates.json) and
  [Wave 7](../../results/wave7_group_cluster_certificates.json) results provide
  count checks. Their summaries do not replace the source rows.
  [AeST sources](../aest-response-gate-20261112/sources.json) document a
  perturbation calculation. They supply neither additional measurements nor
  a unique galaxy response for these axes. The trapped-dust prescriptions
  below are conditional halo benchmarks.

## Fitting rules

Each fold starts from the same fixed specification. Every fitted parameter
is re-estimated using only training indices. Tabulation of fixed grid
predictions and individual losses allows the same operations on each subset.
The tables give row-weighted **held-out MAE in dex**, followed by full-sample
χ² in parentheses. χ² uses the same working scales for all estimators.
It is a loss diagnostic without an assumed reference distribution.
All parameters, held-out predictions, signed residual medians, median absolute
deviations and residual slopes are in [empirical.json](empirical.json).

1. WLS minimises the sum of squared standardised residuals. Huber IRLS
   multiplies inverse-variance weights by min(1, 1.345/|r|) for standardised
   residual r, with weight multiplier one at zero. RAR scales start on a
   0.1-dex grid in log₁₀ a₀ ∈ [−12, −8] and use safeguarded Gauss–Newton
   updates, bisecting on overshoot. This local numerical optimisation has
   no global optimality guarantee. Group profiles directly minimise the
   corresponding squared or Huber loss on a finite grid.
2. The robust affine fit takes the Theil–Sen median of all pairwise slopes
   with distinct x and the median of y − slope × x as intercept. Applying
   the same operation to each fitted curve's residuals measures the remaining
   linear trend. This is a global first-order summary. A breakdown guarantee
   requires a majority of usable chords to be clean for a direct median
   bound. Neither ties nor leverage can be ignored.
3. For nonlinear RAR scales, each row instead gives an inverse log₁₀ a₀.
   The robust estimate is its median, treating g_obs ≤ g_bar as the zero-scale
   boundary and failing if the median is infinite. The nonlinear group grid
   minimises median absolute standardised residual. The JSON key `chords`
   collects these median estimators. Only the affine fits and residual
   trends use a slope of chords. The first minimum resolves grid ties.

## SPARC

| Family | Parameters | WLS | Huber | Robust |
|---|---:|---:|---:|---:|
| Simple MOND | 1 | 0.01800 (42.35) | 0.01781 (42.94) | 0.01907 (42.97) |
| Superfluid benchmark | 1 | 0.01800 (42.35) | 0.01781 (42.94) | 0.01907 (42.97) |
| Standard MOND | 1 | 0.03665 (226.14) | 0.03994 (226.14) | 0.04656 (297.50) |
| MLS | 1 | 0.01461 (30.49) | 0.01428 (31.36) | 0.01591 (32.43) |
| Power law | 2 | 0.03774 (135.37) | 0.04143 (141.92) | 0.04120 (142.13) |
| Baryons only | 0 | 0.37429 (31125.12) | 0.37429 (31125.12) | 0.37429 (31125.12) |

**EXACT-Q.** Write r = g_obs/g_bar and t = a₀/g_bar. Simple MOND and the
[repository's superfluid benchmark](../../verify_all.py) share the same
polynomial r² − r − t = 0 with r ≥ 1. The polynomial is strictly increasing
there, so both give the same prediction at every positive input with common
scale. The second label tests an exact alias. It cannot identify a particle
model. Standard MOND instead obeys r⁴ − r² − t² = 0.

**EMPIRICAL-FIT.** The MLS scale estimates are 1.1791, 1.1979 and 1.2071
in units of 10⁻¹⁰ m s⁻², in column order. The power-law slopes are 0.6660,
0.6582 and 0.6615. The power law spans both acceleration regimes.

## Group and cluster catalogue

| Family | Parameters | WLS | Huber | Robust |
|---|---:|---:|---:|---:|
| Power law | 2 | 0.19020 (127.83) | 0.18854 (128.44) | 0.18519 (144.04) |
| Hill saturation | 3 | 0.21494 (133.11) | 0.21472 (134.02) | 0.20585 (1227.68) |
| Thomas–Fermi | 1 | 0.28646 (329.46) | 0.28685 (329.60) | 0.30860 (387.79) |
| Trapped dust | 1 | 0.21921 (139.83) | 0.21924 (141.53) | 0.21384 (140.24) |
| Fixed Wave 10 scale | 0 | 0.21979 (140.00) | 0.21979 (140.00) | 0.21979 (140.00) |
| R_MOND = 1 | 0 | 0.42118 (1334.48) | 0.42118 (1334.48) | 0.42118 (1334.48) |

**EMPIRICAL-FIT.** Hill uses Wave 7's saturation function with onset 150–350
in steps of 25 km/s, half-scale 40–320 in steps of 40 km/s and plateau 2.6–4.6
in steps of 0.2. The robust optimum (150, 40, 4.6) lies on grid boundaries.
The median criterion can neglect large residuals on precise rows, as its
χ² illustrates. WLS selects (175, 320, 4.2). Thomas–Fermi uses the fixed
Wave 6 onset and amplitude 0.05–7.95 in steps of 0.05.
[Wave 9](../../wave9_scale_convergence_audit.py) uses the 250 kpc inversion
with core baryon fraction 0.105 and Jeans scale 130–345 in steps of 5 km/s.
[Wave 10](../../results/wave10_covariant_jeans_certificates.json) sets the
same scale to 185.59 km/s. The fitted power slopes are 0.7801, 0.7835 and
0.7640. These are conditional comparisons on the committed catalogue.

## Adversarial sensitivity

**EMPIRICAL-FIT.** Move each contiguous block in original SPARC bin order
through all four joint signs of Δx = ±log₁₀ 2 and Δy = ±log₁₀ 4. They model
a factor two in baryonic normalisation and a factor two in deprojected
velocity, respectively. These are gross error probes. Individual inclinations
and stellar contributions are unavailable. Keep the original working scales.
The low-acceleration slope uses the seven bins with original x ≤ −10.4 as a
finite-range proxy for the deep limit. Each statistic is attacked on its own
sample.

For N rows and rate f, use both integer counts bracketing fN. At each count
take the largest absolute departure from the clean estimate across the
specified attacks. Average the two extrema with upper weight fN − floor(fN),
so the expected corruption rate is exact. Integer-count extrema are retained
in the JSON. The clean row gives estimates. All other rows give mean worst
absolute changes in the same units, in WLS / Huber / robust order.

| Rate | MLS a₀ in 10⁻¹⁰ m s⁻² | Low-acceleration slope |
|---|---|---|
| Clean | 1.179 / 1.198 / 1.207 | 0.610 / 0.619 / 0.616 |
| 5% | 0.742 / 0.024 / 0.022 | 0.173 / 0.023 / 0.026 |
| 10% | 1.726 / 0.056 / 0.056 | 0.345 / 0.045 / 0.052 |
| 15% | 2.965 / 0.098 / 0.100 | 0.509 / 0.102 / 0.089 |
| 25% | 6.667 / 0.679 / 0.209 | 0.731 / 0.630 / 0.302 |

Four corrupted bins can push Huber to its lower scale bound. The robust
slope also moves materially. No estimator is immune to arbitrary outliers.

### Sharp SPARC slope bounds

**EXACT-Q.** For N = 14 or 7, let L = N(N−1)/2 and j = (L+1)/2. All original
x values differ. Replacing c rows can affect J = L − (N−c)(N−c−1)/2 chords.
For J < j the extreme medians are the clean chords of ranks j−J and j
(one-based), minimised and maximised respectively over every choice of
surviving rows. Vertical ties can only reduce the count of affected chords.
Both ends are attainable by placing the replacements to the right of all
original x values on a line of sufficiently large positive or negative
slope, with every affected chord beyond the clean range. With J ≥ j this
construction makes the median unbounded. These bounds apply to arbitrary
two-axis replacements in the fixed samples, beyond the block attacks above.

| Replacements | 14 bins | Seven low bins |
|---:|---:|---:|
| 0 | 43/65 | 53/86 |
| 1 | [7/11, 132/193] | [58/107, 54/85] |
| 2 | [5/8, 61/85] | unbounded |
| 3 | [13/22, 16/21] | unbounded |
| 4 | unbounded | unbounded |

The [tests](test_empirical.py) enumerate the surviving subsets exactly.
For these two samples the endpoints coincide with the simpler rank bounds in [comparisons.json](comparisons.json).

## Acceleration evolution

**EMPIRICAL-FIT, published summaries only.** [MUSE evidence](../../acceleration-evolution/evidence.json)
provides two linear reconstructions a + bz of the same galaxies. Their
intercepts and slopes are (1.00, 1.59) and (1.03, 1.20) in 10⁻¹⁰ SI units.
The [prediction file](../../acceleration-evolution/results.json) supplies
the background and q choices. Neither independent redshift-bin measurements
nor a joint covariance are committed. Evaluating these curves densely would
create no new observations for WLS, robust regression, cross-validation or
matched nulls.

**EXACT-Q.** Instead compare shapes on the entire interval [0.33, 1.44].
Let R = (a + bz)²/E(z)^(2q), with E² = 1 + 0.315((1+z)³ − 1).
The smallest factor F ≥ 1 permitting some constant A with
1/F ≤ (a + bz)/(A E^q) ≤ F satisfies F⁴ = max R / min R. The two extreme
ratios require this factor and choosing A⁴ = max R × min R attains it.
For q = 0, R increases. For q = 1 the derivative has the sign of
2b E² − 3Ωₘ(1+z)²(a + bz). Its derivative is
3Ωₘ(1+z)(b − 2a − bz), negative on both branches. This puts the minimum
at an endpoint and permits at most one interior maximum. The JSON encloses
F⁴ in rationals using 48 bisections if needed. Independent tests check the
upper bound by subdivision in a cubic Bernstein basis and the lower bound
with rational evaluations. Decimal fourth roots below are rounded.

| Published reconstruction | Constant | H tracking |
|---|---:|---:|
| DC14 | 1.46886 | 1.06510 |
| MOND | 1.39071 | 1.02440 |

These factors are geometric tolerances for the central curves with a free
amplitude. They carry no probability or significance.
