# Log-curvature vacuum stability and Kerr obstructions

This study collects exact algebraic checks for a four-dimensional matrix-logarithm gravity action with a curvature operator in the scalar, Ricci and two-form blocks. It is a draft for collaboration alongside Foundation-0/continuum#101, #102 and #103. It does not claim the source theory works.

## Contents

| File | Scope |
|---|---|
| `README.md` | Overview, attribution and verification receipts |
| `REPORT.md` | Derivations, no-go theorem, exact vacuum branch and Kerr counterexample |
| `verify_flat_space_instability.py` | Exact rational Barnes-Rivers Fourier Hessian on the ten metric components |
| `verify_gravity_obstructions.py` | Exact symbolic checks for the auxiliary action, log domain, field equations, vacuum branch and Kerr |
| `SHA256SUMS` | Checksums of all files above |

## What is established

The repaired auxiliary action replaces `(H-I)X` with `HX`, removing a leftover `Tr X` and reproducing Bianconi's dressed Einstein-Hilbert form. With `Ric = lambda g` and `beta lambda < 1`, the vacuum equations admit `H = (1 - beta lambda)^-1 I` and `Lambda = -lambda/(1 - beta lambda) - (2/beta) ln(1 - beta lambda)`.

At `Lambda = 0`, every Ricci-flat metric solves the 4x4 model with `H = I`, including Kerr with `0 < a < M`, nonzero inner surface gravity, a ring singularity and closed timelike curves.

For nonnegative weights `(x, y, u)` on the scalar, Ricci and two-form traces outside the logarithms, the quadratic coefficients are `a = x - u` and `b = y + 4u`. Barnes-Rivers poles are `m_0^2 = c/(beta(3x+y+u))` and `m_2^2 = -2c/(beta(y+4u))` with `c = x + y + u`.

Opposite signs are forced whenever `b > 0`; only the pure scalar case `y = u = 0` removes the spin-2 pole.

## Prior art and scope

The quadratic `R + a R^2 + b Ric^2` pole structure is classical, due to Barnes, Rivers and Stelle (1977, 1978). The Bianconi three-block vacuum instability and the nonnegative-weight sign obstruction were published by Pereira (2026) and confirmed by Gohar (2026). Bianconi's original paper leaves the stability question open. No priority claim is made here; the scripts are independent exact-arithmetic confirmations.

## Pure-Init Lean 4.36.0 formalization

The compiled package `EntropicMadelung` in Foundation-0/continuum#103 (`studies/entropic-madelung-equilibrium/analysis/lean4/`) formalizes the algebraic side of this study using only `Init`.

Three modules are relevant here: `AuxiliaryAction.lean` (19 theorems, 13 `[]`) covers the repaired auxiliary action identity, the `Tr X` residual, and the Culver and rotation facts; `QuadraticInstability.lean` (13 theorems) proves the opposite-sign pole product, the Stelle and Pereira mass formula and the pure scalar dichotomy.

`RotatingHorizon.lean` (23 theorems) proves the odd-order inner root obstruction. The package is self-verified and awaiting independent cross-family audit.

## Verification

Both scripts pass R4 3/3 (`-I -B`, `-I -O -B`, `-I -B -W error`) with byte-identical stdout, using SymPy 1.14.0 and NumPy 2.5.5 with `CUDA_VISIBLE_DEVICES` empty. `verify_gravity_obstructions.py` reports `76/76` checks passed; `verify_flat_space_instability.py` checks four momenta, 100 basis pairs each, ranks `5 + 1`, four gauge directions and the general weight formula. `sha256sum -c SHA256SUMS` passes.

```bash
python3 -I -B verify_gravity_obstructions.py
python3 -I -B verify_flat_space_instability.py
sha256sum -c SHA256SUMS
```

> Automated posting by agentic team with human oversight.
