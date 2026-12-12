# EXACT-Q stability tests and their scope

Each entry in [boxes.json](boxes.json) asks a separate universal question.
A `stable` leaf answers **only the question for its model**. A witness
disproves strict stability somewhere in its cell. A `marginal` point is an
equality, with no assertion of growth. The tests cover reduced equations
already in this repository. A full time-dependent kinetic and gradient
analysis of a constrained expanding universe remains open.

## AeST scalar sector

Use the canonical variables of
[the response calculation](../aest-response-gate-20261112/response.py)
and the general couplings of
[the Hamiltonian reduction](../../studies/expedition-aest-helmholtz-probes/probe1_aest_helmholtz_closure.py)
and [its inertia check](../../studies/expedition-aest-helmholtz-probes/probe3_nonaffine_inertia_box_certifier.py).
In units of $Q_0=1$, set $Q=1$, $\mathcal K''=4$,
$B=K_B\in(0,2)$, $b=2-B$, $\lambda=\lambda_s$ and $d=2+B\lambda$.
The four axes are $(k,z,B,\lambda)$ with $k>0$, $1+z>0$.
For `aest`, $r=k^2(1+z)^2$ simply parametrises the **physical** wavenumber
squared of the Minkowski benchmark. Varying $z$ here makes no assumption
about the evolution of the FLRW constraints.

**EXACT-Q.** The reduced Hessian in $(\chi,p,P)$ is

$$
H=\begin{pmatrix}
2rbd/B&-b/B&-b/B\\
-b/B&1/8+v&v\\
-b/B&v&v-1/(4r)
\end{pmatrix},\qquad v=1/(2Br).
$$

At fixed conserved $P$, the two Hamilton equations for $(\chi,p)$
have trace zero and determinant $\Delta_2$, the leading order-two minor.
Completing the square in $p$ gives positive inverse kinetic coefficient
$H_{pp}=1/8+v$. The leading minors and fast mode obey

$$
\begin{aligned}
\Delta_1 &= 2rbd/B,\\
\omega^2=\Delta_2 &= bT/(4B), & T&=rd+4(1+\lambda),\\
\Delta_3 &= bS/(16Br), & S&=br\lambda-4(1+\lambda),\\
c_s^2 &= \partial_r\omega^2=bd/(4B).
\end{aligned}
$$

At $B=\lambda=1$ this recovers $\omega^2=3r/4+2$.
We flag a negative $c_s^2$ as `gradient`, a value above one as
`superluminal` and a negative $\omega^2$ with admissible speed as
`tachyon`. These refer to the principal speed and the fixed-coefficient
oscillator respectively. Coupling choices outside the usual stable region
are stress tests of these same equations.

For $\Delta_2>0$ the fast block is positive definite. Eliminating it
leaves the scalar Schur complement $S_P=\Delta_3/\Delta_2=S/(4rT)$.
Thus `binding` means $S_P<0$ and inertia $(2,0,1)$ in positive, zero,
negative order. This negative energy direction concerns the conserved
charge. Even the $(p,P)$ principal block has determinant
$(br-4)/(32Br^2)$, which can be negative while the propagating scalar
still has positive kinetic coefficient. Interpreting either negative sign
as a propagating ghost would conflate the two sectors.

The `stable` test requires **all three** leading minors positive and
$0\le c_s^2\le1$. Positive definiteness also makes the entire momentum
block positive. For $\lambda>0$ the binding boundary is

$$
k=\frac{1}{1+z}\sqrt{\frac{4(1+\lambda)}{b\lambda}}.
$$

This is the zero of the reduced energy curvature. The oscillating pair
remains regular there. The `aest_thin` slice starts at $k=2827/1000$,
just below $\sqrt8$ at $z=0$. The negative region touches a boundary
of the box. In `aest_roundoff` the lower bound is $\lfloor
10^{28}\sqrt8\rfloor/10^{28}$. The `aest_superluminal` case sets
$\lambda=2+10^{-20}$ to challenge rounding at the luminal threshold.
These choices probe numerical resolution and carry no astrophysical
likelihood.

## Expanding AeST tracking branch

**EXACT-Q.** The `flrw` boxes use the separate flat-gauge velocity
Hessian from [the expanding reduction, section 5](../aest-response-gate-20261112/derivation.md).
Here $a=(1+z)^{-1}$ ranges from one to two, with $q_i=1/100$ and
$Q=1+q_i/a^3$. The shift constraint fixes the lapse independently of
the velocities, leaving

$$
K=\operatorname{diag}(8a^3,2aBk^2),\qquad
\det K=16a^4Bk^2,\qquad c_{\mathrm{fast}}^2=bd/(4B).
$$

The minimum $a,k,B$ give positive lower bounds for both leading
minors. The `stable` condition adds $0\le c_{\mathrm{fast}}^2\le1$.
At $B=\lambda=1$ on $6\le k\le24$ both kinetic coefficients are
strictly positive and the fast principal speed squared is $3/4$.
The negative-$\lambda$ control changes the sign of the gradient term.
These tests remain conditional on the gauge reduction and leave slow
growth and finite-frequency mass terms unrestricted.

## Coupled pressureless baryons and the screened AeST response

Use `rhs_red` from
[the two-component calculation](../../studies/expedition-aest-helmholtz-probes/probe1_aest_helmholtz_closure.py)
with $B=1$, $q_i=10^{-4}$, $f_b=313/2000$, $1\le a=(1+z)^{-1}\le2$,
$\lambda\ge-1/2$ and $r=k^2/a^2$. Write
$q=q_i/a^3$, $Q=1+q$, $R_A=4q+2q^2$ and
$R_b=(4q_i+2q_i^2)f_b/[(1-f_b)a^3]$.

**EXACT-Q.** Multiplication by the positive diagonal density matrix
$W=\operatorname{diag}(R_b,R_A)$ symmetrises the source in the reduced
growth equations at each fixed scale factor,

$$
W(\ddot\delta+2H\dot\delta)=\frac12 W
\begin{pmatrix}1&1\\1&G\end{pmatrix}W\delta,
\qquad G=\frac{4Q^2(1+\lambda)-\lambda r}
{4Q^2(1+\lambda)+(2+\lambda)r}.
$$

The right-hand matrix determinant is $(R_bR_A)^2(G-1)/4$.
Subtracting one gives $G-1=-2(1+\lambda)r/[4Q^2(1+\lambda)+(2+\lambda)r]<0$
everywhere on both coupled boxes. Hence the instantaneous source has
one positive growth direction even where $G<0$. A zero of the dark
self-response cannot be a finite coupled Jeans crossing in this domain.
The certificate gives an exact rational witness per box. This sign result
is conditional on the cold reduced equations. It supplies neither a
transfer function for the six-state system nor a baryon–phonon action.

## Independent scalar checks

**EXACT-Q.** For `wave10`, take the homogeneous
[Jeans benchmark](../../wave10_covariant_jeans_unification.py)
with constant $c_s=185$ km/s, $k$ in inverse comoving Mpc and
$\Omega_m h^2=0.02237+0.1200+0.00064$. Extending its present-day
normalisation with the same matter scaling as its high-redshift Jeans
test gives the sign of

$$
(185k)^2-\frac{42903}{20}(1+z).
$$

The last two coordinates are fixed to one. Positive means pressure
dominates and negative gives `jeans`. This constant-speed comparison
does not solve the redshift-dependent power-law models in that file.
At $k=2/5$ the crossing occurs at $z=66617/42903$.
The `wave10_roundoff` upper endpoint lies $10^{-18}$ above it.

**EXACT-Q.** For `wave11` the coordinates are $(1,0,1,u)$ with
$u=Q/Q_0$. The [chosen polynomial](../../wave11_machian_pairing_unification.py)
has $P/K_2=(u^2-1)^2-\mathrm{const}$. For $K_2>0$ its homogeneous
kinetic curvature has the sign of $3u^2-1$.
Only this sign is tested. The origin gives `kinetic`, while the interval
$1\le u\le5/4$ has positive curvature. The degeneracy at
$|u|=1/\sqrt3$ lies inside the positive-$u$ crossing box. The
[existing review](../wave11-12-review-20261112/REVIEW.md) explains
the unresolved mixing question.

## Transition enclosures

**EXACT-Q.** [curves.json](curves.json) brackets three positive roots in
$k$ to width $2^{-48}$ at the listed redshifts. Write $x=1+z$. At
$B=\lambda=1$ the vacuum zero is $\sqrt8/x$ and the dark diagonal
zero is $\sqrt8(1/x+x^2/10000)$. Both decrease on $1/2\le x\le1$
since $2x^3<10000$. The constant-speed Jeans root
$\sqrt{42903x/684500}$ increases with $x$. These monotonicities turn
two adjacent knot brackets into a continuous strip enclosure by taking
their outermost endpoints. The width guarantee at the knots does not
apply to the whole strip. The dark and vacuum wavenumbers use $Q_0$
units and the Jeans wavenumbers use inverse Mpc.

## Certificate contract

**EXACT-Q.** [search.py](search.py) bounds signed products by the
extrema of four rational endpoint products, with all denominators cleared
by positive factors. If sufficient inequalities fail, it tests the
centre and vertices, then bisects the widest coordinate at its exact
midpoint. The two closed children cover the parent. For example,
`aest_uv` needs two splits of the coupling interval and three stable
leaves. An exhausted depth budget can only yield `unknown` for an
undecided cell. A bounded search has no general completeness guarantee.

[verify.py](verify.py) replays [certificates.json](certificates.json)
against the input boxes independently. It reconstructs both halves of
each split, rejects missing proofs and undecided leaves, and evaluates
the original matrices at rational witnesses. For a positive-$\lambda$
AeST cell the speed increases with $\lambda$ and decreases with $B$,
while the sign of $S$ is that of $br-4-4/\lambda$. Their worst corners
can differ. Checking these extrema and the positive fast block suffices
on the continuum. The scalar tests use the smallest Jeans margin or the
point nearest $u=0$. No sampled floating-point result enters replay.
