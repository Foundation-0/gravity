# How the unexplained data respond: a scorecard for the six propositions

**Status:** research audit. Not a new theory and not a new fit of a model to raw data. Written by an AI agent (Claude Code) at the project owner's request, 8 December 2026. Not yet reviewed by a person. Companion to the [map](README.md), whose propositions P1 to P6 and checks it uses.

## 1. The question

The owner asked: if this concept were tried against the gaps that theoretical physics is working on, of the kind addressed in [arXiv:2611.34924](https://arxiv.org/abs/2611.34924), how do the observations that current theories cannot explain respond to the propositions?

Two different lists are involved, and they should be kept apart.

- **Gaps in theory.** The linked paper is one: a quantisation of gravity. It contains no observation that current theory fails to explain.
- **Observations without an agreed explanation.** Galaxy rotation and lensing without visible mass, the cluster mass discrepancy, the expansion-rate and growth tensions, early massive objects. This repository holds data for several of these.

## 2. First answer: nothing responds to the propositions as they stand

The map formalised P1 to P6 as identities of general relativity for static fields. Identities predict what general relativity predicts. Every anomaly in §5 is therefore exactly as anomalous under P1 to P6 as it was before: the first data column of the scorecard is the general-relativity column.

Data can only respond to a statement that differs from general relativity somewhere. The propositions contain three places where such a statement could be made. None of the three is derived from P1 to P6. Each is an added postulate, written here so that the data have something to answer.

## 3. Three departures

| | Postulate | What it amounts to |
|---|---|---|
| **D1. The medium responds.** | P3 as a mechanism. The clock-rate field obeys the flux law of `C-02`, and its exponent changes from `d_s = 0` to `d_s = 1` where the slope of clock rate falls to `a_0/c²`. | The phenomenology of modified Newtonian dynamics. |
| **D2. The scale is cosmic.** | P1 and P2 read at the horizon: `a_0/c²` is a fixed fraction of the horizon's own clock-rate slope, so `a_0 ∝ cH` at every epoch. | No free scale, and a scale that grows with redshift. |
| **D3. The pole ends space-time.** | P2 with P6: where clocks at rest stop there is matter–gravity and no space-time, so no interior. | Horizonless or surfaced compact objects. |

**D1 and D2 together already exist in print.** Verlinde (2017) proposes that matter displaces entropy from the dark-energy medium and that the medium's elastic response is the extra pull attributed to dark matter. The volume it removes is not fixed: it grows in proportion to radius, `V = 8πGMr/(3a_0)`, which is how it escapes the displacement wall of the map (§7 there). For a point mass the extra pull is `√(a_0 g_B/6)` with `a_0 = cH_0`. That is P3 as a mechanism, with the scale tied to the expansion rate. Its published tests are therefore the most direct record of how data respond to this idea, and they are used below.

## 4. One new computation: a scale with nothing fitted

D2 removes the one free number of D1. Check `F2` of the probe fixes the scale to `cH_0` over a published constant, fits nothing, and scores the 14 SPARC bin means (2,630 rotation points) held in `wave3_empirical_audit.py`, using that script's errors.

| Scale | `a_0` (10⁻¹⁰ m/s²) | Ratio to fitted | χ², 14 bins | rms residual |
|---|---:|---:|---:|---:|
| none: baryons with Newtonian gravity | | | `31,125` | |
| fitted (`C-08`) | `1.179` | `1.000` | `30.5` | `0.017 dex` |
| `cH_0/6` (Verlinde), `H_0 = 73.0` | `1.182` | `1.003` | `30.5` | `0.017 dex` |
| `cH_0/2π` (Milgrom), `H_0 = 73.0` | `1.129` | `0.957` | `37.2` | `0.019 dex` |
| `cH_0/6`, `H_0 = 67.4` | `1.091` | `0.926` | `51.4` | `0.021 dex` |
| `cH_0/2π`, `H_0 = 67.4` | `1.042` | `0.884` | `83.4` | `0.026 dex` |

The probe's own implementation reproduces the Wave 3 certificate values (`1.179`, `30.486`, `31125.1`).

Read with care.

- The bin errors are standard deviations divided by the square root of the number of points. They treat radii within one galaxy as independent and carry no systematic. The published fit of this relation gives the scale as `1.20 ± 0.02 (random) ± 0.24 (systematic)` (McGaugh, Lelli and Schombert 2016). All four tied scales sit inside that 20%. The χ² differences among the five lower rows, and the near-coincidence of the third row with the fit, are therefore not evidence for or against anything.
- The shape of the relation is the empirical one of McGaugh, Lelli and Schombert. Only the scale is tied. Verlinde's own formula has a different shape, and tested with that shape it matches the relation only if stellar mass-to-light ratios are cut to about 0.2 from the usual 0.5 (Lelli, McGaugh and Schombert 2017).
- The first row is baryons with Newtonian gravity. It is not the standard cosmological model, which fits each galaxy with a dark halo and its own parameters.
- Inverted through Milgrom's constant, the fitted scale reads `H_0 = 76 km/s/Mpc`, with the 20% systematic. It cannot tell 67 from 73.

`EMPIRICAL-FIT`, zero fitted parameters given the shape. This is Milgrom's coincidence (`C-07`, `C-18`) put to the bins; it is not new.

## 5. Scorecard

"As formalised" is general relativity with the visible matter only. Cells cite a probe check, a claim in [`CLAIMS.md`](../../CLAIMS.md), or a source in §9.

| Observation | As formalised | With D1 and D2 | Response |
|---|---|---|---|
| Galaxy rotation: one tight relation between visible mass and pull | fails, χ² = `31,125` | χ² = `30.5` with one fitted scale (`C-08`); `30.5` to `83` with the scale tied and nothing fitted (`F2`) | **Good** |
| Lensing around isolated galaxies, flat to 1 Mpc | no flat tail | flat tail, provided light receives both halves: offset `−0.004 ± 0.107 dex` against `+0.60` for one half (`F1`). Verlinde's prediction agreed with lensing in four mass bins with no free parameter (Brouwer et al. 2017) | **Good on the mean relation.** Early- and late-type galaxies of equal stellar mass differ by at least 6σ, which no medium law explains unless early types carry gas haloes as massive as their stars (Brouwer et al. 2021) |
| Growth of the scale with redshift, 79 galaxies at `0.33 < z < 1.44` | none | constant scale: factor `1.00`. Tied scale: `1.92`. Published central curves: `1.93` and `2.16` ([acceleration-evolution](../../acceleration-evolution/README.md)) | **Leans to D2.** No significance computed; raw data not recovered |
| Early massive black holes and galaxies (Labbé et al. 2023; Boylan-Kolchin 2023; `C-31`) | infall `385 Myr` in the `C-32` benchmark | `200 Myr` with a constant scale, `122 Myr` with a tied one | Right direction. A conditional benchmark, not a formation model |
| Rich galaxy clusters | fails | cores still short: mass ratios plateau at `3.7` to `4.2` (`C-22`); "roughly a factor of two" of missing mass remains under modified dynamics (Famaey and McGaugh 2012); Verlinde's formula is short by a factor of 2 to 6 at 100 to 200 kpc and close to agreement only near `R_500` (ZuHone and Sims 2019; Ettori et al. 2019) | **Bad in the cores** |
| Bullet Cluster: total mass displaced from the gas at 8σ (Clowe et al. 2006) | fails | not produced: the extra pull follows the visible matter, and most of that is the gas. Verlinde states the case is outside his formula | **Bad** |
| Acoustic peaks of the microwave background and growth of structure | identical to general relativity, which needs dark matter here | no prediction. Verlinde leaves cosmology outside his scope. The relativistic theory that does fit these data adds a field whose background behaves like dust (Skordis and Złośnik 2021) | **None** |
| Wide binary stars | Newtonian | a boost is predicted (`+18%` for the `C-07` function). One analysis prefers Newton at 19σ and excludes the boost at 16σ (Banik et al. 2024); two others report the boost, one at 10σ (Chae 2023; Hernandez 2023) | **Contested** |
| Solar System | passes | must switch off. Verlinde's weak-field formula misses planetary perihelia by seven orders of magnitude unless screened (Hees, Famaey and Bertone 2017) | A constraint, not a success |
| Expansion-rate tension, 5σ (Riess et al. 2022; Planck 2020) | silent | reads `H_0 = 76 ± 15` from galaxies: no discrimination (`F2`) | **None** |
| Evolving dark energy at 2.8σ to 4.2σ (DESI 2025); growth amplitude, now mixed (KiDS-Legacy agrees with Planck at 0.7σ, DES Y6 differs at 2.6σ) | silent | silent | **None** |
| Black-hole shadows and ringdown (D3) | identical | not separable: shadow sizes known to 9% to 17% (map, §11); no evidence of post-merger echoes (LIGO–Virgo–KAGRA 2025) | **None** |
| Quantisation of gravity (the linked paper) | classical, silent | silent | **None.** No observational handle |

## 6. What the pattern is

The response is the known response to modified Newtonian dynamics and to emergent gravity, because D1 and D2 are that phenomenology.

- **Where the data respond well** is the scale of single galaxies, in rotation and in lensing. The lensing success holds only for a medium that reaches light through both the clock half and the ruler half (map, R3 and R4), and it comes with an unexplained dependence on galaxy type.
- **Where they respond badly** is where modified dynamics is known to fall short: cluster cores, the Bullet Cluster, and the early universe. This repository repaired the cluster rows by adding a second, dust-like branch at the cosmic abundance (`C-23`, `C-26`, with `χ²/dof = 1.004` and no fitted parameter). Skordis and Złośnik's theory does the same for the microwave background. That branch is dark matter by another description. In the owner's language it would be the medium's own matter–gravity share. Nothing in P1 to P6 predicts its amount.
- **What D2 adds** is a scale with no free number and a prediction that it grows with the expansion rate. The one published sample that bears on the growth leans that way. The repository's own audit declines to attach a significance, and so does this note.
- **Where nothing responds:** the expansion-rate tension, evolving dark energy, the growth amplitude, black-hole interiors, and the quantisation of gravity. Most of these are questions about one pairing the map had not developed, matter with time; see [`MATTER_TIME.md`](MATTER_TIME.md), §5.

The propositions do not plug the gaps. They restate the galaxy-scale regularities without a force term, they inherit the cluster and cosmology failures of the phenomenology they restate, and they are silent on the tensions.

**One attempted derivation, and its failure.** D1 needs the pull to be the geometric mean of the Newtonian pull and the cosmic scale. P6 offers a candidate source: put the fall speed toward a mass, `c√(r_s/r)`, and the Hubble flow, `Hr`, on the same circle and add them as speeds, not as shares. The cross term is an inward pull `(cH/2)√(r_s/r)`. For the Wave 10 galaxy at 10 kpc that is `2.5 × 10⁻¹³ m/s²`. The galaxy relation asks for `6.4 × 10⁻¹¹ m/s²` beyond Newton there, 260 times more, and the cross term falls as `r^{−1/2}` where the data need `r^{−1}`. The simplest composition on the spectrum does not produce the galactic law. This is the note's own trial, computed in the probe's `force_free_numbers` block, and is unreviewed.

## 7. The theory gap and the linked paper

[arXiv:2611.34924](https://arxiv.org/abs/2611.34924) (V. Chandrasekaran, "An algebraic quantization of gravity from the null cone", an unrefereed preprint) proposes a background-independent quantisation of general relativity without matter, on intersecting null cones. It reports a finite-dimensional state space for a causal diamond of bounded size, with a discrete spectrum of areas, and derives the semiclassical Einstein equations at one loop as the low-energy limit. A search of its full text finds no dark matter, dark energy, galaxy, cosmological datum or experiment.

It bears on the scorecard in one way: its low-energy limit is Einstein's equations, so on every row above it predicts what the "as formalised" column predicts. Closing the quantum gap does not, by itself, touch the observational one.

The established result on the theory side that is closest to P1 is Jacobson's (1995). Einstein's equation follows from `δQ = T dS` applied to every local horizon, with entropy proportional to area. Heat is matter crossing the horizon, area is space, and the temperature of an accelerated observer is proportional to the slope of clock rate. That is the pairing of matter with space and of gravity with time, written as an equation of state. It is `N0`, and it is the strongest published support found here for reading the two pairs as counterparts.

Three resemblances between the linked paper and the map are recorded without weight (aletheia Law 5 gives shared vocabulary none):

- both take the null cone as primary. The map found that light reads only the ratio of ruler factor to clock rate, which is the cone;
- the paper bounds a clock reading to make a region's state space finite. The map's single variable is a clock rate;
- the paper counts the states of a bounded region and relates them to the area of its boundary. The map's pole is such a boundary (D3).

## 8. Experiments that would discriminate

1. **D2 against constant scale.** Recover the selected MUSE radial data and posteriors and run the protocol in [`INFERENCE.md`](../../acceleration-evolution/INFERENCE.md). Predicted shift of the baryonic Tully–Fisher intercept at fixed speed: `−0.25 dex` at `z = 1`, `−0.48 dex` at `z = 2`. This is the only row where the propositions say something constant-scale modified dynamics does not.
2. **Both halves in clusters.** Compare lensing and dynamical masses of the same clusters, as `F1` does for galaxies. A dust-like branch and a force-only medium differ here.
3. **Galaxy type.** A medium law is universal. The 6σ split between early and late types in lensing either has a baryonic cause (unseen gas) or counts against every row marked Good.
4. **Wide binaries.** A settled null result at the predicted level removes D1 at the scale where it has least freedom.
5. **Shadows below 5%.** The size at which a horizonless medium separates from a horizon (map, R6).

## 9. Sources

Checked on 8 December 2026 against arXiv records and full texts, with journal details from Crossref. Quoted numbers are from the arXiv versions.

- T. Jacobson, Phys. Rev. Lett. 75, 1260 (1995), arXiv:gr-qc/9504004.
- D. Clowe et al., Astrophys. J. 648, L109 (2006), arXiv:astro-ph/0608407.
- B. Famaey and S. S. McGaugh, Living Rev. Relativity 15, 10 (2012), arXiv:1112.3960, Sect. 6.6.4.
- S. S. McGaugh, F. Lelli and J. M. Schombert, Phys. Rev. Lett. 117, 201101 (2016), arXiv:1609.05917.
- E. P. Verlinde, SciPost Phys. 2, 016 (2017), arXiv:1611.02269, Eqs. 4.33 and 7.43, Sects. 7 and 8.
- M. M. Brouwer et al., Mon. Not. R. Astron. Soc. 466, 2547 (2017), arXiv:1612.03034.
- F. Lelli, S. S. McGaugh and J. M. Schombert, Mon. Not. R. Astron. Soc. 468, L68 (2017), arXiv:1702.04355.
- A. Hees, B. Famaey and G. Bertone, Phys. Rev. D 95, 064019 (2017), arXiv:1702.04358.
- S. Ettori et al., Astron. Astrophys. 621, A39 (2019), arXiv:1805.00035.
- J. A. ZuHone and J. R. Sims, Astrophys. J. 880, 145 (2019), arXiv:1905.03832.
- Planck Collaboration, Astron. Astrophys. 641, A6 (2020), arXiv:1807.06209.
- M. M. Brouwer et al., Astron. Astrophys. 650, A113 (2021), arXiv:2106.11677.
- C. Skordis and T. Złośnik, Phys. Rev. Lett. 127, 161302 (2021), arXiv:2007.00082.
- A. G. Riess et al., Astrophys. J. Lett. 934, L7 (2022), arXiv:2112.04510.
- K.-H. Chae, Astrophys. J. 952, 128 (2023), arXiv:2305.04613.
- X. Hernandez, Mon. Not. R. Astron. Soc. 525, 1401 (2023), arXiv:2304.07322.
- I. Labbé et al., Nature 616, 266 (2023), arXiv:2207.12446.
- M. Boylan-Kolchin, Nature Astronomy 7, 731 (2023), arXiv:2208.01611.
- I. Banik et al., Mon. Not. R. Astron. Soc. 527, 4573 (2024), arXiv:2311.03436.
- DESI Collaboration, Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738.
- A. H. Wright et al., Astron. Astrophys. 703, A158 (2025), arXiv:2503.19441. DES Collaboration, arXiv:2601.14559 (2026).
- LIGO Scientific, Virgo and KAGRA Collaborations, Phys. Rev. D 112, 084080 (2025), arXiv:2112.06861.
- V. Chandrasekaran, arXiv:2611.34924 (2026).

Not checked: spectroscopic follow-up of the Labbé et al. candidates, later replies in the wide-binary dispute, and the proportionality of an accelerated observer's temperature to the slope of clock rate, which is stated in §7 as a textbook result. Halenka and Miller (Phys. Rev. D 102, 084007, 2020) find Verlinde's formula excluded in cluster cores under nominal assumptions but not once profile systematics are allowed; the cluster row should be read with that reservation.

## 10. Reproduce

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check
python3 -I -B research/matter-gravity-spacetime-20261208/test_probe.py
```

`F1` and `F2` are the two checks that touch data. Both read their tables from the pinned `wave3_empirical_audit.py` through Python's syntax tree and never run that script. `F2` also reads three numbers from the pinned Wave 3 certificate as anchors. Every other number in §5 is quoted from a claim or study already in this repository, or from a source in §9.
