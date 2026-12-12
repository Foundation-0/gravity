# Robust acceleration fits and exact perturbation checks

The committed SPARC bins favour MLS over the baryons-only baseline under
a matched swap test. They do not select a unique interpolation law.
Separately, the expanding AeST benchmark passes the scalar kinetic and
fast-speed tests. Its cold two-component reduction still has a gravitational
growth direction. These results concern different observables and
different reductions.

## EMPIRICAL-FIT

| Held-out mean absolute error, dex | Weighted least squares | Huber | Median estimators |
|---|---:|---:|---:|
| SPARC, MLS | 0.01461 | 0.01428 | 0.01591 |
| SPARC, simple MOND | 0.01800 | 0.01781 | 0.01907 |
| Group and cluster catalogue, power law | 0.19020 | 0.18854 | 0.18519 |
| Group and cluster catalogue, Hill saturation | 0.21494 | 0.21472 | 0.20585 |

[Data, fits and outlier tests](EMPIRICAL.md) give every family, parameter
count, χ² and contamination rate. The 25% stress changes the MLS acceleration
scale by up to 6.667, 0.679 and 0.209 in units of 10⁻¹⁰ m s⁻², averaging
the worst attacks at the two adjacent integer counts. The seven-bin
low-acceleration slope can become unbounded after two arbitrary replacements.

[Matched nulls and equivalence bands](INFERENCE.md) distinguish conditional
wins, unresolved pairs and the exact simple MOND / superfluid identity.
The 90 tests use one Holm correction. Their exchangeability assumption is
strong. Swapping whole sources lacks resolution for a rejection.

The two redshift reconstructions refer to the same 79 galaxies. Only
published curves are available. Free-amplitude H tracking needs minimum
multiplicative tolerances of 1.06510 and 1.02440 across their redshift
range. There is no independent redshift-bin score or p-value.

## EXACT-Q

[The reductions and proof contract](THEORY.md) define five separate tests.
[The 22 input boxes](boxes.json) yield [24 certificate leaves](certificates.json).
Five boxes pass their own universal tests, two have exact marginal witnesses
and the rest have negative or superluminal witnesses. None is unresolved.
The independent verifier reconstructs the vacuum Hessian by polarising
the Legendre transform, checks Schur signs and replays the covering splits.
It also checks [dyadic root enclosures](curves.json) by direct substitution.
A new box can exhaust its budget. The verifier rejects an unresolved proof.

- The tracking branch has a positive scalar velocity Hessian throughout
  $6\le k/Q_0\le24$, $-1/2\le z\le0$ with $K_B=\lambda_s=1$ and fast
  $c_s^2=3/4$. This uses the repository's flat-gauge reduction.
- The vacuum Schur zero at $k(1+z)=\sqrt8$ is a binding threshold.
  The fast oscillator remains regular. In the reduced baryon–AeST system
  the symmetrised growth determinant is negative throughout both boxes,
  even where dark self-gravity changes sign. There is no finite zero of
  that determinant here.
- The separate constant-speed Jeans comparison crosses at
  $k_J(0)\simeq0.25036$ inverse comoving Mpc. The Wave 11 kinetic test
  concerns homogeneous scalar curvature only. A full mixed perturbation
  theory and a separate baryon–phonon action are outside these reductions.

## Binary64 sampling

**COMPUTED (KNOWN-FRAMEWORK).** [Grid counts](grids.json) record failing
nodes at 16², 32² and 64². Each non-degenerate k,z rectangle is sampled
with couplings at their midpoints. Endpoints include the exact box edges
rounded to binary64. Centred grids sample cell centres. The default uses
factored minors and scalar margins. An optional NumPy run uses symmetric
eigenvalues for the vacuum Hessian and coupled source.

| Selected case | Failing endpoint nodes | Failing centred nodes | Exact outcome |
|---|---|---|---|
| Tracking branch | 0 / 0 / 0 | 0 / 0 / 0 | K positive, fast speed admissible |
| Vacuum thin crossing | 1 / 1 / 1 | 0 / 0 / 0 | Negative Schur value at k = 2.827, z = 0 |
| Vacuum rounded endpoint | 0 / 0 / 0 | 0 / 0 / 0 | Lower k bound squares to less than 8 |
| Near-luminal coupling | 0 / 0 / 0 | 0 / 0 / 0 | Squared speed exceeds 1 by 10⁻²⁰/4 |
| Coupled high k | 256 / 1024 / 4096 | 256 / 1024 / 4096 | One growth direction |
| Jeans rounded endpoint | 0 / 0 / 0 | 0 / 0 / 0 | Negative margin at the upper z bound |

The thin crossing isolates grid placement. The other misses test deliberate
rounding at known boundaries. At the Jeans corner, evaluating k² first gives
a binary64 margin near +9.09 × 10⁻¹³ while the exact margin is
−(42903/20) × 10⁻¹⁸. NumPy 2.5.4 on the reference Linux run flagged one
endpoint at each resolution in the rounded vacuum case. All other counts
agreed. Near zero the result can depend on evaluation order and the
eigensolver. No isolated interior instability was found in the physical
benchmark. These controls have no fitted astrophysical likelihood.

## Reproduce

From this directory use Python 3.14, a C11 compiler and GMP development
headers. The main checks use the Python standard library. They require
no network, GPU, model weights or Lean installation.

```sh
bash check.sh
python3 -I -B test_gmp.py --benchmark
# Optional comparison in an environment containing NumPy
python3 -I -B grids.py --eigen
```

The shell script regenerates each report in memory, checks it against the
committed file, replays proofs and runs the tests under isolated Python,
optimised Python and warnings as errors. It also runs ASan and UBSan.
[The C instructions](C.md) give the direct interface and throughput
measurement. To refresh results intentionally, run `empirical.py`,
`inference.py`, `search.py`, `curves.py` and `grids.py` in that order
without `--check`, then repeat the checks.

Prepared with AI assistance. No independent scientific review is claimed.
Code follows the repository's Apache-2.0 licence. Documentation and results
follow CC BY 4.0.
