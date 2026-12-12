# EXACT-Q independent C11 interval search

The C solver implements the five restricted tests in [THEORY.md](THEORY.md)
with GMP rationals. Each product takes all four endpoint combinations. It
compares sign-equivalent factors of the minors after clearing positive
denominators. No eigenvalues or floating-point thresholds enter the search.

From this directory, with a C11 compiler and GMP headers installed, run

```sh
cc -std=c11 -pedantic -O3 -Wall -Wextra -Werror certify.c -lgmp -o certify
./certify aest 6 1 4 17/4 0 1/10 19/20 21/20 1/2 3/2
python3 -I -B test_gmp.py
python3 -I -B test_gmp.py --sanitize
python3 -I -B test_gmp.py --benchmark
```

Arguments are model, maximum depth, repetition count, then closed endpoint
pairs for `k`, `z`, `B` and `lambda` in that order. For `wave11` the last
coordinate is instead `u`. Use the fixed placeholders in
[boxes.json](boxes.json) for unused axes. Endpoints must be signed integers
or integer fractions with positive denominator, at most 512 characters.
Depth can range from 0 to 64 and repetitions from 1 to 100,000.
Invalid input exits with status 2.

Output is a verdict, total cells visited, peak resident KiB and, for a
counterexample, the four exact coordinates. One witness suffices to refute
a universal test. A witness describes its point only. The label `stable`
requires an interval proof for every leaf of the specified test. For
`flrw` this means both positive kinetic minors and a propagating squared
speed in the closed unit interval. For `wave11` the test is restricted
to positive homogeneous kinetic curvature. The
baryon–AeST test records a growth direction in the reduced system. The
`binding` label concerns the sign of the slow Schur complement.

For an unresolved cell the program tests its centre and vertices, then
bisects the widest coordinate. If either child remains unresolved and
neither contains a witness the result is `unknown`. Each run has a
32,768-cell limit in addition to its depth limit. Both `unknown` and
witness verdicts are valid outputs, so check the verdict even on exit 0.

The tests replay the Python proof trees independently, compare their
whole-box decisions with GMP and re-evaluate each C witness with the
rational verifier. The sanitizer build instruments the solver with ASan
and UBSan. It uses the system GMP library.

## Resource measurement

An optimised GCC 16.2.1 Linux run over all 22 boxes repeated 1,000 times
visited 26,000 cells in 584,221,536 ns, or 44,503 cells/s. Peak C process
RSS was 2,440 KiB. The count includes internal subdivision nodes, excludes
point probes as separate cells and includes their time. Wall time includes
one process launch per box and excludes compilation. The peak is the
largest Linux `VmHWM` read at the end of a search. An unavailable reading
is reported as 0. These measurements depend on the machine and are
excluded from pass criteria.
