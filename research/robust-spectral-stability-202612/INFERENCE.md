# Matched comparisons and resolution limits

**EMPIRICAL-FIT.** The primary score is the mean held-out absolute error in
dex. [The fits](EMPIRICAL.md) use 14 SPARC bins and 126 catalogue rows.
[comparisons.json](comparisons.json) contains all 90 pairwise comparisons,
including the ties. There are 46 rejections at Holm-adjusted p < 0.05 under
the matched swap null. **None survives a sensitivity check that swaps whole
source blocks.** The data cannot resolve whether an apparent gain within
these tables will transfer to another survey.

## Matched null

Freeze the held-out predictions of A and B. Sum the differences
$|y_i-A_i|-|y_i-B_i|$ within each holdout group. The statistic is the
absolute sum across groups. Under the sharp null that model labels can be
exchanged independently within each group, swapping a pair flips that
group's sign. No row moves to a different predictor, uncertainty or survey.
The test is conditional on the fitted predictions. Overlapping training
folds, shared systematics and multiple measurements per galaxy can violate
this exchangeability. Equal population MAE alone does not imply it.

- For SPARC we enumerate all $2^{14}$ signs including the identity.
- For the 124 catalogue groups we use 16,383 uniform random masks with
  replacement plus the identity. Seed 20261212 gives the same masks for
  every pair. The two-sided p-value is $(1+e)/(B+1)$, with e counting
  permutations at least as extreme. Ties count against rejection.
- One Holm family covers both datasets, three estimators and 15 pairs
  per estimator, retaining both labels for the exact RAR alias. In ascending
  order take the running maximum of $(m-i+1)p_i$ for one-based ranks and
  cap at one. The Monte Carlo floor at the first step is $90/16384$.
  Small Monte Carlo p-values have sampling uncertainty.
- For the separate sensitivity check, join any catalogues sharing an
  identified object and swap each connected block as a whole.
  One SPARC block and four catalogue blocks leave only 2 and 16 sign
  assignments. Exhaustive two-sided p-values are at least 1 and 1/8.
  These are the unadjusted `source_swap_p` values.

## Which comparisons reject

**EMPIRICAL-FIT.** Each row gives the lower-MAE family and its opponents.
The three columns give Holm p-values. A dash denotes a comparison that
did not reject. All omitted pairs also fail to reject. The full precision
values and loss differences are in [comparisons.json](comparisons.json).

| Sample and winner | Opponent | WLS | Huber | Robust |
|---|---|---:|---:|---:|
| SPARC, MLS | Baryons only | .01941 | .01941 | .01941 |
| SPARC, simple or its superfluid alias | Baryons only | .03662 | .03662 | .03662 |
| SPARC, standard | Baryons only | .00720 | .00720 | .00720 |
| Catalogue, each non-null model | R_MOND = 1 | .00549 | .00549 | .00549 |
| Catalogue, Hill, power, trapped dust or fixed Wave 10 | Thomas–Fermi | .00549 | .00549 | .00549 |
| Catalogue, power | Trapped dust or fixed Wave 10 | .00720 | .00549 | .00549 |
| Catalogue, trapped dust | Fixed Wave 10 | — | — | .00720 |

The robust power law reduces catalogue MAE by 0.02865 dex against trapped
dust. Its 0.02065 dex advantage over Hill gives adjusted p = 1. On SPARC,
robust MLS improves on standard MOND by 0.03065 dex with adjusted p = 0.08508.
A non-rejection leaves the difference unresolved.

## Exact conditional envelopes

**EXACT-Q.** Treat the decimal predictions, responses and working scales
in [empirical.json](empirical.json) as rationals. These calculations are
exact for those rounded tables. The underlying empirical fits use binary64.
Let $s_i>0$ be the scale of row i.

- `overlap_radius` is $\max_i |A_i-B_i|/(2s_i)$. At and above this radius
  the two predictions admit a common response on every row, since the
  intervals of that radius about each prediction intersect. The stronger
  `joint_radius` is $\max_i \max(|y_i-A_i|,|y_i-B_i|)/s_i$ and requires the
  **observed** response to be in both intervals.
- `mae_range` is the sharp range of MAE(A) minus MAE(B) over all
  independent $y_i\pm s_i$ perturbations with predictions held fixed.
  Each difference of absolute values is monotone between the predictions
  and constant beyond them. Choosing the appropriate endpoint separately
  on each row attains either bound. Correlated systematics or refitting
  would define a different problem.
- `bootstrap_lower_median` gives the exact 2.5% and 97.5% quantiles of the
  lower median of resampled **group mean** loss differences. There are n
  draws with replacement from n fixed groups. The probability of reaching
  at most the j-th ordered value is a binomial tail with success probability
  j/n and threshold $\lceil n/2\rceil$ for distinct values. Taking the
  first crossing in rank order also handles ties. Integer counts avoid
  bootstrap simulation error. This describes the empirical resampling law
  of a different statistic from MAE. It excludes fit uncertainty and has
  no guaranteed population coverage.
- `slope_bounds` encloses the chord median after c arbitrary row replacements.
  With M originally usable slopes and $J=\binom n2-\binom{n-c}2$, at most J
  slopes can disappear and at most J enter. If d disappear and f enter,
  the first possible original rank is $\lceil(M-d-f)/2\rceil$. Shifting
  both original middle ranks out by J therefore suffices even with ties
  in x. The last finite bound is at 36 replacements for the catalogue.
  The [SPARC subset calculation](EMPIRICAL.md#sharp-sparc-slope-bounds)
  also proves attainability and breakdown.

**EMPIRICAL-FIT.** At unit radius the complete prediction-overlap list is
simple and superfluid for all three estimators, MLS and either alias for
WLS and Huber, and Hill and either dust curve for WLS and Huber. No pair
includes all observed responses at unit radius. The WLS, Huber and robust
overlap radii for MLS versus simple are 0.7822, 0.7622 and 1.0655.
The robust signed MAE range still crosses zero at [−0.007188, 0.001738] dex.
Only the shared simple and superfluid positive root establishes an algebraic
identity. Neither overlap nor a large p-value establishes such an identity.
