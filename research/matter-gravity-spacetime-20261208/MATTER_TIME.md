# Matter and time: the fourth link

**Status:** research map. Not a new theory. Written by an AI agent (Claude Code) at the project owner's request, 8 December 2026. Not yet reviewed by a person. Companion to the [map](README.md) and the [scorecard](ANOMALIES.md); it uses their propositions P1 to P6 and the same probe.

## 1. The observation

The owner observed that among matter, gravity, space and time, every pair has been linked deeply in the literature except matter and time, and asked what the propositions imply for that pair.

The observation is half right, and the half that is right matters.

- **It is not unlinked.** Matter and time are tied by at least four established results (§2). They are textbook physics.
- **It is the link least often stated as one relation.** The four results live in separate literatures: stellar structure, the action principle, conformal geometry and quantum gravity. The map itself had used only the other pairings.
- **It is where the open problems of the scorecard sit.** Every row marked "None" there (cosmic acceleration, evolving dark energy, the quantisation of gravity) is a question about how matter relates to time (§5).

## 2. The six links

Four elements make six pairs. Each has an exact statement in the map's variables: clock rate `N`, ruler factor `S`, mass density `ρ`, pressure `p`.

| Pair | Exact statement | Where checked |
|---|---|---|
| space – time | light reads only the ratio `S/N`; outside matter `N·S_r = 1` | map R1, R4; `E1`, `N1` |
| matter – gravity | eliminating the field leaves a direct attraction between masses | map §5(c); `E2` |
| gravity – time | the pull is the slope of clock rate; `N² + β² = 1` | map §6; `N8` |
| gravity – space | the second half of lensing; measured by `γ = 1` | map R3; `N3`, `F1` |
| matter – space | mass density is the scalar curvature of space, `R₃ = 16πGρ/c²` | map §5(a); `N5` |
| **matter – time** | mass density *and pressure* are the curvature of clock rate, `ΔN/N = (4πG/c²)(ρ + 3p/c²)` | map §6; `N9`, and `E3`, `N10`, `N11` here |

The map paired matter with space and gravity with time. Those are two sides of a square. The other two pairings are its diagonals: gravity with space, and matter with time.

The four established results on the matter–time diagonal:

1. **Matter is the source of the clock-rate field,** with its pressure counted three times. This is the static form of Einstein's equations (check `N9`). Tolman (1930, 1934) wrote the mass of a quasi-static body as the integral of its energy density plus its three pressures, and the mass so defined inside a radius is the flux of surface gravity through that radius (Abreu and Visser 2010).
2. **The action of a body is its mass times its own elapsed time,** `−mc²∫dτ`. Mass is the rate at which a body's phase advances per unit of its proper time. De Broglie (1925) attached to every piece of energy of proper mass `m₀` a periodic phenomenon of frequency `ν₀` with `hν₀ = m₀c²`, and a clock referenced to the mass of a caesium atom has been built (Lan et al. 2013). Whether atom interferometers thereby measure the gravitational redshift is disputed (Müller, Peters and Chu 2010; Wolf et al. 2011).
3. **Without mass there is no proper time.** Light keeps none. In Penrose's (2006) words there is "no way to build a clock with just conformally invariant material", and massless particles "do not experience any passage of time".
4. **In the canonical quantisation of gravity time is absent from the basic equation** and is read off matter used as a clock. Page and Wootters (1983) recover evolution as dependence on the readings of an internal clock; Brown and Kuchař (1995) take dust as the standard of time.

## 3. Five findings

### F1. Matter enters time with its pressure, and enters space without it

| Kind of matter | Imprint on space, `∝ ρ` | Imprint on time, `∝ ρ + 3p/c²` | Time per unit space |
|---|---:|---:|---:|
| cold matter | 1 | 1 | `1` |
| radiation | 1 | 2 | `2` |
| vacuum energy | 1 | −2 | `−2` |

The doubling for radiation is Tolman's (1934, §110), and a pencil of light pulls a nearby particle with twice the Newtonian strength (Tolman, Ehrenfest and Podolsky 1931).

Three consequences.

- **Attraction or repulsion is decided on the matter–time link alone.** Everything with positive energy curves space the same way. Only the sign of `ρ + 3p/c²` says whether clocks nearby run slower or faster, and so whether bodies fall in or out.
- **The two equations of cosmology are the two matter links.** The first Friedmann equation relates the expansion rate and the curvature of space to `ρ`: matter–space. The acceleration equation relates the change of pace to `ρ + 3p/c²`: matter–time (Carroll 1997, Eqs. 8.35 and 8.36). The first is the Hamiltonian constraint of general relativity for a uniform universe (Ashtekar and Singh 2011), the same constraint that gives `R₃ = 16πGρ/c²` for a static body.
- **Dark energy is whatever imprints space like matter and time oppositely.** Its equation of state `w = p/ρc²` is the ratio of the two imprints, `1 + 3w`. What the surveys measure when they measure `w(z)` is the matter–time link of the dark sector.

Check `N11` evaluates this for the cosmology of Wave 11 (`Ω_m = 0.3152`).

| Dark sector | Net time imprint today | Deceleration parameter today | Speed-up began | Slow-down resumes |
|---|---:|---:|---:|---:|
| constant vacuum energy | `−1.054` | `−0.527` | `a = 0.613` (`z = 0.63`) | never |
| the `C-29` inputs, `w_0 = −0.75`, `w_a = −0.85` | `−0.541` | `−0.270` | `a = 0.564` | `a = 1.3897` |

The last entry reproduces the Wave 11 certificate (`1.3897`) by an independent implementation. As `C-29` states, those inputs are inserted, not fitted, and the future epoch depends on extending them beyond any measurement.

The measured values. DESI (2025) reports `w_0` for four combinations of data. The dark sector's time imprint today, `1 + 3w_0`, is then:

| Data combination | `w_0` | `1 + 3w_0` | DESI's stated preference for evolution |
|---|---:|---:|---:|
| DESI + CMB | `−0.42 ± 0.21` | `−0.26 ± 0.63` | 3.1σ |
| + Pantheon+ supernovae | `−0.838 ± 0.055` | `−1.51 ± 0.17` | 2.8σ |
| + Union3 supernovae | `−0.667 ± 0.088` | `−1.00 ± 0.26` | 3.8σ |
| + DESY5 supernovae | `−0.752 ± 0.057` | `−1.26 ± 0.17` | 4.2σ |
| constant vacuum energy | `−1` | `−2` | |

Every combination puts today's imprint above `−2`: the dark sector acts on time less strongly than a constant vacuum energy would. `w_0` is correlated with the rate of change `w_a`, so a row's distance from `−2` is not a significance; the last column is DESI's own figure. The `C-29` inputs are close to the fourth row.

`COMPUTED (KNOWN-FRAMEWORK)`. The pressure weight has been tested directly: the light-element abundances made in the first minutes constrain the gravity of pressure, which has no Newtonian counterpart (Rappaport et al. 2008).

### F2. A body has two masses, one read from space and one from time

- **Read from space:** the mass inside radius `r` that the excess of radial ruler length implies, `m_S(r)`. Its growth counts density only.
- **Read from time:** the flux of clock-rate slope through the sphere of radius `r`, `m_T(r)`. Its growth counts `ρ + 3p/c²`, weighted by the local clock rate.

They are related exactly by

$$m_T(r) \;=\; N\,S_r\,\Big(m_S(r) + \frac{4\pi r^3 p}{c^2}\Big).$$

Outside the body `p = 0` and `N·S_r = 1`, so the two agree. Inside they need not. Check `N10` integrates a centrally condensed star (`p ∝ ρ²`, `2M/R = 0.27`):

| Radius | `N·S_r` | Time mass over space mass |
|---|---:|---:|
| `0.25 R` | `0.739` | `0.931` |
| `0.50 R` | `0.832` | `0.962` |
| `0.75 R` | `0.947` | `0.992` |
| surface | `1` | `1` to `10⁻¹⁰` |

Inside the star time registers less mass than space does. Pressure adds to the time mass; slowed clocks take away more. At the surface the two effects cancel exactly, which is the statement that the star is in equilibrium. For a star of uniform density the two masses agree at every radius. That the two totals agree is Tolman's result.

This is the map's reciprocity (§5(b) there) seen from the matter side: where `N·S_r` falls below one, the two readings of mass part.

### F3. Matter moves so as to keep the most time

Take a clock thrown upward and caught after a time `T`. Higher up it runs faster; moving, it runs slower. Its gain over a clock left on the ground is the integral of `gh/c² − v²/2c²` along the path. Check `E3` shows in exact rational arithmetic that the gain is greatest on the path with `ḧ = −g`, where it equals `g²T³/(24c²)`, that every rescaled path gains less, and that four test changes of the path each lose at second order with no first-order term. For a one-second throw at the Earth's surface the gain is `4.5 × 10⁻¹⁷ s`.

So the law of fall needs no force term and no reference to space beyond the path: a body follows the history on which its own clock records the most. Light, by the map's R1, follows the path of stationary time on a distant clock. Both halves of motion in a gravitational field are statements about time. For matter it is the time matter itself keeps. This is P6 in its strongest form. It is the geodesic principle (Carroll 1997, ch. 3), and the gain `g²T³/(24c²)` is the proper-time difference that proposals for quantum-clock interferometry aim to read (Roura 2020, Eq. 20).

### F4. Without matter there is a cone but no clock

By the map's R4 light reads only the ratio `S/N`. Rescale space and time together and light cannot tell. Clock rate and ruler length separately are read by clocks and rulers, and both are made of matter. Light itself keeps no proper time. Ehlers, Pirani and Schild (1972) made this precise: light fixes the cone, freely falling particles fix the paths of free fall, and the two together still fall one axiom short of a metric.

This amends P2. Space-time as a cone, a set of light paths, can exist without matter. Space and time as two separately measurable things cannot. On this link the two pairs do not exist in each other's absence: time as a quantity exists only where matter is present to keep it.

### F5. In units of time alone

Mass is a rate (`ω = mc²/ħ`). Distance is a light-time (`t = r/c`). In those units Newton's potential needs one constant, the square of the Planck time:

$$\text{clock slowing} \;=\; t_P^{\,2}\,\frac{\omega}{t}.$$

For the Earth, `ω = 5.1 × 10⁷⁵ s⁻¹`, `t = 0.021 s`, `t_P = 5.39 × 10⁻⁴⁴ s`, giving `6.95 × 10⁻¹⁰`, which is `GM/Rc²`. This is an identity in which `ħ` cancels. By the lesson of `C-18` it adds nothing. It is recorded because it shows what the matter–time link amounts to in measurement. Since 2019 the SI defines the kilogram by fixing the Planck constant, with the metre and the second defined through the speed of light and a caesium frequency, so mass and length are already tied to the second. The gravitational constant is not among the defining constants and is known to 2.2 parts in `10⁵` (BIPM 2019; CODATA 2022).

## 4. Implications for the propositions

- **P1, counterpart.** The square has four sides and two diagonals, and each diagonal has one number that measures it. `γ` is the ratio of what a mass does to space and to time around it. `1 + 3w` is the ratio of how matter is read by time and by space. `γ = 1` is measured to two parts in `10⁵`. `1 + 3w` depends on the kind of matter and ranges from `2` to `−2`. The pairs are counterparts on the field side; on the source side the relation depends on what the matter is. Light sits at the far end of both: it is bent twice as much as slow matter (map R3, R5), and it sources clock rate twice as much as cold matter of the same energy. This arrangement is the note's own and is unreviewed.
- **P2, absence.** Amended by F4: holds for matter and space, and for gravity and time, as deficits; fails for matter and time, which come together.
- **P3, denser.** On the time side the medium's density has to include pressure. A displacement model that counts only mass gets the space imprint right and the time imprint wrong for anything but cold matter.
- **P6, no force term.** Strengthened by F3.
- **The scorecard's departures.** A medium that is to do the work of both dark sectors must carry two branches on this link: one that imprints time as cold matter does (the dust-like branch that repaired the clusters, `C-23` and `C-26`) and one that imprints it with the opposite sign. Nothing in P1 to P6 fixes the amounts.

## 5. Where the open problems sit

| Open problem | What it asks about matter and time | Handle on data |
|---|---|---|
| Cosmic acceleration and evolving dark energy | what has `1 + 3w < 0`, and is it changing | `w(z)` from surveys (scorecard, tension rows) |
| Time in quantum gravity | how time arises from matter used as a clock; whether mass and proper time are conjugate (Greenberger 1970) | none at present |
| Clocks as quantum matter | what a clock's own mass and energy do to the time around it | laboratory experiments and proposals. A clock's mass must exceed a bound set by its accuracy (Salecker and Wigner 1958). Clocks slow one another, which limits how well time can be measured jointly on neighbouring paths (Castro Ruiz et al. 2017). Interference visibility can witness proper time (Zych et al. 2011; Roura 2020). Decoherence from time dilation is proposed and disputed (Pikovski et al. 2015; Bonder et al. 2016) |

The third row is the one place on this link where experiments can answer now. Its simplest case, a clock carried along the two paths of an interferometer, is worked exactly in `Foundation-0/continuum`, `studies/observer-capture-double-slit` (check `OC-05`): the fringes fade as `cos²` of half the clock's phase difference. For a clock at `5 × 10¹⁴ Hz` near the Earth they vanish when height difference times duration reaches `9.2 m·s` (probe, `matter_time_numbers`).

## 6. What is and is not new

Every mechanism is `N0`: the pressure-weighted source and the two masses are Tolman's, the principle of greatest proper time is the geodesic principle, the two cosmological equations are Friedmann's. This note's own contributions, all unreviewed, are the square of six links, the pairing of `γ` with `1 + 3w` as the measures of its diagonals, and the amendment to P2. No prediction is made that general relativity does not already make.

## 7. Sources

Checked on 8 December 2026. "Text" means the primary text was read; "abstract" means the publisher's abstract or record.

- L. de Broglie, Annales de Physique (10) 3, 22 (1925). Text; he notes the periodic phenomenon need not be inside the particle.
- R. C. Tolman, Phys. Rev. 35, 875 (1930), abstract; *Relativity, Thermodynamics and Cosmology* (Clarendon Press, 1934), §92 and §110, text.
- R. C. Tolman, P. Ehrenfest and B. Podolsky, Phys. Rev. 37, 602 (1931). Abstract.
- H. Salecker and E. P. Wigner, Phys. Rev. 109, 571 (1958). Abstract.
- D. M. Greenberger, J. Math. Phys. 11, 2329 (1970). Abstract.
- J. Ehlers, F. A. E. Pirani and A. Schild, in *General Relativity: Papers in Honour of J. L. Synge* (Clarendon Press, 1972); Gen. Relativ. Gravit. 44, 1587 (2012). Abstract and later accounts; the result is a Weyl structure, and a metric needs one further axiom.
- D. N. Page and W. K. Wootters, Phys. Rev. D 27, 2885 (1983). Abstract.
- J. D. Brown and K. V. Kuchař, Phys. Rev. D 51, 5600 (1995), arXiv:gr-qc/9409001. Abstract.
- S. M. Carroll, *Lecture Notes on General Relativity*, arXiv:gr-qc/9712019 (1997), ch. 3 and Eqs. 8.35, 8.36. Text.
- R. Penrose, Proc. EPAC 2006 (Edinburgh), 2759. Text, p. 2761.
- S. Rappaport, J. Schwab, S. Burles and G. Steigman, Phys. Rev. D 77, 023515 (2008), arXiv:0710.5300. Abstract.
- H. Müller, A. Peters and S. Chu, Nature 463, 926 (2010); P. Wolf et al., Nature 467, E1 (2010) and Class. Quantum Grav. 28, 145017 (2011), arXiv:1012.1194. Abstracts.
- G. Abreu and M. Visser, Phys. Rev. Lett. 105, 041302 (2010), arXiv:1005.1132, Eqs. 2 and 37. Text.
- A. Ashtekar and P. Singh, Class. Quantum Grav. 28, 213001 (2011), arXiv:1108.0893, §II.A. Text.
- M. Zych, F. Costa, I. Pikovski and Č. Brukner, Nature Commun. 2, 505 (2011), arXiv:1105.4531. Abstract.
- S.-Y. Lan et al., Science 339, 554 (2013). Abstract.
- I. Pikovski, M. Zych, F. Costa and Č. Brukner, Nature Phys. 11, 668 (2015), arXiv:1311.1095; Y. Bonder, E. Okon and D. Sudarsky, Nature Phys. 12, 2 (2016), arXiv:1507.05320. Abstracts.
- E. Castro Ruiz, F. Giacomini and Č. Brukner, Proc. Natl Acad. Sci. 114, E2303 (2017), arXiv:1507.01955. Abstract.
- BIPM, *The International System of Units*, 9th edition (2019), text; CODATA 2022 values of `G` and the Planck time from NIST.
- A. Roura, Phys. Rev. X 10, 021014 (2020), arXiv:1810.06744, Eq. 20. Text.
- DESI Collaboration, Phys. Rev. D 112, 083515 (2025), arXiv:2503.14738, Table V. Text; values are posterior means with 68% intervals.

Not source-checked: the exact identity of F2 relating the two masses, which is derived here from the equations of stellar structure and confirmed numerically by `N10`.

## 8. Reproduce

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check
python3 -I -B research/matter-gravity-spacetime-20261208/test_probe.py
```

`E3` is exact rational arithmetic. `N10` integrates the equations of stellar structure with a fixed-step fourth-order method and locates the surface by bisection. `N11` reads one anchor from the pinned Wave 11 certificate. Negative controls show that `N9`, `N10` and `N11` fail when pressure is counted once or twice in place of three times, and that `E3` fails when the slowing due to speed is left out.
