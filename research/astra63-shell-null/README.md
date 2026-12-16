# Can the acceleration law put too much mass in the outer shell?

**Astra 6.3 · 11 December 2026 · Conditional design and negative feasibility result.**
AI-authored research draft for review. No new observation of a gravity anomaly.

A useful observation would measure circular speed on both sides of a dip
in the radial force of the visible disk. The three velocities determine
whether the inferred dark density would have to **increase** from one
shell to the next. Every spherical halo with nonnegative, nonincreasing
density forbids that increase. This includes cores. A two-ring version
tests a more restrictive Navarro–Frenk–White (NFW) halo.

[Wave 3](https://github.com/Foundation-0/gravity/blob/b31ddf67cbd3e88fdae4845d708fa792b379be1e/wave3_empirical_audit.py#L66-L73)
supplies a fitted mean relation. I test the additional hypothesis that
either of its two fixed curves holds locally at every selected ring.
[PR 32](https://github.com/Foundation-0/gravity/pull/32) discusses a
comparison of fitted exponents with four KiDS bins and changes only
the README and checksum. No lensing bin or fitted exponent is rescored here.

**Decision.** Both designs have separated predictions under narrow, explicit
error budgets. Neither target currently has the required calibration.
The wider budgets allow exactly equal velocities under the competing
hypotheses. A more precise rotation curve alone cannot guarantee an answer.

## Two prospective observations

| Test | NGC 1003, primary | UGC 731, secondary |
|---|---:|---:|
| Dark halo | Any spherical decreasing or constant density | Spherical NFW, unrestricted scale and amplitude |
| Radii in catalogue kpc | 18.65, 26.08, 30.24 | 2.73, 8.19 |
| Angular labels in arcsec | 337.44, 471.88, 547.14 | 45.05, 135.14 |
| Coefficients in radial order | 0.239534, −1, 0.714706 | −1, 1 |
| Maximum halo-model contrast | 33.973 | 133.088 |
| Minimum Wave 3 contrast at d = 0.94 | 42.520 | 273.225 |
| Minimum Wave 3 contrast at d = 1 | 42.072 | 272.503 |
| Guaranteed separation m in km/s (rounded down) | ≥ 0.5190 | ≥ 3.2539 |
| Sufficient 90% power, zero bias, σ below (rounded down) | < 0.1039 km/s | < 0.6931 km/s |
| Maximum tolerable bias even at zero noise (rounded down) | <0.2595 km/s | <1.6269 km/s |

These thresholds are rounded outward, but the table is descriptive: any rejection decision must be recomputed from the full-precision parameters in `scores.json` and `diagnostics.json` (for example with `decide.py`), never from the printed digits. The contrast is $T=\sum c_j V_j^2/R_j$ in (km/s)²/kpc. The table bounds
apply to noise-free speeds in the catalogue convention. The velocity gap
is a lower bound on how far apart the vectors must be in at least one ring.
Use full coefficients from [the design](design.json).

Both tests require the true distance within ±10% of the catalogue distance,
one inclination within ±3° of the catalogue value, and per-ring effective
gas and stellar forces within ±5% and ±10% of the templates. The reference
stellar mass-to-light ratios are 0.5 and 0.7 for disk and bulge. The
wider stress box permits ±30%, ±5°, ±15% and ±40% respectively. Those
bounds are design assumptions. A posterior standard deviation does not
establish a hard bound. See [proof and limits](METHOD.md).

## What the public data establish

The [local protocol](LOCK.md) precedes the search. The morphology and
quality search used 102 of 175 [SPARC galaxies](https://zenodo.org/records/16284118).
Only 18 of 481,743 allowed triples separate the broad halo class, all
in NGC 1003. Neither primary pair constraint separates in any of 31,823
pairs. The cusp condition separates in 322 pairs from 11 galaxies.
Zero candidates pass in the wider search. Repeated tuples are correlated
and the counts carry no significance level.

| Baseline and subset | Best galaxy | Design m | Archive T | Archive M in km/s | Reported speed errors in km/s |
|---|---|---:|---:|---:|---|
| Broad, engineering | D564-8 | 0 | −187.79 | 0 | 1.53, 1.41 |
| Broad, replay | NGC 1003 | 0.519 | 1.20 | 0 | 3.90, 2.40, 1.60 |
| Cusp, engineering | UGC 731 | 3.254 | −272.64 | 0 | 2.86, 2.68 |
| Cusp, replay | DDO 064 | 1.944 | 391.04 | 0.697 | 4.62, 4.62 |

D564-8 wins a zero-margin tie. M is the distance to the halo inequality
defined below. M = 0 means one necessary condition passes. It does not
establish a good halo fit. [Archive scores](scores.json) are descriptive.
SPARC has already informed Wave 3. Neither the even subset (56 systems)
nor the odd subset (46) is a fresh holdout. Catalogue kinematics can also
enter geometry, radial sampling and quality flags. The first CamB row
appeared in a header preview and the target was excluded up front.

**NGC 1003 fails a gas-map consistency check.** The last selected ring is
the last SPARC point. [HALOGAS](https://arxiv.org/html/1102.3065v1)
finds a warped, flaring disk. [Marasco et al.](https://arxiv.org/html/1909.04048v1)
describe a nearly edge-on outer component in the east. After fixing the
[auxiliary diagnostic](MAP_LOCK.md), I used the public
[HALOGAS DR1 high-resolution column map](https://zenodo.org/records/2552349)
to reconstruct the relative radial gas forces under a single-plane model.
Even with free overall normalization the nominal minimum worst fractional
mismatch is 35.10%. Across 24 variants it is 34.28% to 36.81%. None
reaches 5%. This is a discrepancy between reconstructions. A warped,
beam-convolved analysis could change it. The diagnostic cannot identify
which map is correct or bound the true force error from below.

**UGC 731 is the better follow-up only for the NFW question.**
The catalogue lists 12.50 ± 3.75 Mpc and 57 ± 3°. NGC 1003 has
11.40 ± 3.42 Mpc and 67 ± 5°. Both distances are flow estimates.
[Swaters et al.](https://arxiv.org/pdf/0901.4222#page=8) document
lopsided kinematics in UGC 731. A single slit or one side of its disk
cannot demonstrate the needed accuracy.

## What would break the degeneracy

* **NGC 1003** needs a new three-dimensional gas and stellar force map
  including material beyond the last ring, with warp, thickness and beam
  effects propagated. Under the wider map errors, even perfect knowledge of
  distance and inclination leaves identical predictions possible.
  With the narrow box, allowing just ±0.993% independent deviations in
  total acceleration already admits overlap for d = 1. This is a demanding
  test of the deterministic extension.
* **UGC 731** would benefit first from an independent resolved-star distance
  and a two-sided, beam-convolved H I and optical velocity field. With the
  wider map errors and ±5° inclination, a distance interval centered on
  12.50 Mpc must have fractional half-width below about 11.20% to guarantee
  noiseless separation for both branches. Even ±10% then yields only
  0.103 km/s margin and needs σ below 0.0218 km/s at zero bias for the
  conservative 90% guarantee. Improving the map and inclination to the
  narrow box raises that margin to at least 3.2539 km/s. A cored halo can evade
  this pair test.
* Before looking at new outcomes, validate the effective force intervals,
  angular assignment, distance and common geometry using independent
  information. Model pressure support, center, streaming, warp, beam
  smearing, tracer thickness and calibration. Bound leftover catalogue-speed
  bias per ring with end-to-end injection and recovery and separate fits
  to both sides and tracers. If any bound fails, stop that target. Changes
  of rings, centers of calibration intervals or error models need a new
  protocol. No new velocity fields have been acquired here.

## Falsification rule

Let $U$ be the halo ceiling and $M(V)$ the smallest common speed change
in the maximum norm that allows $T\le U$. For k rings, absolute bias at
most δ and centered Gaussian errors with each standard deviation at most
σ, take $e=\delta+\Phi^{-1}(1-0.0125/(2k))\sigma$. Correlation is unrestricted.
For new, independent, qualified data only, **reject the stated halo class
if M > e and reject both pointwise laws if M < m − e**. Both rejections
are possible if neither model describes the observation. Otherwise retain
all hypotheses that pass. Four directional decisions share a 5% family
error budget, conditional on the bounds. There is no guarantee for incorrectly
specified systematics, intrinsic scatter or selection on new outcomes.

| Hypothetical qualified instrument performance | Reject halo above M | Reject laws below M | Guaranteed power both ways |
|---|---:|---:|---:|
| NGC 1003, δ = 0.05, σ = 0.08 km/s | 0.2793 | 0.2397 | ≥94.69% |
| UGC 731, δ = 0.50, σ = 0.45 km/s | 1.7305 | 1.5235 | ≥95.41% |

These are precision targets. [Seeded synthetic controls](diagnostics.json)
are illustrations of the error rule. See [the exact commands, data
licences and provenance](REPRODUCE.md) and [the overlap witnesses](overlap.json).
