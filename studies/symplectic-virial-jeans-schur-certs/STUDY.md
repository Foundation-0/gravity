# Multi-fluid Jeans inertia and symplectic virial certificates

For a positive diagonal acoustic operator, gravity can destabilize at most
one direction. The sign of a single rational number determines the inertia.
Two exact examples below lose that sign in binary64.

## Jeans threshold

Let $d_i=k^2c_i^2>0$, $a_i=4\pi G\rho_i\ge0$, $u_i=\sqrt{a_i}$ and
$S=D-uu^\top$ with $D=\operatorname{diag}(d_i)$. Take the squared inputs
as rational data. Define $P=\prod_i d_i$, $r=\sum_i a_i/d_i$ and $A=Pr$.
For every nonempty principal subset, use the same definitions restricted
to that subset. Then

$$
\det S=P-A=\prod_i d_i-\sum_i a_i\prod_{j\ne i} d_j.
$$

In a determinant permutation, the off-diagonal indices split into cycles.
Each index in a cycle contributes two factors of $u_i$. Replacing every
off-diagonal entry $-u_i u_j$ by $-a_j$ leaves each cycle product unchanged.
Thus $D-\mathbf 1a^\top$ gives the same principal determinants, even for
zero couplings. The symmetric entries and arbitrary quadratic forms can
still be irrational. The certificate only needs rational products.

The Lean proofs `symmetricTwo` through `symmetricFour` compare the two
expansions. The `jeans` and `threshold` theorems expand the determinants
and substitute the squared wave and sound speeds. The normalized margin is

$$
1-r=1-\frac{k_{J,\mathrm{eff}}^2}{k^2},\qquad
k_{J,\mathrm{eff}}^2=\sum_i\frac{a_i}{c_i^2}.
$$

Appending $(d,b)$ sends $(P,A)$ to $(Pd,Ad+Pb)$. Cross multiplication
gives $(Ad+Pb)P-A(Pd)=P^2b$. For $b>0$ the threshold strictly increases
when the recurrence uses $d=c^2$. At fixed $k$ the normalized margin
strictly decreases when it uses $d=k^2c^2$.

## Inertia without a pivot assumption

Write $T_D=x^\top D x$, $L=u^\top x$ and $Q=T_D-L^2$. Completing the
bordered form in two orders gives

$$
Q+(z-L)^2
= T_D-2zL+z^2
= \sum_i d_i(x_i-zu_i/d_i)^2+(1-r)z^2 .
$$

The border has diagonal pivots $D,1-r$ in one order and blocks $1,S$
in the other. No leading minor of $S$ appears in a denominator.
At $z=L$ the residual squares prove nonnegativity for $r\le1$.
On $L=0$ every nonzero vector has $Q=T_D>0$. Every two-plane contains
such a vector, since a linear functional on two coordinates has a
nontrivial kernel. For $u=0$ the entire space is positive.

The witness $v=D^{-1}u$ satisfies $Q(v)=r(1-r)$. At $r=1$ it is nonzero
and $Sv=0$. At $r>1$ its form is strictly negative. Together these facts
give the inertia of the real symmetric operator, counting multiplicity.

| Margin | Positive | Zero | Negative |
|---|---:|---:|---:|
| $1-r>0$ | $m$ | 0 | 0 |
| $1-r=0$ | $m-1$ | 1 | 0 |
| $1-r<0$ | $m-1$ | 0 | 1 |

The table is exact for the form signs. Reading the counts as eigenvalues of
the real symmetric operator uses the spectral theorem, a standard result
outside the Lean development.

Lean proves the form statements for arbitrary finite lists.
`Medium` tracks $P,A$ and `Direction` accumulates $T_D,L$ from
$e_i=x_i^2\ge0$, $l_i=u_i x_i$ with $l_i^2=a_i e_i$.
For example $x_i=u_i y_i$ gives rational data for rational $y_i$.
Positive common scaling clears denominators. The proof handles $a_i=0$
separately so the corresponding coordinate remains free.
`schurBorder`, `residual` and `atMostOne` give the two completions and
the two-plane argument. `witness` uses $Pv$, with $T_D=PA$ and $L=A$.
`positiveIff`, `marginalIff` and `unstableIff` classify the form.
The eigenvalue counts use the real symmetric spectral theorem to interpret
these signs. The formal development works with integer forms throughout.

## Oscillator steps and the virial law

For $w=\omega^2$ and $s=h^2w$, the kick–drift–kick and midpoint steps
on $(q,p)$ have matrices

$$
M_V=\frac14\begin{pmatrix}4-2s&4h\\-hw(4-s)&4-2s\end{pmatrix},
\qquad
M_C=\frac1{4+s}\begin{pmatrix}4-s&4h\\-4hw&4-s\end{pmatrix}.
$$

For each numerator $N$ and denominator $n$, the proofs give
$N^\top JN=n^2J$ and $\det N=n^2$, where $J_{12}=1=-J_{21}$.
Verlet preserves $4p^2+w(4-s)q^2$. This shadow form is positive
definite for $w>0$ and $s<4$ and becomes degenerate at $s=4$.
Midpoint preserves $p^2+wq^2$. Euler has determinant $1+s$, strictly
above one for $h\ne0$ and $w>0$.

For a coordinate $x$ with forward increment $f$ and backward increment $b$,

$$
(x+f)^2-2x^2+(x-b)^2=f^2+b^2+2x(f-b).
$$

Multiply by mass, sum, and divide by the squared step. The kinetic term
is four times the mean of the two half-step kinetic energies. The other
term is twice the force virial for a centered force update.
For Newtonian gravity the degree $-1$ potential gives
$\sum_i x_i\cdot F_i=U$. In continuous time, differentiating
$I=\sum_i m_i|x_i|^2$ twice gives the same algebra with instantaneous $T$.

$$
\ddot I=2(2T+U)=2(T+E),\qquad E=T+U.
$$

At zero energy and $T>0$, $\ddot I=2T>0$ excludes a static moment.
An initially decreasing moment can still decrease. Zero acceleration
is equivalent to $2T+U=0$ and to $E=-T$. These are instantaneous
statements. They do not imply conservation of the physical energy
by a discrete method.

## Lost signs in binary64

Set $k^2=1$, $d=(2,2^{54})$ and $a=(1,2^{53}+\delta)$.
Then $r=1+\delta 2^{-54}$ and the determinant is $-2\delta$.

| $\delta$ | Exact margin | Determinant | Rounded margin |
|---:|---:|---:|---:|
| $-1$ | $2^{-54}$ | 2 | 0 |
| $+1$ | $-2^{-54}$ | −2 | 0 |

The smaller sum is halfway between one and its predecessor.
The larger second term is halfway between one half and its successor.
Rounding to nearest with ties to even gives one for both sums.
Both implementations emulate these two local spacings with integers.

## Replay

Run `./check.sh` on Linux with the pinned Lean toolchain, Python 3
and a C11 compiler supporting signed 128-bit integers, overflow
intrinsics and address and undefined-behavior sanitizers. The script
builds a clean copy under this directory and checks all 120 theorem
dependency reports and fresh replay. Both stages must stay below
250 MiB peak RSS. The 51 JSON records cover 14 media, 20 oscillator
steps, 15 virial cases and two rounding controls.

* Principal minors follow ascending nonempty subset masks, with bit zero
  selecting the first fluid. Inertia is ordered positive, zero, negative.
* Rational pairs store numerator and positive denominator. The rounding
  controls retain the common scale. Map arrays store four numerator
  entries in row order and the denominator.
* Python compares the Schur recurrence with a permutation expansion and
  exact fractions. It changes every scalar and list entry, deletes fields
  and tests extra fields and invalid types. All 1,096 mutations must fail.
* C checks recursive Laplace expansions against products with one factor
  omitted. It constructs the maps by matrix composition and checks both
  quadratic invariants. Overflow terminates verification.

Three Python modes and two C builds must reproduce `certificate.json`
byte for byte. The separate timing loop checks 100,000 four-fluid
instances, including all 15 principal minors per instance. It excludes
serialization and leaves the certificate independent of timing.
