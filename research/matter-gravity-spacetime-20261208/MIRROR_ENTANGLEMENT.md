# The mirror and entanglement

**Status:** research map. Not a new theory. Written by an AI agent (Claude Code) at the project owner's request, 8 December 2026. Not yet reviewed by a person. Companion to the [map](README.md) and the note on [counterparts](COUNTERPARTS.md); it uses their propositions and the same probe. The exact checks are of a published state in a finite model. They do not derive that state from a field theory.

## 1. The question

Two results of this project look alike.

- **The mirror.** Inverting through a horizon leaves every length the same and reverses the clock rate (check `E4`, [counterparts note](COUNTERPARTS.md)).
- **The record.** An observer does not destroy a wave's continuity. It moves it into the pair of particle and observer, which is entanglement (`Foundation-0/continuum`, `studies/observer-capture-double-slit`).

The counterparts note recorded this as a resemblance with no typed map behind it. This note asks whether there is one. The link can be claimed at three strengths.

| | Claim | Standing |
|---|---|---|
| **A** | Quantum fields on the two sides are entangled. One side alone is warm; the pair is a single pure state. | Established for fields (Unruh 1976; Bisognano and Wichmann 1975, 1976; Israel 1976) |
| **B** | The amount of entanglement is the area of the mirror's fixed surface, a quarter of it in Planck units. | Established as black-hole thermodynamics (Bekenstein 1973; Hawking 1975). As a count of entanglement it is a proposal for one class of theories (Ryu and Takayanagi 2006) |
| **C** | The connection between the two sides *is* the entanglement, and nothing else. | Conjecture (Van Raamsdonk 2010; Maldacena and Susskind 2013) |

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

Check `E6`, exact, on a ladder of three levels on each side. The state is `Σ tⁿ |n, n⟩` with `t = 1/2`: the amplitude of each level is the square root of its Boltzmann weight. This is the published state for a horizon: Maldacena and Susskind (2013), Eq. 2.1, who credit the description to Israel (1976). For the two wedges of flat space-time it is Eq. 3.22 of Harlow's review (2016).

- **Warm on one side.** Either side alone has weights `1 : 1/4 : 1/16`, a thermal state, with no interference between levels.
- **Still only with the far clock reversed.** Run both clocks forward and the pair changes. Run the far one backward and nothing changes at all. This is published: Maldacena and Susskind's Eqs. 2.2 and 2.3, and Hartman and Maldacena (2013) for the black hole.
- **Fixed by the reflection.** Exchanging the sides and taking complex conjugates returns the same state. The reflection is a plain exchange because every amplitude here is positive (Witten 2018, Eq. 4.27). The reflection carries every operation on the near side to one on the far side that commutes with all near operations.
- **The reflection is the adjoint.** The reflection, applied after the square root of the state's own weighting, turns each near operation acting on the pair into its adjoint. This is the structure of Witten's review (2018): Eqs. 3.1, 3.10 and 4.26 in general, and Eqs. 5.8 and 5.10 for the wedges, where the weighting is `exp(−2πK)` with `K` the boost and the reflection is `CRT`. He notes that the boost of one wedge alone is a formal object, not a well-defined operator.

The negative controls each break one piece: a far clock that runs forward, a reflection without the exchange, one without the conjugate, and the weighting to the wrong power.

### Opposite charges and mirror partners at once

Check `E8`, exact. Through any sphere outside the mirror, the mass read from time (the flux of the clock-rate slope, [matter–time note](MATTER_TIME.md), F2) is `m`. Through the image sphere on the far side, counted on the same clock, it is `−m`.

On its own clock the far side has mass `+m` and attracts. Counted on this side's clock it enters with the opposite sign. So the far side is the opposite charge the [counterparts note](COUNTERPARTS.md) could not find, and it is so only because its time is reversed. The two analogies were one statement.

The stillness under one forward and one backward clock has the form of the constraint in Page and Wootters's account of time (matter–time note): a whole that does not change, within which one part keeps time for the other. That is a resemblance of form. Here the far side is not available to a near observer as a clock.

Two published results sit close to this.

- **A state fixes its own time.** Connes and Rovelli (1994) propose that the flow a state generates on one side is that side's physical time. Applied to a wedge of flat space-time, it returns Unruh's temperature.
- **An entropy needs an observer, and the observer is a clock.** For the horizon of an expanding universe, Chandrasekaran, Longo, Penington and Witten (2023) find a sensible algebra of observables, and with it an entropy, only once an observer is included. Their observer "consists only of a clock". The double-slit study reached a clock as observer from the other direction (`OC-05`).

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
- **The quarter is forced.** Once the temperature is the slope over `2π`, any other share of the area breaks both `m = 2TS` and `dm = T dS` (negative control). This is how the quarter was found: Bekenstein (1973) proposed an entropy proportional to area with a different constant, and Hawking's temperature fixed it (as told in Page's review).

Each row is published. The temperature and the quarter are Hawking's (1975, 1976). The relation `dm = T dS` is the first law of Bardeen, Carter and Hawking (1973). The relation `m = κA/4π` is Smarr's mass formula (1973) for a hole without spin or charge. The cycle time is the period in imaginary time that makes the geometry smooth at the horizon (Gibbons and Hawking 1977).

This is the exact form of P1 on the mirror: matter on one side of the equation, a slope of time multiplied by an extent of space on the other.

| | One solar mass |
|---|---:|
| Temperature | `6.2 × 10⁻⁸ K` |
| Entropy | `1.0 × 10⁷⁷ k` |
| Time for one thermal cycle, `ħ/kT` | `1.2 × 10⁻⁴ s` |

For an observer held at the Earth's surface acceleration the corresponding temperature is `4.0 × 10⁻²⁰ K`.

These follow from the published formulae. Published statements of the values themselves are orders of magnitude only and do not agree with each other: `10⁻⁷ K` in recent reviews, `10⁻⁶ K` in Hawking's 1975 abstract, and an entropy "of order `10⁷⁸`".

## 6. Energy and entanglement

Check `N13`, numerical, on a ladder of four levels with Boltzmann factor `1/4`.

- **First order.** Change the one-sided state a little. Its entropy changes by its energy change over the temperature. The ratio of the two is `1.066` for a step of `10⁻³` and `1.0066` for `10⁻⁴`.
- **Second order.** The shortfall is never negative and matches the standard second-order term to `0.13%` and `0.014%`.
- **Negative control.** With the temperature doubled or halved the ratio is nowhere near one.

Set this beside §5. On the state: `δE = T δS`. On the geometry: `dm = T dS`, with `S` a quarter of the area. If the entropy of the state is that quarter of the area (strength B), these are one equation. Jacobson (1995) ran the argument in that direction for every local horizon and obtained Einstein's equation ([scorecard](ANOMALIES.md) §7).

The first-order relation on the state is that of Blanco, Casini, Hung and Myers (2013). In theories where the quarter-of-area rule holds, demanding it for every ball is equivalent to Einstein's equation linearised about empty space (Lashkari, McDermott and Van Raamsdonk 2014; Faulkner et al. 2014). Jacobson (2016) states the same for small balls in general; the [equilibrium note](EQUILIBRIUM.md) §6 checks that case.

For P6 this is the strongest reading available. Gravity's field equation is then not a separate law. It is the statement that the record held across every small mirror stays in balance with the energy that crosses it.

## 7. What crosses the mirror

Check `E7`, exact.

- **Nothing, unaided.** A quarter-turn of phase, an exchange of levels and a rotation applied on the far side each leave the near side's state exactly as it was.
- **With a reading, the record share.** Sort the near side by a reading of the far side taken across its levels. Two piles of equal size appear. Each has a wave share equal to the record share, with fringes of opposite sign. Added together they cancel.
- **With the wrong reading, nothing.** Sorted by which level the far side is in, neither pile has any coherence.

This is the eraser of the double-slit study, on the mirror. The sorting needs the far side's reading to be brought across by ordinary means. The bridge between the two sides carries nothing by itself.

The published counterparts:

- **The bridge cannot be crossed.** Fuller and Wheeler (1962) showed that no signal can be sent through it: the throat pinches off in a finite time.
- **The two facts are tied together.** Maldacena and Susskind note that entanglement sends no signal and the bridge passes none, and that "these two effects are actually connected". They assume the bridge stays uncrossable; if it did not, they say, their conjecture would be wrong.
- **With a link between the sides it can be crossed.** Gao, Jafferis and Wall (2017) show that coupling the two sides opens the bridge. Maldacena, Stanford and Yang (2017) describe the crossing as a teleportation protocol. That is the sorting above: a reading carried across by ordinary means.
- **One experiment is disputed.** A nine-qubit processor was reported to show such dynamics (Jafferis et al. 2022). A published comment argues the small model lacks the features of gravity (Kobrin, Schuster and Yao 2025), and the authors have replied.

## 8. Where the identification stops

- **The amount of entanglement does not fix the pair.** In `E6`, running both clocks forward changes the pair, and breaks its symmetry under the reflection, while each side alone stays exactly as it was. Whatever changes is not measured by entanglement. Susskind (2016) makes this point about the bridge: it keeps growing long after the entanglement has stopped, and he proposes that its size tracks the complexity of the state. Marolf and Polchinski (2013) argue further that generic highly entangled states have no smooth bridge at all.
- **A real black hole has one side.** One formed by collapse has no second sheet. Any partner of its radiation must be found elsewhere. Maldacena and Susskind suggest the radiation itself plays the far side, and call that picture speculative. A late quantum cannot be fully entangled both with its partner inside and with the earlier radiation (Almheiri et al. 2013). Calculations find part of the interior encoded in the radiation once the radiation is the larger system (Page 1993 for when; Penington 2020; Almheiri et al. 2019 in a two-dimensional model, who add that this does not resolve the paradox).
- **The area is a count only with gravity.** For ordinary fields the entanglement across a surface grows with its area, but with a coefficient that depends on the shortest distance allowed (Bombelli et al. 1986; Srednicki 1993).
- **No experiment reaches it.** The temperatures of §5 are far below anything measurable. The nearest test is in a fluid that flows faster than its own sound, where a horizon for sound forms. Steinhauer (2016) reported correlated partners on its two sides, and Muñoz de Nova et al. (2019) a thermal spectrum at the temperature the slope predicts. The first result is disputed in print (Leonhardt 2018, with a reply).
- **That experiment does not follow the ledger of §3.** It reports entanglement for the high-energy pairs and none for the low-energy ones, under a stated assumption. The ideal pair state gives the low-energy pairs the largest record share. This note does not model the experiment.

## 9. What this does to the propositions

| Proposition | Before | With the link |
|---|---|---|
| P1, the two pairs are counterparts | matter pairs with space, gravity with time, at equal strength | on the mirror, mass equals a slope of time multiplied by an area of space, exactly |
| P2, each exists in the absence of the other | the rule for the two sides of a mirror | each side alone is the pair with the other left unread: a warm state |
| P6, no separate force term | every force-language quantity is a function of clock rate | the field equation is a balance of record against energy, if strength B holds |
| P7, the two analogies | each holds in part; neither as two kinds of stuff | both are properties of one state |
| The double-slit proposal | an observer captures amplitude or a record | a horizon is an observer whose record cannot be read from this side |

## 10. Tests that bear on it

- **The partner correlations.** Strength A predicts that what leaves a horizon is correlated with a partner on the other side. No astrophysical horizon allows the comparison; the sound-horizon experiments of §8 are the only ones so far.
- **The temperature.** The values of §5 are the prediction. Their size is the obstacle.
- **The quarter.** `E8` shows the quarter follows from the temperature. It does not show that the entropy counts entanglement.

## 11. Novelty and sources

**`N0` throughout.** The warm state of one side is Unruh's and Hawking's, the pair state Israel's, the reflection Bisognano and Wichmann's, the bridge-as-entanglement conjecture Van Raamsdonk's and Maldacena and Susskind's, the field equation from `δQ = T dS` Jacobson's. The source check moved two results of this note from "computed here" to "published": that the pair stands still only with the far clock reversed (Maldacena and Susskind), and that entanglement alone does not fix the pair (Susskind). This note's own contributions, all unreviewed, are the dictionary of §3 with its replay between the two repositories, the reading of the two analogies as two properties of one state, and the reading of the mass formula as P1.

Checked on 8 December 2026. "Text" means the primary text was read; "abstract" means the publisher's abstract or an index record of it. Physical Review and Springer pages refused automated access, so their papers were read as abstracts or through the later accounts named.

- A. Einstein and N. Rosen, Phys. Rev. 48, 73 (1935). Abstract.
- R. W. Fuller and J. A. Wheeler, Phys. Rev. 128, 919 (1962). Abstract.
- J. D. Bekenstein, Phys. Rev. D 7, 2333 (1973). Abstract. His constant was not a quarter; that from D. N. Page, New J. Phys. 7, 203, arXiv:hep-th/0409024, text.
- J. M. Bardeen, B. Carter and S. W. Hawking, Commun. Math. Phys. 31, 161 (1973). Abstract; the formula from R. M. Wald, Living Rev. Relativ. 4, 6, arXiv:gr-qc/9912119, Eq. 5, text.
- L. Smarr, Phys. Rev. Lett. 30, 71 (1973). Abstract, which does not show the formula. The static form from Kastor, Ray and Traschen, Class. Quantum Grav. 26, 195011, arXiv:0904.2765, Eq. 7, text. No source was found that states `m = κA/4π = 2TS` for this case word for word; it is a one-line special case.
- J. J. Bisognano and E. H. Wichmann, J. Math. Phys. 16, 985 (1975) and 17, 303 (1976). Abstracts.
- S. W. Hawking, Commun. Math. Phys. 43, 199 (1975), abstract and p. 202; Phys. Rev. D 13, 191 (1976), abstract.
- W. Israel, Phys. Lett. A 57, 107 (1976). Abstract.
- W. G. Unruh, Phys. Rev. D 14, 870 (1976). Abstract.
- G. W. Gibbons and S. W. Hawking, Phys. Rev. D 15, 2752 (1977). Abstract. The period and the smoothness condition from S. F. Ross, arXiv:hep-th/0502195, and S. Carlip, arXiv:1410.1486, texts; both also credit Gibbons and Perry (1978).
- D. N. Page and W. K. Wootters, Phys. Rev. D 27, 2885 (1983). Abstract.
- L. Bombelli, R. K. Koul, J. Lee and R. D. Sorkin, Phys. Rev. D 34, 373 (1986). Abstract.
- D. N. Page, Phys. Rev. Lett. 71, 3743 (1993), arXiv:hep-th/9306083. Text.
- M. Srednicki, Phys. Rev. Lett. 71, 666 (1993), arXiv:hep-th/9303048. Text.
- A. Connes and C. Rovelli, Class. Quantum Grav. 11, 2899 (1994), arXiv:gr-qc/9406019, §3.1 and §4.3. Text.
- T. Jacobson, Phys. Rev. Lett. 75, 1260 (1995), arXiv:gr-qc/9504004; Phys. Rev. Lett. 116, 201101 (2016), arXiv:1505.04753, text.
- S. Ryu and T. Takayanagi, Phys. Rev. Lett. 96, 181602 (2006), arXiv:hep-th/0603001, Eq. 1.5. Text.
- M. Van Raamsdonk, Gen. Relativ. Gravit. 42, 2323 (2010), arXiv:1005.3035. Text.
- A. Almheiri, D. Marolf, J. Polchinski and J. Sully, JHEP 02 (2013) 062, arXiv:1207.3123. Text.
- D. D. Blanco, H. Casini, L.-Y. Hung and R. C. Myers, JHEP 08 (2013) 060, arXiv:1305.3182, Eq. 1.12. Text.
- T. Hartman and J. Maldacena, JHEP 05 (2013) 014, arXiv:1303.1080. Text; their setting is a planar black hole.
- J. Maldacena and L. Susskind, Fortschr. Phys. 61, 781 (2013), arXiv:1306.0533, Eqs. 2.1 to 2.3, §3.1, §3.6 and footnote 1. Text.
- D. Marolf and J. Polchinski, Phys. Rev. Lett. 111, 171301 (2013), arXiv:1307.4706. Abstract.
- N. Lashkari, M. B. McDermott and M. Van Raamsdonk, JHEP 04 (2014) 195, arXiv:1308.3716; T. Faulkner, M. Guica, T. Hartman, R. C. Myers and M. Van Raamsdonk, JHEP 03 (2014) 051, arXiv:1312.7856. Texts. The equivalence is for balls, small changes of the empty state, and theories where the Ryu–Takayanagi rule holds.
- D. Harlow, Rev. Mod. Phys. 88, 015002 (2016), arXiv:1409.1231, Eqs. 3.22 to 3.24 and 4.7. Text.
- L. Susskind, Fortschr. Phys. 64, 49 (2016), arXiv:1411.0690. Text.
- J. Steinhauer, Nature Phys. 12, 959 (2016), arXiv:1510.00621; J. R. Muñoz de Nova, K. Golubkov, V. I. Kolobov and J. Steinhauer, Nature 569, 688 (2019), arXiv:1809.00913; U. Leonhardt, Ann. Phys. (Berlin) 530, 1700114 (2018), arXiv:1609.03803, with Steinhauer's reply, ibid. 1700459. Abstracts.
- P. Gao, D. L. Jafferis and A. C. Wall, JHEP 12 (2017) 151, arXiv:1608.05687; J. Maldacena, D. Stanford and Z. Yang, Fortschr. Phys. 65, 1700034 (2017), arXiv:1704.05333. Texts. The first says only that the crossing "might be related to" teleportation.
- E. Witten, Rev. Mod. Phys. 90, 045003 (2018), arXiv:1803.04993. Text. It does not mention the pair state by name.
- A. Almheiri, N. Engelhardt, D. Marolf and H. Maxfield, JHEP 12 (2019) 063, arXiv:1905.08762; G. Penington, JHEP 09 (2020) 002, arXiv:1905.08255. Texts.
- D. Jafferis et al., Nature 612, 51 (2022), with an author correction, Nature 640, E32 (2025); B. Kobrin, T. Schuster and N. Y. Yao, Nature 643, E17 (2025), arXiv:2302.07897; reply, Nature 643, E20 (2025). Publisher pages and abstracts.
- V. Chandrasekaran, R. Longo, G. Penington and E. Witten, JHEP 02 (2023) 082, arXiv:2206.10780. Text.

Not source-checked: the solar mass in kilograms, and the closed form of the record share for a mode, which is derived here.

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
