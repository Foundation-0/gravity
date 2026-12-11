# Local analysis lock · Astra 6.3 · 2026-12-11 UTC

Created after reading the repository, PR and data headers, before target
search, evaluation of any radial contrast, or scoring the rotation curves.
The first line of CamB appeared with a header. Exclude CamB throughout.
This is an internal chronological record, not an independent registration.

## Inputs and split

* Gravity main and PR base b31ddf67cbd3e88fdae4845d708fa792b379be1e.
  PR 32 head 726a39b5261e842fb4e45a837708f63fbadd6f28, documentation
  and checksum only. Use the *pointwise extension* of Wave 3 pred_log10_gobs
  at the two fixed (d_s, a0 / 1e-10 SI) branches (0.94,1.253), (1,1.179).
  No fitting, no KiDS scoring. The repository only fits a binned relation.
* Public Lelli et al. 2016 SPARC tables, from https://astroweb.case.edu/SPARC/
  MassModels_Lelli2016c.mrt SHA256 9108994b12cc401b94a1768beca61c53ec354779385c9c9cc571049f3043244c
  and SPARC_Lelli2016c.mrt SHA256 5aa0501f6b0d881fa579030e315e7b5b6ef561a5bd3a07472f9929c7e5728243.
  These systems are **previously used**. This is a design and retrospective
  illustration only. Even an untouched subsplit is not an independent test.
* All SPARC is development material. Split by low bit of first byte of
  SHA256(ASCII stripped case-sensitive galaxy ID). Even = engineering,
  odd = replay. Rank and report separately, no tuning between them.
  Future confirmation uses ONLY new independent resolved velocity fields,
  with mass maps and kinematic geometry frozen before opening outcomes.
  For each baseline the single highest-margin positive target across both
  splits is the prospective primary. If a feasibility gate fails, stop for
  that target. Reserve a new protocol for any replacement. Do not count
  shared astrophysical systematics as independent on re-observation.

## Fixed search on design variables only

Quality 1 or 2, 40 <= catalogue i <= 75 deg. Use distinct ordered radii
>= 0.3 kpc, with each gap >= 0.25 kpc and >= 6 arcsec, innermost >= 6 arcsec.
Require all selected baryon accelerations positive even at lower limits.
Use signed V|V| components divided by catalogue R in kpc. Each ring has
disk M/L [0.45,0.55], bulge [0.63,0.77], gas factor [0.95,1.05], independently,
as effective force budgets including map errors. Assume exact angular labels,
common D/Dcat [0.90,1.10] and i within 3 degrees of catalogue. These are
requirements for follow-up, not confidence intervals for the archive.
Repeat for stress with disk [0.3,0.7], bulge [0.42,0.98], gas [0.85,1.15],
distance ratio [0.7,1.3], inclination +/-5 degrees. Keep primary fixed.

Primary halo class is Newtonian plus any spherical nonnegative nonincreasing
density. Let H = halo acceleration. For every pair and triple use all
following contrasts c.H <= 0, derived from increasing concave R²H vs R³.

1. H1 (R1/R2)^2 - H2.
2. H2 - (R2/R1) H1.
3. (1-w)(R1/R2)^2 H1 - H2 + w(R3/R2)^2 H3,
   w=(R2³-R1³)/(R3³-R1³).

Separately test the stronger cusp restriction H2-H1 <= 0, satisfied by
spherical NFW of any mass and scale. Secondary results do not rescue primary.

For c above, form T = sum c_j V_j²/R_j using catalogue convention.
The halo ceiling U is max s c.b over the box of baryon accelerations b
and s=(D/Dcat)(sin i / sin icat)^2. Use nonnegative velocity means.
Statistic M(V) is the minimum common absolute speed tolerance t >= 0
that permits T <= U. Compute by reducing positive terms' speeds by t
(floor zero) and increasing negative terms' speeds by t. Forecast m =
minimum M over Wave 3 branches, s and b. Use the two endpoints of s
(if scaling the speeds up helps satisfy a negative U, justify endpoints
or use a conservative bound). A positive m certifies separation.

Maximize m over permitted tuples per galaxy and baseline, then across
galaxies per split, then over splits. Break ties by lexicographically
smallest galaxy, contrast number then radii. No Vobs or error columns
in search. Retain all best-per-galaxy records. Score only the two split
winners per baseline descriptively with the archived Vobs, e_Vobs.
No significance claims on SPARC. Verify control with a corrupted result.

## Prospective inference

Assume additive catalogue-speed bias at most delta per ring, joint errors
with zero-mean Gaussian marginals sigma_j <= sigma, arbitrary correlation.
For each baseline and direction use alpha=0.0125 (Bonferroni over four),
q(p,k)=Phi^-1(1-p/(2k)), k number of rings. Reject halo for M >
delta+q(alpha,k) sigma, reject both Wave branches for M <
m-delta-q(alpha,k) sigma. A failed systematic gate invalidates inference.
Bound power both ways at 90% via m > 2 delta +
[q(alpha,k)+q(0.1,k)] sigma. Tabulate required sigma at delta = 0,
0.5, 1 and 2 km/s and power bounds at sigma=0.5, 1, 2 and 5 km/s.
Report non-separation where applicable. No class-wide claims about
modified gravity, cold dark matter or discovery.
