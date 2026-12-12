# Derivation, witnesses and limitations

## The physical hypotheses

Use accelerations in $(\mathrm{km\,s}^{-1})^2/\mathrm{kpc}$, one unit
equal to $10^6/(3.085677581491367\times10^{19})$ m/s². Let $b>0$ be
the inward radial baryonic acceleration in the disk midplane. The signed
squared template contribution of component $j$ is $V_j|V_j|/R$. This
keeps outward forces from rings of gas or stars. The gas contribution
already includes helium. Scale stellar terms by disk and bulge
mass-to-light ratios at 3.6 μm. The force intervals refer to the
*resulting component accelerations*, so their independent extremes are
allowed even if the source maps have correlated errors. They include
geometry-dependent mass reconstruction, missing matter and centering
errors only insofar as these fit the stated bounds. They do not require
local changes in mass-to-light ratio to rescale the disk force locally.

The two curves W are the [repository interpolator](https://github.com/Foundation-0/gravity/blob/b31ddf67cbd3e88fdae4845d708fa792b379be1e/wave3_empirical_audit.py#L66-L73)
with $(d,a_0/(10^{-10}\ \mathrm{m\,s}^{-2}))$ equal to
$(0.94,1.253)$ or $(1,1.179)$, with $a_0$ converted to the same units as $b$.

$$
p=d/(1+d),\quad u=(b/a_0)^p,\quad
F(b)=b/(1-e^{-u}),\qquad H_W=F(b)-b=b/(e^u-1).
$$

The exact catalogue model here is $g=F(b)$. Its local application goes
beyond a binned fit. Neither a theory of external fields nor a field equation
for a nonspherical modified potential follows from the interpolation.
The log slope of $F$ is $1-pu/(e^u-1)>0$. The log slope of $H_W$ is
$1-pu/(1-e^{-u})$, positive for $b\le a_0$ and $p\le1/2$.
A sharp dip in the visible force at these low accelerations therefore
imprints a dip in the inferred extra acceleration. It can be too sharp
for the mass growth of a smooth declining halo.

H is Newtonian additivity, $g=b+H$. The primary class has any spherical
dark density $\rho\ge0$ nonincreasing with radius, locally finite enclosed
mass, no central point mass required. The secondary benchmark has

$$
\rho(r)=\rho_s/[x(1+x)^2],\quad x=r/r_s,\quad
H(r)=4\pi G\rho_s r_s f(x),\quad
f(x)=\frac{\ln(1+x)-x/(1+x)}{x^2}.
$$

Both $\rho_s,r_s$ may take any positive values. There is no
mass–concentration prior, abundance matching, or restriction by the
cosmic baryon fraction. See [Navarro, Frenk & White](https://arxiv.org/abs/astro-ph/9611107).
Real dark-matter models with strong triaxiality, dark disks, shells,
tidal disturbances or a steep baryon response can violate the assumptions.

## The discrete theorem

Set the origin $(x_0,y_0)=(0,0)$ and
$x_i=r_i^3,\ y_i=r_i^2H_i=G M_h(<r_i)$ in increasing radius.
A spherical monotone density produces the samples **if and only if**
the successive slopes $(y_i-y_{i-1})/(x_i-x_{i-1})$ are nonnegative and
nonincreasing. Necessity follows from $dy/dx=4\pi G\rho/3$ and averaging
on disjoint shells. For sufficiency fill each shell with density equal
to $3/(4\pi G)$ times its slope and take zero outside the final radius.
The construction is a mass distribution. No equilibrium distribution
function, phase-space stability or cosmological formation is asserted.

Nonnegative mass increments and concavity including the origin give,
for $r_1<r_2<r_3$,

$$
(r_1/r_2)^2H_1-H_2\le0,\qquad H_2-(r_2/r_1)H_1\le0,
$$
$$
(1-w)(r_1/r_2)^2H_1-H_2+w(r_3/r_2)^2H_3\le0,\quad
w=\frac{r_2^3-r_1^3}{r_3^3-r_1^3}.
$$

The last inequality compares adjacent dark shell densities.
Baryons may follow a disk geometry. For the secondary
test, $H_2-H_1\le0$ follows for NFW since
$f(x)=\int_0^1 t/(1+xt)^2\,dt$ is strictly decreasing. Cored
halos may have rising $H$. Two positive accelerations admit some finite
NFW parameters whenever $(r_1/r_2)^2<H_2/H_1<1$. The ratio is continuous
in $r_s$ with those two endpoint limits, then the amplitude sets the scale.
Equality is a limiting case. The pair ceiling tests this closed outer set.

## What is measured and how nuisance parameters enter

Let $R_i$ be the catalogue radius, $r_i=R_i D/D_c$ the true radius and
$V_i$ the speed quoted after deprojecting with catalogue inclination $i_c$.
For circular orbits and a single common inclination $i$,

$$
V_i^2/R_i=s g_i,\qquad s=(D/D_c)(\sin i/\sin i_c)^2 .
$$

Here the subscript on $V_i$ denotes a ring. Fixed surface brightness and
angular profiles imply baryonic $V^2\propto D$ and $R\propto D$, so
$b$ is distance independent. See [Lelli et al. §2.1](https://arxiv.org/pdf/1610.08981#page=3).
The coefficients of the inequalities use radius ratios. They survive the
same distance rescaling. A differential warp, bar or pressure gradient
cannot be treated as this common factor. If a correction is used, the
recovered speeds must be placed in one reference convention with the
remaining ring-dependent errors bounded. Archival tilted-ring reductions
need not have used a single inclination.

For any fixed contrast $c$, set $a_i=c_i/R_i$ and
$T(V)=\sum a_i V_i^2$. H implies $T\le U=\max_{s,b}s\,c\cdot b$.
The upper bound uses $b_i^+$ at positive coefficients and $b_i^-$ at
negative ones, then the more adverse of the two common scales. For W use
the opposite corners because $F$ increases, and minimize $s\,c\cdot F$
over both scale endpoints and branches. These corners may differ under
the competing fits. They are bounds on whole prediction sets. Comparing
two fits at one common, arbitrarily selected nuisance point can overstate
the separation.

For illustration only, rounded values for NGC 1003 are $c=(0.23953356,-1,0.71470566)$,
$s\in[0.85804629,1.14633658]$ and the three $b$ intervals
$[90.447,104.578]$, $[42.978,49.810]$, $[58.667,66.551]$. The largest
possible baryonic contrast is 29.636 before multiplying by $s$.
The smaller of the two W lower bounds before scaling is 49.032. Thus
even the adverse ratio of calibrations leaves a strict gap in the design box.
The stellar and gas fields are taken from the public measurements.
No radial derivative of a noisy velocity is required.

## Exact conversion to a speed tolerance

Define $\mathcal C=\{v\ge0:T(v)\le U\}$ and
$M(V)=\inf_{v\in\mathcal C}\|V-v\|_\infty$. Project negative observed
speeds to zero first, a nonexpanding map fixing all physical means.
To compute the distance, take the least $t\ge0$ for which

$$
P(t)=\sum_{a_i>0} a_i[(V_i-t)_+]^2+
       \sum_{a_i<0}a_i(V_i+t)^2 \le U .
$$

Those endpoints minimize T over the whole speed box. For a W lower
margin $m$, first use the same adverse baryonic corners as above, since
$P$ is monotone in each speed with the sign of its coefficient.
If $U\ge0$, scaling a feasible vector down keeps it feasible. Hence
the smallest $\sqrt{s}$ gives the smallest distance by rescaling.
For negative $U$ minimize $P(t)$ over $\lambda=\sqrt{s}$ for each trial
$t$ using the endpoints, clipping breakpoints and interior minima of the
piecewise quadratics in $\lambda$. The outer bisection is monotone in
$t$. For the two winners there is no clipping and $U>0$.
[The verifier](verify.py) enumerates the component corners with 45-digit
arithmetic, then uses the closed quadratic root at each branch.

The distance to any nonempty closed set is 1-Lipschitz under its defining
norm by the triangle inequality. Thus H gives $M=0$ and W gives $M\ge m$.
For k rings, let $\delta$ bound each residual speed bias and let the errors
have centered Gaussian marginals with standard deviations at most $\sigma$.
A union bound, valid for arbitrary correlations, gives a probability at
least $1-\alpha$ of perturbing M by at most
$e=\delta+q(\alpha,k)\sigma$, where
$q(\alpha,k)=\Phi^{-1}(1-\alpha/(2k))$. This avoids a Gaussian assumption
on squared speeds or on T. With $\alpha=0.0125$, the four one-direction
decisions in [the protocol](LOCK.md) have total type-I error at most 0.05,
conditional on design information and all hard bounds.

For either direction, power is bounded below by

$$
\max\{0,1-2k\Phi(q(\alpha,k)-(m-2\delta)/\sigma)\}.
$$

In particular $m>2\delta+[q(\alpha,k)+q(0.1,k)]\sigma$ suffices for 90%.
At zero noise require $m>2\delta$. A zero bound is uninformative.
The [synthetic diagnostic](diagnostics.py) uses a constant-density or
constant-acceleration limiting halo at the ceiling and the least favorable
W corner, 20,000 draws per target, perfectly correlated Gaussian errors
with signs following the coefficients, and opposite adverse biases.
The analytic guarantee does not rely on simulation. No uncertainty
allowance has been spent for *estimated* nuisance limits. If those are
statistical confidence bounds, reserve a separate failure budget and
recompute the decision thresholds before confirmation.

## Conservative numerical decisions

The archive retains its original rounded diagnostics. For decisions use
the two certified tables in [README](README.md) or [decide.py](decide.py).
They use the same conservative halo set. Write $D_n(x)=\lfloor nx\rfloor/n$
and $C_n(x)=-D_n(-x)$. Take $N=10^9$ and $J=10^{12}$.

1. Use the catalogue decimals as rationals. Enclose $s_-$ below by
   $s_l=D_J(s_-)$ and $s_+$ above by $s_h=C_J(s_+)$. With the adverse
   baryonic corner for H set $U'=C_N(s_h c\cdot b_H)$. The three cases
   in the table have positive ceilings. Thus the rescaling argument applies.
2. At the opposite W corner use $v_i=\sqrt{s_l R_i F(b_{W,i})}$.
   Round down with $D_N$ for positive coefficients and up with $C_N$ for
   negative ones. This can only decrease $P(t)$. In each branch take a
   grid value $m_j$ satisfying $P(m_j)>U'$ and $P(m_j+1/N)\le U'$.
   Use $m'=\min_j m_j$. The rational pairs $(U',m')$ in table order are
   $(33972763675,519001053)/N$, $(133087566022,3253980940)/N$ and
   $(172869033746,102542799)/N$.
3. Use upper quantiles $(q',q'_{90})$ of $(2865260239,2128045235)/N$
   for three rings and $(2734368787,1959963985)/N$ for two. The first
   table uses $D_{10000}$ on $m'$, $m'/(q'+q'_{90})$ and $m'/2$.
4. For the instrument examples use $h=C_{10000}(\delta+q'\sigma)$
   and $w=D_{10000}(m'-\delta-q'\sigma)$. A lower power bound for
   either direction uses $g=\min(m'-h,w)-\delta$ and rounds
   $\max(0,1-2k[1-\Phi(g/\sigma)])$ down. The calculator uses $J$
   in place of 10000 for these cutoffs and returns zero-noise power
   one only when $g>0$.

Each test uses distance to $T\le U'$. Since $P$ is continuous and
strictly decreasing for $t\ge0$, rejecting H requires $P(h)>U'$.
Rejecting W requires **both** $w>0$ and $P(w)<U'$. These exact sign
tests resolve equality without trusting either endpoint of a numerical
root. The output fields `M` and `M_upper` bracket that root or zero.
On the event that the per-ring perturbation is at most
$\delta+q'\sigma$, the Lipschitz argument protects the true hypothesis
under these cutoffs. Rounding cannot add a rejection on that event.
The conditional statistical risk and calibration assumptions still apply.

**Regression example.** At the adverse UGC 731 branch with $d=1$,
the speeds are approximately (32.77873220837122, 73.85891289722250).
With $\sigma=0$ and $\delta=1.626995$, both errors of
(34.40572720, 72.23191790) are admissible. The original distance
was approximately 1.6269859474652094. Using 3.2540 as a lower bound
incorrectly rejected W below 1.627005. The new calculator cutoff is
1.626985940 and both hypotheses survive. The error concerned the
printed rule. Recomputing the original margin already retained W here.

### Arithmetic and scope

[The rational routines](exact.py) enclose π by Machin's formula and
alternating arctangent sums, sine by adjacent Taylor sums and square
roots by integer squaring. For $u$ check the integer powers for exponents
$47/97$ and $1/2$, then bound $e^{-u}$ by alternating sums after range
reduction. Directed squaring restores the scale. Integrating an odd-degree
Taylor lower polynomial for $e^{-z}$ at $z=t^2/2$ bounds the Gaussian
CDF from below for the positive arguments used here. The calculator
caps this argument at 5 and uses a trivial zero power bound for $g\le0$.

For three abscissae define $a=X_2-X_1$, $b=X_3-X_2$,
$q=(b,-a-b,a)$, $L=q\cdot Y$, $D_{ij}=4(X_j-X_i)(Y_j-Y_i)$.
Expansion gives $\Delta_{13}=\sum_i q_i(D_{1i}-D_{3i})=4(a+b)L$.
Concavity requires $L\le0$. The weighted variance of the two slopes
with weights $a,b$ is $L^2/[ab(a+b)]$ before normalizing by total weight.
Its square loses the sign, so the verifier keeps the signed probe.

[The sweep](sweep.py) intersects the affine constraints below twice,
with inner and outer rational intervals. Equality of nested feasible
sets follows from equal counts. It checks single contrasts separately
from joint feasibility and certifies positive margins before comparing
archived rankings. [Witness checks](witness.py) bracket first contact,
reconstruct every stress example and bracket the NFW roots using
$\log(1+x)=2\operatorname{atanh}(x/(2+x))$ with a geometric tail bound.
Rounded contact estimates below are descriptive.

For each gas variant the exact test covers all ratios in the saved
eight-place rounding cells. The mismatch stays above 5%. As a separate
shape check, substituting the reconstructed gas force for $H$ gives a
positive chord defect for every variant. Gas in a disk has no spherical
halo constraint. This check certifies arithmetic on the archived ratios.
Pixel reduction and quadrature remain numerical and are replayed separately.

## When the prediction sets actually coincide

A failed inequality by itself cannot prove overlap. The following result
uses all constraints at the selected rings. It was developed after archive
illustration, as recorded in [the supplement](EXTENSION.md). It uses no
measured rotation speeds.

Let $q=s_W/s_H$. Its range is $[s_-/s_+,s_+/s_-]$ when the competing
fits can use different latent calibrations from the same external interval.
At fixed q equality of velocities requires $H_i=q F(b_{W,i})-b_{H,i}$.
By continuity and independent per-ring force intervals, all values between

$$
L_i=R_i^2[qF(b_i^-)-b_i^+],\qquad
U_i=R_i^2[qF(b_i^+)-b_i^-]
$$

are attainable for $Y_i=R_i^2 H_i$. Use $X_i=R_i^3$, with $L_0=U_0=X_0=0$.
Constant scaling of axes preserves mass monotonicity and concavity.

**Exact feasibility criterion.** For every j the upper endpoint $U_j$
must dominate all $L_i$ for $i\le j$ and every chord from $L_i$ to $L_k$
at $X_j$ with $i<j<k$. To see sufficiency define

$$
Y(x)=\max_{\lambda_i\ge0,\ \sum\lambda_i=1,\ \sum\lambda_i X_i\le x}
\sum_i\lambda_i L_i .
$$

Enlarging x enlarges the feasible set. Mixing maximizing distributions
proves concavity. A vertex uses either a single earlier point or two
points straddling x, with the mean constraint tight in the second case.
Thus $Y(X_j)$ is exactly the stated maximum and lies in the intervals.
The shell construction proves existence. Necessity follows from
monotonicity and concavity. Every resulting constraint is affine in q,
so one intersects half-lines, without a grid in calibration or halo parameters.
For a two-ring NFW closure replace the upper ratio $H_2/H_1\le R_2/R_1$
by 1, equivalently add $L_2\le U_1(R_2/R_1)^2$. The independent intervals
must also allow $H_2/H_1\ge(R_1/R_2)^2$ and nonnegative H.
Finite positive NFW witnesses below satisfy the strict ratios.

| Target | d | Design q floor | Largest admissible q from forces | First overlap along full widening | Law tolerance at overlap |
|---|---:|---:|---:|---:|---:|
| NGC 1003 | 0.94 | 0.74851 | 0.59805 | 0.07313 | 1.0817% |
| NGC 1003 | 1 | 0.74851 | 0.60442 | 0.06917 | 0.9923% |
| UGC 731 | 0.94 | 0.71401 | 0.34779 | 0.66131 | 13.5473% |
| UGC 731 | 1 | 0.71401 | 0.34871 | 0.65893 | 13.1569% |

Widening interpolates all input half-widths linearly from design (0) to
stress (1). The law tolerance separately permits independent factors
$[1-\epsilon,1+\epsilon]$ multiplying total W acceleration at each ring,
holding the design box fixed. Numbers mark contact of closed sets.
Under the wide UGC 731 force box the larger admissible q is 0.63603935.
For symmetric fractional distance error dD the floor is
$(1-\mathrm{dD})/(1+\mathrm{dD})$ times
$(\sin52^\circ/\sin62^\circ)^2$. Solving for equality gives 0.11202117.

**Constructive examples, in the stress box.** These vectors are theoretical.
They are unrelated to the observed archive velocities.

* NGC 1003, $d=1$. Both models use exactly the catalogue geometry and
  the same $b=(78.330,55.725,52.522)$. The slopes of $R^2 H$ against
  $R^3$ are 26.574, 10.247 and 8.927, all positive and decreasing.
  Filling the shells accordingly reproduces $(103.460,111.733,118.443)$
  km/s under both models.
* UGC 731, $d=1$. W uses distance ratio 0.7, inclination 52°,
  $b=(64.355,125.278)$. H uses 1.3, 62° and $b=(35.520,177.307)$.
  An NFW scale radius of 26.851 kpc and $4\pi G\rho_s r_s=439.607$
  reproduce $(29.527,61.186)$ km/s in the same catalogue convention.
  The different calibrations are observationally unresolved possibilities.
  No claim is made that these parameters are typical cosmological draws.

The other branch and eight-place examples are in [overlap.json](overlap.json).
With a shared noise law, coincident means yield identical data distributions.
Against that particular alternative no test can have power above its size.
This obstruction concerns these rings and the stated interval model.
Additional radii, restrictions on physically correlated mass-map errors,
better external calibration or a halo prior can change the result.

## Gas-map diagnostic

The [locked diagnostic](MAP_LOCK.md) is a check on the assumed gas budget.
For each finite projected H I column pixel use its value times a common
pixel area as a signed mass weight. Deproject its offset in the common
disk plane and bin it by radius a. For each mass ring the radial force
per unit mass, up to G, is

$$
K(R,a)=\frac{1}{2\pi}\int_0^{2\pi}
\frac{R-a\cos\phi}{(R^2+a^2-2Ra\cos\phi+h^2)^{3/2}}\,d\phi .
$$

This is the radial derivative of a softened Newtonian potential.
Summing columns already incorporates the projected area. Use local
FITS offsets with the stored pixel increments, a small-angle approximation.
Softening is varied for sensitivity. The physical scale height remains
unknown. There is no beam deconvolution or short-spacing correction.
Let $z_i$ be the reconstructed force divided by the SPARC gas force.
For positive ratios the best common scale is $2/(\max z+\min z)$,
by equating the two extreme errors. The minimal largest relative error
is $(\max z-\min z)/(\max z+\min z)$. This cancels a common conversion,
helium factor, and common flux calibration. Nominal relative ratios are
$(1,1.19958,0.57624)$. Doubling angular resolution and halving radial
bin width changes the nominal error from 0.351013 to 0.350638. The
discrepancy is much larger than that numerical change. Warping, map
masking, gas beyond the edge, resolution, assumed softening, and the
old density reconstruction remain confounded.
