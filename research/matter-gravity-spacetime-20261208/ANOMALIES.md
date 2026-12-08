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
| **D2. The scale is cosmic.** | P1 and P2 read at the horizon: `a_0/c²` is the horizon's own clock-rate slope, `1/(2πR_H)`, so `a_0 = cH/2π` at every epoch. | No free scale, and a scale that grows with redshift. |
| **D3. The pole ends space-time.** | P2 with P6: where clocks at rest stop there is matter–gravity and no space-time, so no interior. | Horizonless or surfaced compact objects. |

## 4. One new computation: a scale with nothing fitted

D2 removes the one free number of D1. Check `F2` of the probe fixes `a_0 = cH_0/2π`, fits nothing, and scores the 14 SPARC bin means (2,630 rotation points) held in `wave3_empirical_audit.py`, using that script's errors.

| Scale | `a_0` (10⁻¹⁰ m/s²) | χ², 14 bins | rms residual |
|---|---:|---:|---:|
| none: baryons with Newtonian gravity | | `31,125` | |
| fitted (`C-08`) | `1.179` | `30.5` | `0.017 dex` |
| `cH_0/2π`, `H_0 = 73.0` | `1.129` | `37.2` | `0.019 dex` |
| `cH_0/2π`, `H_0 = 67.4` | `1.042` | `83.4` | `0.026 dex` |

The probe's own implementation reproduces the Wave 3 certificate values (`1.179`, `30.486`, `31125.1`).

Read with care.

- The bin errors are standard deviations divided by the square root of the number of points. They treat radii within one galaxy as independent and carry no systematic. The published fit of this relation quotes a systematic of about 20% on its scale (source check pending, §9). The two tied scales sit 4% and 12% below the fitted one, inside that systematic. The χ² differences between the three lower rows are therefore not evidence for or against anything.
- The shape of the relation is the empirical one of McGaugh, Lelli and Schombert (2016). D2 fixes the scale, not the shape.
- The first row is baryons with Newtonian gravity. It is not the standard cosmological model, which fits each galaxy with a dark halo and its own parameters.
- Inverted, the fitted scale reads `H_0 = 76 km/s/Mpc`, with the 20% systematic. It cannot tell 67 from 73.

`EMPIRICAL-FIT`, zero fitted parameters given the shape. This is Milgrom's coincidence (`C-07`, `C-18`) put to the bins; it is not new.

## 5. Scorecard

"As formalised" is general relativity with the visible matter only. Cells cite a probe check, a claim in [`CLAIMS.md`](../../CLAIMS.md), or a source in §9.

| Observation | As formalised | D1: medium responds | D2: scale tracks `H` | Response |
|---|---|---|---|---|
| Galaxy rotation: one tight relation between visible mass and pull | fails, χ² = `31,125` | χ² = `30.5`, one fitted scale (`C-08`) | χ² = `37` to `83`, nothing fitted (`F2`) | **Good** |
| Lensing around isolated galaxies, flat to 1 Mpc | no flat tail | flat tail, provided light receives both halves: offset `−0.004 ± 0.107 dex` against `+0.60` for one half (`F1`) | same | **Good**, for an equal-halves medium only |
| Growth of the scale with redshift, 79 galaxies at `0.33 < z < 1.44` | none | factor `1.00` | factor `1.92`; published central curves give `1.93` and `2.16` ([acceleration-evolution](../../acceleration-evolution/README.md)) | **Leans to D2.** No significance computed; raw data not recovered |
| Early massive black holes and galaxies | infall `385 Myr` in the `C-32` benchmark | `200 Myr` | `122 Myr` | Right direction. A conditional benchmark, not a formation model |
| Rich galaxy clusters | fails | still short: core mass ratios plateau at `3.7` to `4.2` (`C-22`). | same | **Bad** |
| Bullet Cluster: lensing mass displaced from the gas | fails | not produced: the extra pull follows the visible matter, and most of that is the gas (`C-04` cites the observation) | same | **Bad** |
| Acoustic peaks of the microwave background and growth of structure | identical to general relativity, which needs dark matter here | no prediction. | every perturbation lies below the scale at every epoch; no prediction | **None** |
| Wide binary stars | Newtonian | a boost is predicted (`+18%` for the `C-07` function). `C-07` records that the Gaia results remain debated. | same | **Contested** |
| Solar System | passes | must switch off. | same | A constraint, not a success |
| Expansion-rate tension | silent | silent | reads `H_0 = 76 ± 15` from galaxies: no discrimination (`F2`) | **None** |
| Evolving dark energy, growth-amplitude tension | silent | silent | silent | **None**. |
| Black-hole shadows and ringdown (D3) | identical | | | **None.** Shadow sizes are known to 9% to 17% (map, §11). |
| Quantisation of gravity (the linked paper) | classical, silent | | | **None.** No observational handle |

## 6. What the pattern is

The response is the known response to modified Newtonian dynamics, because D1 is that phenomenology.

- **Where the data respond well** is the scale of single galaxies, in rotation and in lensing. The lensing success holds only for a medium that reaches light through both the clock half and the ruler half (map, R3 and R4).
- **Where they respond badly** is where modified dynamics is known to fall short: clusters, the Bullet Cluster, and the early universe. This repository repaired the cluster rows by adding a second, dust-like branch at the cosmic abundance (`C-23`, `C-26`, with `χ²/dof = 1.004` and no fitted parameter). That branch is dark matter by another description. In the owner's language it would be the medium's own matter–gravity share. Nothing in P1 to P6 predicts its amount.
- **What D2 adds** to that pattern is a scale with no free number and a prediction that it grows with the expansion rate. The one published sample that bears on it leans that way. The repository's own audit declines to attach a significance, and so does this note.
- **Where nothing responds:** the expansion-rate tension, evolving dark energy, the growth amplitude, black-hole interiors, and the quantisation of gravity.

The propositions do not plug the gaps. They restate the galaxy-scale regularities without a force term, they inherit the cluster and cosmology failures of the phenomenology they restate, and they are silent on the tensions.

**One attempted derivation, and its failure.** D1 needs the pull to be the geometric mean of the Newtonian pull and the cosmic scale. P6 offers a candidate source: put the fall speed toward a mass, `c√(r_s/r)`, and the Hubble flow, `Hr`, on the same circle and add them as speeds, not as shares. The cross term is an inward pull `(cH/2)√(r_s/r)`. For the Wave 10 galaxy at 10 kpc that is `2.5 × 10⁻¹³ m/s²`. The galaxy relation asks for `6.4 × 10⁻¹¹ m/s²` beyond Newton there, 260 times more, and the cross term falls as `r^{−1/2}` where the data need `r^{−1}`. The simplest composition on the spectrum does not produce the galactic law. This is the note's own trial, computed in the probe's `force_free_numbers` block, and is unreviewed.

## 7. The linked paper

[arXiv:2611.34924](https://arxiv.org/abs/2611.34924) (V. Chandrasekaran, "An algebraic quantization of gravity from the null cone") proposes a background-independent quantisation of vacuum general relativity on intersecting null cones. Its abstract reports a finite-dimensional state space for a causal diamond of bounded size, the area law for the entropy of marginally trapped surfaces, and the semiclassical Einstein equations as the low-energy limit. It treats gravity without matter.

It bears on the scorecard in one way: its low-energy limit is Einstein's equations, so on every row above it predicts what the "as formalised" column predicts. Theories that close the quantum gap do not, by doing so, touch the observational one.

Three resemblances to the map are recorded without weight (aletheia Law 5 gives shared vocabulary none):

- both take the null cone as primary. The map found that light reads only the ratio of ruler factor to clock rate, which is the cone;
- the paper bounds a clock reading to make a region's state space finite. The map's single variable is a clock rate;
- the paper counts states on trapped surfaces. That is the map's pole, and D3.

## 8. Experiments that would discriminate

1. **D2 against constant scale.** Recover the selected MUSE radial data and posteriors and run the protocol in [`INFERENCE.md`](../../acceleration-evolution/INFERENCE.md). Predicted shift of the baryonic Tully–Fisher intercept at fixed speed: `−0.25 dex` at `z = 1`, `−0.48 dex` at `z = 2`. This is the only row where the propositions say something constant-scale modified dynamics does not.
2. **Both halves in clusters.** Compare lensing and dynamical masses of the same clusters, as `F1` does for galaxies. A dust-like branch and a force-only medium differ here.
3. **Wide binaries.** A settled null result at the predicted level removes D1 at the scale where it has least freedom.
4. **Shadows below 5%.** The size at which a horizonless medium separates from a horizon (map, R6).

## 9. Sources

This revision cites only material already in this repository (claims `C-02` to `C-32`, the acceleration-evolution study, the map and its probe) and the abstract of the linked paper, read on 8 December 2026. Outside literature for the cluster, wide-binary, microwave-background, tension and horizon rows is being checked against its sources and will be added with citations; until then those rows rest on the repository's own records.

## 10. Reproduce

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check
python3 -I -B research/matter-gravity-spacetime-20261208/test_probe.py
```

`F1` and `F2` are the two checks that touch data. Both read their tables from the pinned `wave3_empirical_audit.py` through Python's syntax tree and never run that script. `F2` also reads three numbers from the pinned Wave 3 certificate as anchors. Every other number in §5 is quoted from a claim or study already in this repository, or from a source in §9.
