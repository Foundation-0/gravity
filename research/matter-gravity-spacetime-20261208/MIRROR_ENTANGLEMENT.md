# The mirror and entanglement

**Status:** research map. Not a new theory. Written by an AI agent (Claude Code) at the project owner's request, 8 December 2026. Not yet reviewed by a person. Companion to the [map](README.md) and the note on [counterparts](COUNTERPARTS.md); it uses their propositions and the same probe. The exact checks are of a published state in a finite model. They do not derive that state from a field theory.

## 1. The question

Two results of this project look alike.

- **The mirror.** Inverting through a horizon leaves every length the same and reverses the clock rate (check `E4`, [counterparts note](COUNTERPARTS.md)).
- **The record.** An observer does not destroy a wave's continuity. It moves it into the pair of particle and observer, which is entanglement (`Foundation-0/continuum`, `studies/observer-capture-double-slit`).

The counterparts note recorded this as a resemblance with no typed map behind it. This note asks whether there is one. The link can be claimed at three strengths.

| | Claim | Standing |
|---|---|---|
| **A** | Quantum fields on the two sides are entangled. One side alone is warm; the pair is a single pure state. | Established for fields |
| **B** | The amount of entanglement is the area of the mirror's fixed surface, a quarter of it in Planck units. | Established as black-hole thermodynamics; as a count of entanglement, shown only in special settings |
| **C** | The connection between the two sides *is* the entanglement, and nothing else. | Conjecture |

## 2. Result in brief

- **At strength A the link is a typed map, not a resemblance.** One mode on each side of the mirror is in the same state as a double slit whose observer holds a perfect record. The two repositories' verifiers return the same fractions for it (check `E7`).
- **One side's heat is the other side's record.** The temperature is the slope of the clock rate at the mirror, over `2π` (check `E8`).
- **The pair stands still only if the far side's clock runs backward** (check `E6`). That is the sign reversal of `E4`, now as a statement about a state.
- **The two analogies of the counterparts note are two properties of this one state.** It is fixed by the reflection (mirror partners), and on one clock the far side's mass counts as `−m`, so the books across the mirror sum to zero (opposite charges).
- **Mass is a time quantity multiplied by a space quantity.** On the mirror, mass equals clock-rate slope times area over `4π`, which is twice temperature times entropy (check `E8`). This is P1 as an exact equation.
- **Energy added on one side is entanglement added between the sides**, at the rate set by the temperature (check `N13`).
- **Nothing crosses the mirror without a message** (check `E7`). With one, what returns is exactly the record share.
- **Strength C fails as a one-to-one statement.** The pair can change while the amount of entanglement stays exactly the same (check `E6`).

Every mechanism is `N0` ([§11](#11-novelty-and-sources)).

## 3. The dictionary

| Double slit (continuum study) | Mirror (this map) |
|---|---|
| the particle's two paths | a mode on this side, empty or occupied |
| the observer | the same mode on the far side |
| transmitted amplitude `t` | square root of the mode's Boltzmann factor |
| a perfect record | the far mode is occupied exactly when the near one is |
| wave share | interference between empty and occupied on one side: none |
| amplitude share | imbalance between empty and occupied |
| record share | what the far side holds |
| sorting by a reading of the record returns the fringes | sorting by a reading of the far side returns the coherence |
| the unsorted pattern never changes | nothing done on the far side shows on the near side |
| a clock carried on both paths is an observer | the far side is a clock running backward |

The map is between states. The pair `|0,0⟩ + t|1,1⟩` is the double-slit study's joint state with transmission `t` and detector overlap zero, entry for entry.

### The ledger

Check `E7`, exact. The record share is computed here from the far side's own state, as twice its lack of purity. The double-slit verifier computes it from what the near side lost. They agree in all five cases.

| Boltzmann factor `t²` | Wave | Amplitude | Record |
|---|---:|---:|---:|
| `0` (energy far above the temperature) | `0` | `1` | `0` |
| `1/16` | `0` | `225/289` | `64/289` |
| `1/4` | `0` | `9/25` | `16/25` |
| `9/16` | `0` | `49/625` | `576/625` |
| `1` (energy far below the temperature) | `0` | `0` | `1` |

For a mode of energy `E` at temperature `T` the record share is `1/cosh²(E/2kT)`. It is one half at `E = 1.76 kT` and `0.79` at `E = kT`. Modes well below the temperature are almost entirely record; modes well above it are almost entirely this side's own.

So the heat an observer finds beside a horizon is not a second ingredient. It is the record share of the ledger, held by the far side.

## 4. One state, three properties

Check `E6`, exact, on a ladder of three levels on each side. The state is `Σ tⁿ |n, n⟩` with `t = 1/2`: the amplitude of each level is the square root of its Boltzmann weight. This is the published state for a horizon (Israel 1976; for the two wedges of flat space-time it is a theorem, Bisognano and Wichmann 1975, 1976).

- **Warm on one side.** Either side alone has weights `1 : 1/4 : 1/16`, a thermal state, with no interference between levels.
- **Still only with the far clock reversed.** Run both clocks forward and the pair changes. Run the far one backward and nothing changes at all.
- **Fixed by the reflection.** Exchanging the sides and taking complex conjugates returns the same state. The reflection carries every operation on the near side to one on the far side that commutes with all near operations.
- **The reflection is the adjoint.** The reflection, applied after the square root of the state's own weighting, turns each near operation acting on the pair into its adjoint. This is the structure Witten's review (2018) describes for the wedges, where the weighting is `exp(−2πK)` with `K` the boost and the reflection is `CRT`.

The negative controls each break one piece: a far clock that runs forward, a reflection without the exchange, one without the conjugate, and the weighting to the wrong power.

### Opposite charges and mirror partners at once

Check `E8`, exact. Through any sphere outside the mirror, the mass read from time (the flux of the clock-rate slope, [matter–time note](MATTER_TIME.md), F2) is `m`. Through the image sphere on the far side, counted on the same clock, it is `−m`.

On its own clock the far side has mass `+m` and attracts. Counted on this side's clock it enters with the opposite sign. So the far side is the opposite charge the [counterparts note](COUNTERPARTS.md) could not find, and it is so only because its time is reversed. The two analogies were one statement.

The stillness under one forward and one backward clock has the form of the constraint in Page and Wootters's account of time (matter–time note): a whole that does not change, within which one part keeps time for the other. That is a resemblance of form. Here the far side is not available to a near observer as a clock.

## 5. Mass on the mirror

Check `E8`, exact, in the chart of `E4`, with `G = c = ħ = k = 1`.

| Quantity on the fixed surface | Value |
|---|---|
| Slope of the clock rate with proper distance (surface gravity `κ`) | `1/(4m)` |
| Area `A` | `16π m²` |
| Slope times area over `4π` | `m` |
| Temperature `T = κ/2π` | `1/(8π m)` |
| Entropy `S = A/4` | `4π m²` |
| `2TS` | `m` |
| `T dS / dm` | `1` |

- **Mass is the flux of the clock-rate slope.** It is the same through every sphere, and on the mirror it reads `κA/4π`.
- **Mass is twice temperature times entropy.** Temperature is a time quantity, the slope of clock rate. Entropy is a space quantity, an area.
- **The quarter is forced.** Once the temperature is the slope over `2π`, any other share of the area breaks both `m = 2TS` and `dm = T dS` (negative control).

This is the exact form of P1 on the mirror: matter on one side of the equation, a slope of time multiplied by an extent of space on the other.

| | One solar mass |
|---|---:|
| Temperature | `6.2 × 10⁻⁸ K` |
| Entropy | `1.0 × 10⁷⁷ k` |
| Time for one thermal cycle, `ħ/kT` | `1.2 × 10⁻⁴ s` |

For an observer held at the Earth's surface acceleration the corresponding temperature is `4.0 × 10⁻²⁰ K`.

## 6. Energy and entanglement

Check `N13`, numerical, on a ladder of four levels with Boltzmann factor `1/4`.

- **First order.** Change the one-sided state a little. Its entropy changes by its energy change over the temperature. The ratio of the two is `1.066` for a step of `10⁻³` and `1.0066` for `10⁻⁴`.
- **Second order.** The shortfall is never negative and matches the standard second-order term to `0.13%` and `0.014%`.
- **Negative control.** With the temperature doubled or halved the ratio is nowhere near one.

Set this beside §5. On the state: `δE = T δS`. On the geometry: `dm = T dS`, with `S` a quarter of the area. If the entropy of the state is that quarter of the area (strength B), these are one equation. Jacobson (1995) ran the argument in that direction for every local horizon and obtained Einstein's equation ([scorecard](ANOMALIES.md) §7).

For P6 this is the strongest reading available. Gravity's field equation is then not a separate law. It is the statement that the record held across every small mirror stays in balance with the energy that crosses it.

## 7. What crosses the mirror

Check `E7`, exact.

- **Nothing, unaided.** A quarter-turn of phase, an exchange of levels and a rotation applied on the far side each leave the near side's state exactly as it was.
- **With a reading, the record share.** Sort the near side by a reading of the far side taken across its levels. Two piles of equal size appear. Each has a wave share equal to the record share, with fringes of opposite sign. Added together they cancel.
- **With the wrong reading, nothing.** Sorted by which level the far side is in, neither pile has any coherence.

This is the eraser of the double-slit study, on the mirror. The sorting needs the far side's reading to be brought across by ordinary means. The bridge between the two sides carries nothing by itself.

## 8. Where the identification stops

- **The amount of entanglement does not fix the pair.** In `E6`, running both clocks forward changes the pair, and breaks its symmetry under the reflection, while each side alone stays exactly as it was. Whatever changes is not measured by entanglement.
- **A real black hole has one side.** One formed by collapse has no second sheet. Any partner of its radiation must be found elsewhere.
- **The area is a count only with gravity.** For ordinary fields the entanglement across a surface grows with its area, but with a coefficient that depends on the shortest distance allowed.
- **No experiment reaches it.** The temperatures of §5 are far below anything measurable.

Published work on each of these points is being source-checked and will be added to §11.

## 9. What this does to the propositions

| Proposition | Before | With the link |
|---|---|---|
| P1, the two pairs are counterparts | matter pairs with space, gravity with time, at equal strength | on the mirror, mass equals a slope of time multiplied by an area of space, exactly |
| P2, each exists in the absence of the other | the rule for the two sides of a mirror | each side alone is the pair with the other left unread: a warm state |
| P6, no separate force term | every force-language quantity is a function of clock rate | the field equation is a balance of record against energy, if strength B holds |
| P7, the two analogies | each holds in part; neither as two kinds of stuff | both are properties of one state |
| The double-slit proposal | an observer captures amplitude or a record | a horizon is an observer whose record cannot be read from this side |

## 10. Tests that bear on it

- **The partner correlations.** Strength A predicts that what leaves a horizon is correlated with a partner on the other side. No astrophysical horizon allows the comparison.
- **The temperature.** The values of §5 are the prediction. Their size is the obstacle.
- **The quarter.** `E8` shows the quarter follows from the temperature. It does not show that the entropy counts entanglement.

## 11. Novelty and sources

**`N0` throughout.** The warm state of one side is Unruh's and Hawking's, the pair state Israel's, the reflection Bisognano and Wichmann's, the bridge-as-entanglement conjecture Maldacena and Susskind's, the field equation from `δQ = T dS` Jacobson's. This note's own contributions, all unreviewed, are the dictionary of §3 with its replay between the two repositories, the reading of the two analogies as two properties of one state, and the reading of the mass formula as P1.

Checked on 8 December 2026 for the counterparts note, the scorecard and the matter–time note, and used here as checked there:

- A. Einstein and N. Rosen, Phys. Rev. 48, 73 (1935). Abstract.
- J. J. Bisognano and E. H. Wichmann, J. Math. Phys. 16, 985 (1975) and 17, 303 (1976). Abstracts.
- S. W. Hawking, Commun. Math. Phys. 43, 199 (1975). Text, p. 202, from a scan of the article.
- W. Israel, Phys. Lett. A 57, 107 (1976). Abstract.
- W. G. Unruh, Phys. Rev. D 14, 870 (1976). Abstract.
- D. N. Page and W. K. Wootters, Phys. Rev. D 27, 2885 (1983). Abstract.
- T. Jacobson, Phys. Rev. Lett. 75, 1260 (1995), arXiv:gr-qc/9504004.
- J. Maldacena and L. Susskind, Fortschr. Phys. 61, 781 (2013), arXiv:1306.0533. Text.
- E. Witten, Rev. Mod. Phys. 90, 045003 (2018), arXiv:1803.04993, §5. Text.

This revision cites nothing else from outside the project. The outside results it states without citation are textbook physics: the temperature as the slope over `2π`, the entropy as a quarter of the area, the mass formula and the first law of §5, the first law of §6 and its second-order term, and the four points of §8. Their sources are being checked and will be added.

## 12. Reproduce

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check
python3 -I -B research/matter-gravity-spacetime-20261208/test_probe.py
```

`E6`, `E7` and `E8` are exact rational arithmetic, with complex numbers held as pairs of fractions. `N13` is `float64`; its second-order ratio is a small difference of logarithms and is stored to six places.

Optional replay of `E7` against the double-slit study's own ledger, given a checkout of `Foundation-0/continuum`:

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check --continuum-root ../continuum
```

On 8 December 2026, against continuum at `42781e9`, the replay printed `PASS continuum parity {"cases": 5, "shares_match": true}`. It is not wired into CI.

Negative controls show that `E6` fails with the far clock running forward, with a reflection lacking the exchange or the conjugate, and with the weighting to the wrong power; `E7` when the far side's share is left out of the ledger; `E8` when the entropy is any share of the area but a quarter, and when the clock-rate slope is given its weak-field value; `N13` when the temperature is doubled or halved.
