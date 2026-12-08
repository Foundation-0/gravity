# Matter–gravity as the counterpart of space–time: a refraction map of gravitational lensing

**Status:** research map. Not a new theory and not an observational result. Written by an AI agent (Claude Code) at the project owner's request, 8 December 2026. Not yet reviewed by a person. Every mechanism used below is already in the published literature ([§11](#11-novelty-and-sources)); what this note adds is the arrangement, two obstructions, one bin-level comparison on data already in this repository, and an executable probe. The owner's thesis as a whole is a different matter: it is not how current physics treats gravity, and it is left ungraded (§6, §11). How the observations without an agreed explanation respond to the propositions is scored in the companion [`ANOMALIES.md`](ANOMALIES.md). The one pairing this map does not develop, matter with time, is taken up in [`MATTER_TIME.md`](MATTER_TIME.md). The owner's later proposal that the two pairs are counterparts like protons and electrons, or like particles and antiparticles, is tested in [`COUNTERPARTS.md`](COUNTERPARTS.md).

## 1. The idea in its own terms

Recorded first, before any literature matching (aletheia's Own-Terms-First rule):

- **P1.** Matter–gravity is a counterpart to space–time.
- **P2.** In a way, each of the former pair exists in the absence of the latter pair.
- **P3.** Mass displaces space, making the fabric of space-time around it denser.
- **P4.** Light refracts when the density of its medium changes.
- **P5.** This causes the phenomenon identified as gravitational lensing.
- **P6.** (Added in reply to the first version.) Formulaically, gravitational force should not be represented as its own entity but on the same spectrum as space-time. Current physics treats it quite differently.
- **P7.** (Added later; tested in [`COUNTERPARTS.md`](COUNTERPARTS.md).) Matter–gravity and space–time are counterparts in the way protons and electrons are, or perhaps particles and antiparticles.

## 2. Result in brief

| | Finding | Status |
|---|---|---|
| P4, P5 | Exact for any static gravitational field. Light moves as it would in a medium whose index is `n = (ruler factor) / (clock rate)`. Bending computed from that index and from null geodesics agrees to `1e-12` from near the photon sphere out to the solar limb. | `COMPUTED (KNOWN-FRAMEWORK)`, checks `N1`, `N2` |
| P3 | Holds once "space-time" is read literally as both halves. Denser space alone, or slower time alone, bends light by `0.876″` at the Sun's limb. The observed `1.751″` needs both, and they contribute equally. | `COMPUTED`, checks `E1`, `N3` |
| P1 | Has an exact meaning: matter pairs with space, gravity pairs with time, and the two pairings have equal strength. That equality is the measured parameter `γ = 1`, known to about 2 parts in `10^5`. | `KNOWN-LITERATURE-VALUE` |
| P2 | Has three exact readings (deficits, reciprocity, elimination), each a known result ([§5](#5-three-exact-readings-of-p2)). | `COMPUTED`, checks `E2`, `N5`, `N7` |
| P6 | Can be carried out exactly for any static field: `N² + β² = 1`, clock rate and fall speed on one unit circle, and every force-language quantity a function of the clock rate alone ([§6](#6-one-spectrum-gravity-without-a-force-term)). These are identities of general relativity. The two-pole reading of the circle is not. | `COMPUTED`, checks `N8`, `N9`; thesis ungraded |
| P3 as a mechanism | Open. The index is kinematics. A literal displacement of volume gives the wrong field ([§7](#7-two-obstructions)); what survives is a flux law, which is Poisson's equation. | `CONJECTURE` |
| Unexplained data | As formalised the propositions are general relativity, so no anomaly responds. Three added departures are scored against the data in [`ANOMALIES.md`](ANOMALIES.md): good on single galaxies, bad on clusters, silent on the cosmological tensions. | `EMPIRICAL-FIT`, check `F2` |
| Matter and time | The fourth link. Matter enters time with its pressure and space without it; a body has two masses, read from space and from time; free fall is the path of greatest proper time; cosmic acceleration is a statement about this link ([`MATTER_TIME.md`](MATTER_TIME.md)). | `COMPUTED`, checks `E3`, `N9`, `N10`, `N11` |
| P7 | Two analogies, scored. Opposite charges: holds for energy bookkeeping and, on the time link, for matter against vacuum energy, where a mass has an exact neutral radius. Mirror partners: holds as a reflection through the horizon that keeps space and reverses time. Neither holds as two kinds of stuff ([`COUNTERPARTS.md`](COUNTERPARTS.md)). | `COMPUTED`, checks `E4`, `E5`, `N12`, `F3` |
| The mirror and entanglement | A mode on each side of the horizon mirror is in the same state as a double slit whose observer holds a perfect record: one side's heat is the other's record. The pair is stationary only with the far clock reversed, and on one clock the far side's mass counts as `−m`, so P7's two analogies are two properties of one state. On the mirror, mass is clock-rate slope times area over `4π` ([`MIRROR_ENTANGLEMENT.md`](MIRROR_ENTANGLEMENT.md)). | `COMPUTED`, checks `E6`, `E7`, `E8`, `N13`; bridge-as-entanglement `CONJECTURE` |
| Equilibrium | Four forms on three boundaries. Inside matter, each local rate times the clock rate is uniform. Matter against vacuum energy balances exactly and unstably, at one rate. At the mirror the balance is detailed but runs away, stable in a box only while the hole holds four fifths of the energy. At every small boundary matter adds the record its displaced surface loses, which requires `γ = 1` ([`EQUILIBRIUM.md`](EQUILIBRIUM.md)). | `COMPUTED`, checks `E9`, `E10`, `E11`, `N14` |
| Galaxy scale | The lensing bins already in this repository sit on its kinematic relation (offset `−0.004 ± 0.107 dex`); a medium reaching light through only one half would put them `+0.60 dex` off. | `EMPIRICAL-FIT`, `k = 1`, check `F1` |

## 3. The map

```mermaid
flowchart LR
    subgraph MG["Matter–gravity"]
        M["Matter<br/>mass density ρ"]
        G["Gravity<br/>potential Φ, pull −∇Φ"]
    end
    subgraph ST["Space–time"]
        S["Space<br/>ruler factor S ≥ 1"]
        T["Time<br/>clock rate N ≤ 1"]
    end
    M -- "is the curvature of space<br/>R₃ = 16πGρ/c²" --> S
    G -- "is the gradient of clock rate<br/>pull = −c²∇ln N" --> T
    S --> I["Index of the fabric<br/>n = S / N"]
    T --> I
    I -- "Fermat: light takes paths<br/>that make ∫ n dl stationary" --> L["Lensing<br/>α = (1+γ) · 2GM / (b c²)"]
```

Typed dictionary (aletheia Law 5: a bridge needs typed objects and an explicit map, not shared words):

| Owner's word | Object | Definition used here |
|---|---|---|
| matter | mass density `ρ` | energy density seen by observers at rest in the field, divided by `c²` |
| gravity | potential `Φ` | acceleration of a body at rest is `−∇Φ` |
| time | clock rate `N` | proper time of a clock at rest per unit of far-away time; `N = 1 + Φ/c²` to first order |
| space | ruler factor `S` | proper length per unit of coordinate length; `S = 1 − γΦ/c²` to first order |
| density of the fabric | index `n = S/N` | far-away time light needs per unit coordinate length, times `c` |
| displacement | scalar curvature of space `R₃` | equivalently the radius excess of [§5](#5-three-exact-readings-of-p2) |
| counterpart | `γ` | space bent per unit mass, relative to time slowed per unit mass |

The map sends the pair (matter, gravity) to the pair (space, time), and light reads only the quotient `S/N`.

## 4. The ladder

Each rung is the strongest form of the idea that survives checking (aletheia Law 2). `m = GM/c²`, `ρ` is the isotropic radius outside a spherical mass and `x = m/(2ρ)`.

**R1. A static gravitational field is an optical medium.** Light rays in a static space-time are the paths that make `∫ n dl` stationary, with `n = S/N`. For Maxwell's equations the statement is stronger: a gravitational field acts as a medium whose permittivity and permeability are equal, so it bends light without reflecting it or splitting polarisations (Plebański 1960, as quoted by Leonhardt and Philbin 2006; de Felice 1971). Outside a spherical mass the index is `n = (1+x)³/(1−x)` (Nandi and Islam 1995; Evans, Nandi and Islam 1996). Check `N1` traces rays through this medium with Bouguer's law and, separately, integrates the null geodesic in a different coordinate chart: the bending angles agree to `1e-12` at six impact parameters from `7.3 m` to the solar limb. Check `N2` matches both to the published weak-field series (Keeton and Petters 2005, Eq. 24) through fourth order, with a remainder of the size of its fifth term.

**R2. The index factorises into a space part and a time part.**

$$n \;=\; \underbrace{(1+x)^2}_{\text{ruler factor } S} \times \underbrace{\frac{1+x}{1-x}}_{1/\text{clock rate}} \;=\; 1 + \frac{2m}{\rho} + \frac{7}{4}\frac{m^2}{\rho^2} + \dots$$

To first order each factor is `1 + m/ρ`. The two halves are equal (check `E1`, exact rational arithmetic).

**R3. Either half alone gives half the lensing.** At the Sun's limb the probe gives `0.8756″` for the clock half alone, `0.8756″` for the ruler half alone and `1.7512″` for both (check `N3`). The clock-only value is the one obtained from Newtonian reasoning by Soldner (`0.84″`) and from the equivalence principle by Einstein in 1911 (`0.83″`); the full value is Einstein's 1915 result (`1.7″`). In general `α = (1+γ)·2GM/(bc²)`. Radio interferometry of the bending itself gives `γ = 0.99983 ± 0.00045` (Shapiro et al. 2004), and Cassini radio ranging gives `γ − 1 = (2.1 ± 2.3) × 10⁻⁵` (Bertotti, Iess and Tortora 2003). In the owner's terms: *the strength with which matter bends space equals the strength with which gravity slows time, to about two parts in a hundred thousand.* That is the measurable content of P1. The same index fixes the radar delay: `247 μs` round trip from Earth to Mars past the solar limb, half from clocks and half from rulers.

**R4. Only opposition refracts.** Light reads the quotient `S/N`. If matter stretched rulers and clocks by the same factor, a conformal rescaling, `n` would not change and light would not bend. Outside a mass the two move in opposite senses: `S > 1`, `N < 1`, and in the isotropic chart `N·S = 1 − x²` has no first-order term (check `E1`). In the areal chart the statement is exact: clock rate times radial ruler factor equals one everywhere outside the mass. What time loses, space gains.

**R5. Slow matter feels the time half; only fast things feel both.** A body moving at speed `v` is bent by `(2GM/(bv²))·(1 + γv²/c²)`. For `v ≪ c` the second term is negligible: everyday gravity is the gradient of clock rate alone. The space half appears at order `v²/c²`, which is why light bending was the decisive test.

**R6. At the limit, time is absent.** The index diverges at the horizon (`x = 1`): clocks at rest stop and light stands still in these coordinates. Rays with impact parameter below `3√3 m = 5.196 m` are captured (check `N4`). A medium with the same equal halves at first order but no horizon, the exponential index `e^{2m/ρ}` of scalar "polarisable vacuum" models (Puthoff 2002), captures below `2e m = 5.437 m` (Makukov and Mychelkin 2018), a shadow `4.6%` larger, while differing from the full index by only `7 × 10⁻⁷″` at the Sun.

### Pure cases

The two pairings can be switched on separately, which shows they are distinct:

| Case | Time | Space | Matter present | Pull on a body at rest | Light |
|---|---|---|---|---|---|
| Accelerating frame in empty flat space | graded | flat | no | yes | bends by the clock half only |
| Straight cosmic string, or a point mass in 2+1 dimensions | uniform | locally flat, a wedge removed | yes | none | paths on either side converge by the missing angle (`8πGμ/c²` for a string of mass per length `μ`), with no local refraction |
| Star or galaxy | graded | curved | yes | yes | bends by both halves equally |

The middle row is P2 in its purest form: matter that is nothing but an absence of space, and no gravity at all (Vilenkin 1981 in the linear approximation; Gott 1985 exactly; Deser, Jackiw and 't Hooft 1984 in 2+1 dimensions).

## 5. Three exact readings of P2

**(a) Deficits.** Gravity is a deficit of time: `N < 1`, and the pull on a body at rest is `−c²∇ln N`, toward slower clocks. Matter is a deficit of space: around a mass, circles are shorter than `2π` times their measured radius. Feynman states Einstein's law this way: the measured radius of a ball exceeds the radius predicted from its surface area by `GM/(3c²)`, which is `1.48 mm` for the Earth and `492 m` for the Sun in the uniform-density idealisation (check `N5`; Feynman quotes 1.5 mm and half a kilometre). The local form is `R₃ = 16πGρ/c²` on the static slices: the scalar curvature of space at a point is the mass density there, up to a constant. "Denser" (P3) and "absent" (P2) are one invariant read in two charts. Hold the circles fixed and radial distance is in excess; hold the radius fixed and circumference is missing.

**(b) Reciprocity.** Outside matter, clock rate and radial ruler factor are exact reciprocals. Inside matter they are not, and the failure is the matter content:

$$\frac{d}{dr}\ln\!\big(N\,S_r\big) \;=\; \frac{4\pi G}{c^4}\, r\,(\rho c^2 + p_r)\, S_r^{2}$$

The vacuum case is Jacobson's (2007) criterion; the formula follows from adding the time and radial Einstein equations. Check `N7` confirms it by finite differences inside a uniform-density star; at its centre, for `2m/R = 0.3`, `N·S_r = 0.755`. Read this way, space and time are perfect counterparts of each other where there is no matter, and matter is the measure of their failure to be.

**(c) Elimination.** The static Newtonian energy is a quadratic form in two variables, the mass density and the potential: `W = ∫ |∇Φ|²/(8πG) + ρΦ`. Keep the field, and there is no action at a distance. Eliminate the field, and what remains is a direct attraction between masses, `−(G/2)∬ρρ′/|x−x′|`, with no field in the description. Matter–gravity is the Schur complement of the space–time description, aletheia's `⧄`. On a `3×3×3` lattice in exact rational arithmetic (check `E2`):

- the eliminated form is `−½K⁻¹`, and every one of its 729 entries is negative: every pair of masses attracts;
- the inertia, counted as (positive, negative, zero), is `(27, 0, 0)` for the field block, `(0, 27, 0)` for the eliminated form and `(27, 27, 0)` for the joint form.

So "counterpart" has a signature meaning: gravitational binding is the negative-signature partner of the positive field block. `probe.py --aletheia-root` replays both results with `aletheia.calculus` (`op_schur_pushforward`, `op_krein_inertia`) and gets the same matrices. This is textbook Green's-function elimination. Aletheia's own outside audit notes that block elimination applies to any block system, so this is an identity, not a unification.

## 6. One spectrum: gravity without a force term

P6 says two things: gravity should carry no force term of its own, and current physics does not treat it that way.

**What current physics does.** Three practices, and they differ.

| Practice | How gravity is written | Its own entity? |
|---|---|---|
| Newtonian mechanics, and Waves 1 to 12 of this repository | an acceleration `g` with its own law: `GM/r²`, or an interpolation in `g/a_0` | yes |
| Particle physics | a fourth interaction, with a field of its own on a background | yes |
| General relativity | no force term; the pull is a property of the metric | no, but matter stays a separate term on the other side of the field equation |

The owner is right about the formulas in everyday use, including every acceleration law in this repository. The first half of P6, that gravity is not a force of its own, is the founding step of general relativity and is `N0`. Read together with P1 and P2 as a spectrum with two poles, P6 is not how any of the three practices treats gravity. General relativity *identifies* gravity with space-time; it does not set the two at opposite ends of an axis, and it keeps matter outside both.

**The spectrum form.** For any static field, exactly:

$$N^2 + \beta^2 = 1$$

`N` is the rate of a clock at rest. `β` is the speed, as a fraction of `c`, at which a body dropped from rest far away passes that clock. Clock rate and fall speed are the two coordinates of one point on a unit circle: `N = cos θ`, `β = sin θ`. At `θ = 0` there is space-time and no gravity. At `θ = 90°` clocks at rest have stopped. The relation is energy conservation along the fall. Check `N8` integrates a fall through a uniform-density star and confirms it at seven radii, three of them inside the matter, where the reciprocity of §5(b) fails (`N·S_r = 0.757` near the centre) and the circle still holds. Gravity pairs with time, not with space.

Every force-language quantity is then a function of the clock rate:

| Force language | Spectrum language | Scope |
|---|---|---|
| potential `Φ` | `−(c²/2)(1 − N²)`, which is `−v_fall²/2` | exact, static |
| escape speed `√(2GM/r)` | `c·sin θ` | exact, static |
| pull per unit mass `GM/r²` | `(c²/2)·d(N²)/dr` | exact outside a spherical mass |
| potential energy of a mass `m` | `mc²(N − 1)`: its rest energy counted at the local clock rate | exact, static |
| Poisson's equation `∇²Φ = 4πGρ` | `ΔN = (4πG/c²)(ρ + 3p/c²)·N`, with `Δ` the Laplacian of the curved space | exact, static (check `N9`) |
| flat rotation speed `v_f` | `d(N²)/d ln r = 2v_f²/c²`: each e-fold of radius changes the share of time by the same amount | first order |
| BTFR `v_f⁴ = G M_b a_0` | `(d(N²)/d ln r)² = 4 G M_b a_0/c⁴` | first order |
| acceleration scale `a_0` | a slope of clock rate, `a_0/c² = 1.34 × 10⁻²⁷` per metre | restatement |

`G` and the mass appear once, in the equation that says how matter shapes `N`. They do not appear in the pull. At the Earth's surface the missing share of time is `1.39 × 10⁻⁹`, and weight is its slope: clocks gain `1.09 × 10⁻¹⁶` per metre of height, a gradient that has been resolved across a single millimetre (Bothwell et al. 2022). For the Wave 10 galaxy each e-fold of radius is worth `6.9 × 10⁻⁷` of the share. Under Milgrom's relation `a_0/c²` is `1/(2πR_H)`; the repository's `a_0 = 1.2 × 10⁻¹⁰ m/s²` is `1.15` times that. The last three rows restate `C-02`, `C-07`, `C-08` and `C-18` and add nothing to them (`COMPUTED (ALGEBRAIC-IDENTITY)`).

**What this establishes, and what it does not.**

- P6 can be carried out. The static pull needs no force term and no entity beyond the clock rate. These are identities of general relativity, so as written they predict nothing new.
- Matter enters as a source in two places and nowhere else: it is the scalar curvature of space (`R₃ = 16πGρ/c²`) and the source of the clock-rate field (`ΔN/N`). Outside matter both vanish.
- The time axis carries only the static pull. Gravity also occupies the other components of the metric: time–space (frame dragging, measured by Gravity Probe B at `−37.2 ± 7.2 mas/yr` against `−39.2` predicted; Everitt et al. 2011) and space–space (the second half of lensing, and gravitational waves). "On the same spectrum as space-time", taken in full, means the whole metric and not one axis.
- The place where the two-pole reading parts from general relativity is the pole. General relativity reads `θ = 90°` as a horizon that space-time continues through. P2 with P6 reads it as the end of space-time: matter–gravity with no space-time left, and so no interior. That is a different claim with different consequences, and it is where a test would have to be built. No bound is sourced here.

## 7. Two obstructions

Aletheia treats a sharp wall as a result. There are two.

**The conformal wall.** By R4, anything that rescales space and time together does not lens. A medium that adds force through a conformal factor of the metric adds no bending (Bekenstein and Sanders 1994, who credit the argument to earlier work). This is the recorded lensing problem of scalar modifications of gravity. Skordis and Złośnik (2021) built their theory so that `Ψ = Φ`, and the AeST derivation in this repository records the lensing combination `Φ + Ψ = 2Φ` ([`derivation.md`](../aest-response-gate-20261112/derivation.md)). That is the equal-halves condition.

**The displacement wall.** Read literally, P3 says a body pushes aside a fixed volume of medium. That fails twice.

1. A spherical inclusion pressed into an elastic medium displaces it by `u = A r̂/r²`, whose divergence is zero. The medium outside is sheared but no denser. A fluid at rest returns to uniform pressure.
2. Lensing needs an index excess falling as `1/r`. The excess proper volume inside areal radius `R` around a mass is `2πmR²`, which grows without limit. There is no conserved displaced volume.

The repair is to replace volume by flux. Mass is the Gauss charge of the index field,

$$\nabla^2 n \;=\; -\,\frac{4\pi(1+\gamma)\,G}{c^2}\,\rho,$$

which is Poisson's equation. One published displacement model is not blocked by this wall: Verlinde (2017) has matter displace entropy from the dark-energy medium, and the volume removed grows in proportion to radius, `8πGMr/(3a_0)`, where the wall assumes it fixed. How data respond to that model is in [`ANOMALIES.md`](ANOMALIES.md). In this repository's vocabulary the repair is the flux law of `C-02`, `4πr²|θ′|^{1+d_s} ∝ M_b`: `d_s = 0` gives the `1/r` tail, `d_s = 1` gives a logarithmic tail, and in general the bending angle scales as `b^{(d_s−1)/(1+d_s)}`.

## 8. Where the medium picture is exact, and where it stops

The continuum thesis (§II.4) separates an equivalence, which translates without loss, from an adjunction, which does not. Here:

- **Exact:** rays in any static field (R1), Maxwell fields through Plebański's constitutive relations, and massive bodies with a speed-dependent index (Evans, Nandi and Islam 1996; R5 is its first-order form).
- **Chart-dependent:** the index is not an invariant. The same exterior is an isotropic medium at rest in the isotropic chart, an anisotropic one in the areal chart, and flat space *flowing* inward at escape speed in the Painlevé–Gullstrand chart (Hamilton and Lisle 2008). "Denser", "flowing" and "curved" are nets. What survives every change of net (thesis §I.3) is the bending angle at given impact parameter, round-trip delays, the frequency ratio of clocks at rest, the radius excess and the shadow size. Check `N1` is this statement for the bending angle.
- **Required of any such medium:** no dispersion (lensing does not depend on colour), equal permittivity and permeability, the same index for every kind of matter wave (the equivalence principle; see the bounds quoted in `C-14`), no detectable rest frame, and transverse waves of its own travelling at `c` (the GW170817 bound is `−3 × 10⁻¹⁵ ≤ Δv/c ≤ 7 × 10⁻¹⁶`). A medium with all of these is observationally the same thing as geometry. Medium and geometry are then two descriptions of one structure.
- **Stops:** the index says how light moves once `n` is given. It does not say how matter sets `n`. That needs a field equation: Poisson's at first order, Einstein's in full. P3 as a *mechanism* stays a conjecture until a medium with its own equation of state yields the `1/r` tail, `γ = 1` and tensor waves at `c` without assuming them. Scalar models (Dicke 1957; Puthoff 2002) reach the first two. A scalar alone has no tensor waves.

## 9. Contact with this repository

**The index tail at galaxy scale.** A flat rotation curve is a logarithmic potential, so the index is `n = 1 + (2v_f²/c²) ln(r₀/r)` and the bending angle `α = 2πv_f²/c²` does not depend on impact parameter (the isothermal-sphere result; Narayan and Bartelmann 1997, Eq. 44). With Wave 10's inputs (`M_b = 6 × 10¹⁰ M_⊙`, `a_0 = 1.2 × 10⁻¹⁰ m/s²`) the probe reproduces `v_f = 175.82 km/s` and gives `α = 0.446″` (check `N6`). If Milgrom's relation `a_0 = cH_0/2π` of `C-07` and `C-18` is inserted, `α = √(π r_s/R_H)`, where `r_s` is the Schwarzschild radius of the baryons and `R_H` the Hubble radius (`0.415″` at `H_0 = 67.4`). Following the Wave 6 lesson, that is recorded as `COMPUTED (ALGEBRAIC-IDENTITY)`: it restates the BTFR and Milgrom's relation and adds nothing to them.

**The half test on bins already here.** `C-08` fits kinematic and lensing speeds on one relation. That presupposes that whatever produces the non-Newtonian pull reaches light through both halves. If it reached light through one half only, lensing would return half the bending, the inferred `v²` would halve, and at fixed speed the lensing bins would need four times the baryonic mass: `+0.60 dex`. Check `F1` reads the two bin tables from the pinned `wave3_empirical_audit.py` and compares intercepts at fixed slope 4:

| Kinematic bins used | Offset of lensing bins | σ, bins independent | σ, `0.10 dex` common to all lensing bins | Bending fraction `(1+γ)/2` | Distance of `+0.60 dex` |
|---|---:|---:|---:|---:|---:|
| 5 in the lensing mass range | `−0.004 dex` | `0.068` | `0.107` | `1.00` (`0.89` to `1.14`) | `5.6σ` |
| all 8 | `−0.038 dex` | `0.066` | `0.106` | `1.05` (`0.93` to `1.18`) | `6.0σ` |

Caveats. These are 4 and 8 bin means, not galaxies. The `0.10 dex` is the systematic `C-08` itself assigns. The two samples use different mass-to-light and distance conventions. Mistele et al. (2024) convert shear to speed assuming the standard relation, which is what makes the offset a test of that relation, and they already report that the two relations agree; this row re-expresses their agreement as one number. It is not an independent measurement.

Superfluid dark matter is the documented case of a medium whose extra force reaches matter but not light: its phonon force does not couple to photons, and Mistele, McGaugh and Hossenfelder (2023) report the resulting tension with lensing data.

**Open items this touches.** `C-28` lists lensing consistency as requiring separate analysis, and [`hidden-dynamics.md`](../convergences-20261112/reports/hidden-dynamics.md) notes that neither projection nor elimination selects an acceptable lensing prediction. R3 and R4 state what "acceptable" means: equal halves, in opposition. The AeST derivation here records `Φ + Ψ = 2Φ` and states that no light-ray integration is claimed; the ray tracer in `probe.py` takes any spherically symmetric index and is the natural starting point for one.

## 10. Contact with the continuum thesis and with aletheia

| Thesis section | Counterpart in this map |
|---|---|
| I.1 Points to relations | The index is defined by relations between observers at rest and the light passing them, not by a substance filling points. |
| I.2 Intrinsic flow | Clock rate is the time half. The Tolman–Ehrenfest law `T·N = const` says equilibrium is hotter where time runs slower (Rovelli and Smerlak 2011). The thesis adopts thermal time as a hypothesis; so does this row. |
| I.3 Observer quotient | §8: the index depends on the chart; the invariants are listed there. |
| II.1 Subtractive selection | Fermat's principle is stationary phase. Lensed images sit at the stationary points of the time-delay surface. |
| II.2 Topological memory | The middle row of the pure cases: matter as a conical defect, exact in 2+1 dimensions. |
| II.4 Duality | §8: an equivalence on the static sector, lossy beyond it. |
| III Emergence as commutation | Proposed test: ray optics in the index commutes with wave optics up to corrections of order wavelength over lens size. Not computed here. |

How aletheia's laws were applied: the proposal was recorded before matching (§1); its strongest repaired form was tested, with "space-time" for "space" and flux for volume (§4, §7); the central identity was computed in two charts with no shared code path, and the elimination result was replayed against `aletheia.calculus`; walls were kept as results (§7); novelty was assessed against mechanisms, not names (§11); and no weight was placed on shared vocabulary such as "medium", "density" or "fabric".

## 11. Novelty and sources

**Novelty.** Three separate questions.

*The mechanisms and identities used: `N0`.* The refractive reading of light bending dates to Eddington (1920). The effective metric for light in a medium is Gordon's (1923). The exact medium equivalent of a gravitational field is Plebański's (1960). The half-and-half split is the standard meaning of the parameter `γ`. Reciprocity is Jacobson's (2007). The conformal wall is Bekenstein and Sanders's (1994). The agreement of lensing and kinematic relations is Mistele et al.'s (2024). The unit circle of §6 is energy conservation, and the clock-rate field equation is the static form of Einstein's equations.

*That gravity is not a force of its own but belongs to space-time: `N0`.* It is the founding step of general relativity.

*The owner's thesis as a whole: not graded.* Matter–gravity and space–time as the two poles of one spectrum, each present where the other is absent, with gravity paired to matter and not identified with space-time, is not the treatment of current physics, and nothing above should be read as grading it `N0`. The closest published relatives found identify matter with geometry instead of opposing them: Clifford (1876), for whom matter is the curvature of small portions of space; Wheeler's "mass without mass" programme (1962); and defect theories in which a particle is space removed or inserted (Katanaev and Volovich 1992; the middle row of the pure cases). P3 taken as a mechanism has a closer relative still: Verlinde's (2017) emergent gravity, in which matter displaces the dark-energy medium and the medium's elastic response is the extra pull. The pairing of matter with space and gravity with time appears as an equation of state in Jacobson (1995). No systematic prior-art search on the two-pole form has been made, so no grade is assigned. What would earn one is a formula in which the thesis differs from general relativity. The pole of §6 is the candidate.

The six propositions are the owner's. The pairing of P2 with three known results and the displacement wall as stated are this note's and are unreviewed.

**Kill tests.**

| Reading | Prediction | Outcome |
|---|---|---|
| Denser space only | `0.876″` at the solar limb | Excluded since 1919; `γ` now known to `2 × 10⁻⁵` |
| Slower time only | `0.876″` | Excluded likewise |
| Both halves, equal and opposed | `1.751″`; `247 μs` Earth–Mars radar delay | Consistent |
| Space and time rescaled together | no bending | Excluded by any lensing |
| Literal displaced volume | no `1/r` index tail | Excluded: bending falls as `1/b` |
| One-half response at galaxy scale | lensing bins `+0.60 dex` off the kinematic relation | Disfavoured at `5.6σ` on this repository's bins, with the caveats of §9 |
| Medium without a horizon (exponential index) | shadow `4.6%` larger than `3√3 m` | Not yet separated: measured shadow sizes are uncertain by about 9% (Sgr A*) and 17% (M87*) |
| Medium with dispersion, or without tensor waves at `c` | lensing that depends on colour; gravitational waves slower than light, or none | Not seen. The waves of GW170817 arrived with the light to parts in `10¹⁵`. Colour independence is the textbook account and was not source-checked here |

**Open portals.**

1. A medium that *derives* `γ = 1`. By reading (b), equal and opposed halves outside the source is the statement that whatever fills the exterior has no radial null stress, `ρc² + p_r = 0`. Empty space satisfies it, and so does a vacuum-like stress. Whether any medium with independent dynamics has it is the open question.
2. Trace rays through this repository's AeST and two-branch (`C-23`) static solutions, starting from the probe's tracer, and compare with the lensing bins out of sample.
3. The time-dependent sector: gravitational waves as waves of the medium, and the commutation test of the thesis (§III).
4. The middle row of the pure cases: is there any observable that separates a source of space deficit from a source of time deficit?

**Sources.** Checked against live records on 8 December 2026 unless marked.

Primary text or abstract read:

- A. S. Eddington, *Space, Time and Gravitation* (Cambridge University Press, 1920), p. 109: "the refractive index must be 1/(1 − 2m/r), or, very approximately, 1 + 2m/r".
- J. G. von Soldner, *Berliner Astronomisches Jahrbuch für 1804*, 161 (dated 1801). A. Einstein, Ann. Phys. 35, 898 (1911); Sitzungsber. Preuss. Akad. Wiss. 1915, 831.
- F. de Felice, Gen. Relativ. Gravit. 2, 347 (1971).
- J. R. Gott, Astrophys. J. 288, 422 (1985).
- J. D. Bekenstein and R. H. Sanders, Astrophys. J. 429, 480 (1994), arXiv:astro-ph/9311062.
- T. Jacobson, Phys. Rev. Lett. 75, 1260 (1995), arXiv:gr-qc/9504004.
- R. Narayan and M. Bartelmann, *Lectures on Gravitational Lensing*, arXiv:astro-ph/9606001 (1997), Eqs. 42 and 44.
- H. E. Puthoff, Found. Phys. 32, 927 (2002), arXiv:gr-qc/9909037.
- B. Bertotti, L. Iess and P. Tortora, Nature 425, 374 (2003).
- S. S. Shapiro, J. L. Davis, D. E. Lebach and J. S. Gregory, Phys. Rev. Lett. 92, 121101 (2004).
- C. R. Keeton and A. O. Petters, Phys. Rev. D 72, 104006 (2005), arXiv:gr-qc/0511019, Eq. 24.
- U. Leonhardt and T. G. Philbin, New J. Phys. 8, 247 (2006), arXiv:cond-mat/0607418.
- T. Jacobson, Class. Quantum Grav. 24, 5717 (2007), arXiv:0707.3222.
- A. J. S. Hamilton and J. P. Lisle, Am. J. Phys. 76, 519 (2008), arXiv:gr-qc/0411060.
- C. Rovelli and M. Smerlak, Class. Quantum Grav. 28, 075007 (2011), arXiv:1005.2985.
- B. P. Abbott et al., Astrophys. J. Lett. 848, L13 (2017), arXiv:1710.05834, Eq. 1.
- E. P. Verlinde, SciPost Phys. 2, 016 (2017), arXiv:1611.02269.
- M. A. Makukov and E. G. Mychelkin, Phys. Rev. D 98, 064050 (2018), arXiv:1809.05290.
- Event Horizon Telescope Collaboration, Astrophys. J. Lett. 875, L6 (2019), `δ = −0.01 ± 0.17` for M87*; Astrophys. J. Lett. 930, L17 (2022), `δ = −0.04 (+0.09/−0.10)` and `−0.08 ± 0.09` for Sgr A*.
- C. Skordis and T. Złośnik, Phys. Rev. Lett. 127, 161302 (2021), arXiv:2007.00082.
- C. W. F. Everitt et al., Phys. Rev. Lett. 106, 221101 (2011), arXiv:1105.3456.
- T. Bothwell et al., Nature 602, 420 (2022), arXiv:2109.12238.
- T. Mistele, S. McGaugh and S. Hossenfelder, JCAP 09 (2023) 004, arXiv:2303.08560.
- T. Mistele, S. McGaugh, F. Lelli, J. Schombert and P. Li, Astrophys. J. Lett. 969, L3 (2024), arXiv:2406.09685.

Attributed claim checked only through a later paper that quotes it:

- W. K. Clifford, "On the Space-Theory of Matter", Proc. Cambridge Philos. Soc. 2, 157 (1876; read 1870).
- W. Gordon, Ann. Phys. 72, 421 (1923).
- R. H. Dicke, Rev. Mod. Phys. 29, 363 (1957).
- J. Plebański, Phys. Rev. 118, 1396 (1960); the constitutive relations as given in Leonhardt and Philbin, Eqs. 4 and 5.
- J. A. Wheeler, "Curved empty space as the building material of the physical world: an assessment" (1962), in the volume edited by Nagel, Suppes and Tarski.
- A. Vilenkin, Phys. Rev. D 23, 852 (1981).
- S. Deser, R. Jackiw and G. 't Hooft, Ann. Phys. 152, 220 (1984); the missing angle and the absence of force as stated in later reviews.
- M. O. Katanaev and I. V. Volovich, "Theory of defects in solids and three-dimensional gravity", Ann. Phys. (1992); volume and pages not confirmed.
- K. K. Nandi and A. Islam, Am. J. Phys. 63, 251 (1995), Eq. 9; J. Evans, K. K. Nandi and A. Islam, Gen. Relativ. Gravit. 28, 413 (1996).
- R. P. Feynman, R. B. Leighton and M. Sands, *The Feynman Lectures on Physics*, vol. II, ch. 42, Eq. 42.3; the publisher's page refused automated access, so the wording was read from quotations.
- P. Schneider, J. Ehlers and E. E. Falco, *Gravitational Lenses* (Springer, 1992), for Fermat's principle in lensing.

Stated here without a source check, as derivations from the first-order metric or textbook results: the bending of a body at speed `v` (R5), the relation `R₃ = 16πGρ/c²`, the elastic displacement field of §7, the general reciprocity formula of §5(b), the unit-circle relation and the clock-rate field equation of §6, and the absence of colour dependence in lensing.

## 12. Reproduce

Python 3 standard library only. From the repository root:

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check
python3 -I -O -B research/matter-gravity-spacetime-20261208/probe.py --check
python3 -I -B -W error research/matter-gravity-spacetime-20261208/probe.py --check
```

Each prints `PASS 28 checks; results.json matches`. Without `--check` the probe rewrites `results.json`. The `exact` block (checks `E1`, `E2`) uses only `int` and `Fraction` and is compared exactly; the `numerical` block is deterministic `float64` quadrature compared at relative tolerance `1e-9`. The probe reads the Wave 3 bin tables through Python's syntax tree after checking the file's SHA-256, and never runs that script.

`test_probe.py` holds 68 tests, most of them negative controls. Each of the twenty-eight checks is shown to fail when its premise is broken: a one-half medium against the geodesic, lensing speeds divided by `√2`, a flipped field sign (which gives repulsion), the reciprocity formula without its pressure term, a geodesic without its ruler term, a clock-rate source with the wrong pressure weight.

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/test_probe.py
```

Optional replay against aletheia's operator calculus, given a checkout of `Foundation-0/aletheia`:

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check --aletheia-root ../aletheia
```

Optional replay of check `E7` against the double-slit study's ledger, given a checkout of `Foundation-0/continuum`:

```sh
python3 -I -B research/matter-gravity-spacetime-20261208/probe.py --check --continuum-root ../continuum
```

On 8 December 2026, against aletheia at `5fd1a24`, that replay passed, `aletheia audit-check` on this directory passed, and `aletheia mutate` on `probe.py` with `--guards require` killed 40 of 40 refusal-site mutants. Those three runs are not wired into CI.

## What this note does not claim

It does not claim that space-time is a material medium, that mass displaces a volume of anything, or that general relativity is modified. It does not claim that the owner's two-pole thesis is established, nor that it is already known. It does not fit a new model to data. It shows that the owner's five propositions, read in their strongest form, coincide with known general relativity in the static sector, names the two places where the literal reading fails, and states what a medium would have to do to be more than a redescription.
