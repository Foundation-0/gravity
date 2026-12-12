# Reproduction and provenance

The Python verifier runs offline on a CPU using the standard library.
The original archive used Python 3.12.14. Its five JSON files, public data
and protocol locks are unchanged. Replaying those historical computations
uses floating point. The additional [certificate](METHOD.md#conservative-numerical-decisions)
uses rational enclosures and independently checks the decision tables.

## Standalone replay

Run these commands in the directory containing this document. The input
files are bundled. The verifier reads every output, recomputes it in
memory and rejects discrepancies. It includes additional high-precision
checks, direct witness reconstruction, two synthetic decisions, speed
distance tests, and a numerical convergence check. The checksum manifest
detects accidental changes. It is not an authentication mechanism.

~~~sh
sha256sum -c SHA256SUMS
python3 -B -O verify.py
python3 -B verify.py --negative
~~~

The first two commands must return 0. The last must return 1 and
report a failed independent halo ceiling. It increases U by one in a
memory copy, so file hashes cannot catch this corruption. No file
needs restoring. Do not treat a generic exception as a passed control.

To regenerate the JSON in a disposable copy, use the reference Python
version. Numeric JSON is rounded to eight decimal places. Small platform
differences in the final decimal may trigger a byte mismatch. The score
reader verifies the original frozen design digest before loading velocities.

~~~sh
python3 -B shell.py
python3 -B score.py
python3 -B overlap.py
python3 -B diagnostics.py
python3 -B gasmap.py
python3 -B verify.py
sha256sum -c SHA256SUMS
~~~

To exercise the prospective calculator, here are two synthetic cases.

~~~sh
python3 -B decide.py UGC00731 32.77873221 73.85891290 --sigma 0.45 --bias 0.5
python3 -B decide.py NGC1003 86.65964676 107.69578590 127.17342007 --sigma 0.08 --bias 0.05
~~~

The first rejects the cusp ceiling and the second rejects the two local
laws under the hypothetical bounds. The software cannot establish the
observational preconditions. Actual input must be newly obtained,
independently calibrated circular speeds at the frozen angular labels in
the common catalogue convention. The calculator parses decimal arguments
exactly and derives the coefficients from the locked radii. Use the
returned decisions, never the rounded reference fields in the archive.

## Exact replay and independent integer check

Run from here in the repository. A successful comparison is silent.
The C11 verifier requires GCC with `__int128`. The second build disables
inlining to reduce compiler memory during sanitizer instrumentation.

~~~sh
export CUDA_VISIBLE_DEVICES=""
tmp=$(mktemp -d)
python3 -I -B verify.py > "$tmp/plain"
python3 -I -O -B verify.py > "$tmp/optimized"
python3 -I -B -W error verify.py > "$tmp/warnings"
cmp "$tmp/plain" "$tmp/optimized"
cmp "$tmp/plain" "$tmp/warnings"
src=../../c/shell_envelope_verify.c
gcc -std=c11 -O3 -Wall -Wextra -Werror "$src" -o "$tmp/check"
python3 -I -B certify.py --export > "$tmp/certificate"
"$tmp/check" < "$tmp/certificate"
python3 -I -B certify.py --c "$tmp/check"
gcc -std=c11 -O3 -Wall -Wextra -Werror -fno-inline -fno-omit-frame-pointer \
    -fsanitize=address,undefined -fno-sanitize-recover=all -no-pie "$src" -o "$tmp/san"
python3 -I -B -W error certify.py --c "$tmp/san"
python3 -I -B decide.py UGC00731 34.40572720 72.23191790 --sigma 0 --bias 1.626995
~~~

The last command must retain both hypotheses. The verifier also checks
a root exactly at both cutoffs and perturbations of $10^{-22}$ km/s.
The two readers must reject 69 altered certificates at the intended checks.
The changes include inward rounding, an increased or zeroed separation,
inverted slopes, decreasing mass, a blocked chord, shifted calibration,
branch substitution, and inconsistent speeds, baryons or gas mismatch.
These are data mutations. A crash or a generic parse error fails the test.

The stream has space-separated integers and one record per line. Indices
start at zero. The table and branch records follow README order.

| Tag | Contents in order |
|---|---|
| T | Case, lower and upper scales × $10^{12}$, ceiling and two upper quantiles × $10^9$, then margin, noise, bias, halo cutoff, law cutoff and power fraction × $10^4$ |
| B | Branch, powers $u$ floored at $10^{15}$, adverse speeds and lower margin × $10^9$ |
| X | Two observed speeds, bias and former printed margin × $10^9$ |
| P, E | Point ordinates, then interval lows and highs at radii 1, 2, 3 |
| S | Witness index, both scales, H and halo baryons × $10^8$, power floors × $10^{15}$, speeds × $10^8$ |
| G | Variant index, second and third relative force ratios and mismatch × $10^8$ |

Python checks the complete search, archived sources, NFW fits and
published text. C independently reconstructs the three operational
cases from the five fixed catalogue rows. It checks the enclosures,
strict inequalities, shell constraints, stress records and gas arithmetic.
It takes the exported gas ratios as inputs. It does not read the FITS
image, repeat the full search or authenticate the stream. Use the repository
checksum manifest for the C source and the local one for this dossier.

## Source and recorded order

These commands describe the original research checkpoint, before
the conservative threshold correction. The repository copy enables the
optional function parity check. The standalone archive checks the printed
formula independently.

~~~sh
git clone --no-checkout https://github.com/Foundation-0/gravity.git gravity-replay
cd gravity-replay
git fetch origin refs/pull/32/head
git fetch origin 726a39b5261e842fb4e45a837708f63fbadd6f28
git switch --create replay/shell-null b31ddf67cbd3e88fdae4845d708fa792b379be1e
git diff --stat HEAD 726a39b5261e842fb4e45a837708f63fbadd6f28
sha256sum wave3_empirical_audit.py
git switch --detach 14d6d8e062be145ca20f509788468775c3b898d0
cd research/astra63-shell-null
sha256sum -c SHA256SUMS
python3 -B -O verify.py
~~~

[Base](https://github.com/Foundation-0/gravity/tree/b31ddf67cbd3e88fdae4845d708fa792b379be1e)
and [PR head](https://github.com/Foundation-0/gravity/tree/726a39b5261e842fb4e45a837708f63fbadd6f28)
were confirmed by Git and the PR metadata. The changes concern README.md
and SHA256SUMS only. The Wave 3 source SHA-256 is
b60038ff0cec5f2ff108c98b8db04420dbc564abde4350482c225fc4a4d343ba.
The verifier uses the pinned function directly only when present and
hash-matched. It checks 130 evaluations across both branches.
No repository certificates have been modified.

| UTC on 2026-12-11 | Checkpoint | Content |
|---|---|---|
| 23:03:33 | 102a5b9f7ec617b16a931844e022aef6210df170 | [Primary protocol](LOCK.md) before target search and scoring |
| 23:05:34 | 1bf074e104afcf8dfadd4167062775484d5ec676 | [Target choices](design.json) locked before score script |
| 23:06:16 | 24f61d2b0e7fb49e8382f51308b8e5646aca3bfa | [Descriptive rotation results](scores.json) |
| 23:06:50 | 313487752fa7e3b33686027ac26aaefc9a569834 | [Exploratory identifiability supplement](EXTENSION.md) |
| 23:08:05 | cd2c6eb0d55d7a0e6251b8804971ea30b66223a5 | [Overlap witnesses](overlap.json) |
| 23:09:49 | f81aeb6ee855256948d41d83b7240a8947021bcb | [Column-map protocol](MAP_LOCK.md) before pixel analysis |
| 23:10:29 | 486459b8fbdcf3ebb44efa4a98cc551308ed0de1 | [Gas-force results](gasmap.json) |
| 23:12:30 | 276e5c5ceed6f437e4d8e8c3db9b43332c5e139f | [Power controls](diagnostics.json) and verifier |

These are local chronology records without public timestamp attestation.
The search reads only the design fields of the public tables, which also
contain the outcomes. This is procedural separation with no blind custodian.
The gas check was scheduled after the archival illustration and knowledge
of published warp evidence. It uses a column map derived from velocity-masked
radio data, so it is a feasibility diagnostic only.

## Public tables and radio image

1. F. Lelli, S. S. McGaugh and J. M. Schombert, [AJ 152, 157 (2016)](https://doi.org/10.3847/0004-6256/152/6/157).
   Unmodified galaxy sample and mass models downloaded 2026-12-11 from
   [SPARC](https://astroweb.case.edu/SPARC/). Byte digests match both files
   of [Zenodo 16284118, v1](https://zenodo.org/records/16284118), CC BY 4.0.
   Sample MD5 6181df386bfc05868a3700c196e800da, models MD5
   fe6188538c3f5504f70f486ff6b4d29c. The files include 175 and 3,391 data
   lines after 98 and 25 header lines respectively. Galaxy records are split
   on whitespace because the sample's printed fixed-width schema does not
   match its actual offsets. Mass-model corner verification separately uses
   the published fixed-width positions.
2. G. Heald and the HALOGAS team, [WSRT HALOGAS DR1 version 1](https://zenodo.org/records/2552349),
   12 February 2019, CC BY 4.0. NGC1003-HR_coldens.fits was retrieved
   2026-12-11, MD5 7fa1da4ac8502b3a7bf9e6aaa9851931. Bundled losslessly
   with gzip. SHA-256 of the decompressed file is
   c14ffdbfe8f99069dc49665469c23b0f2abd3e23d2b9a269defc947ec4b619e5.
   Its BUNIT card is inherited from the intensity image. The FITS history
   identifies a masked column conversion. Only relative values enter.
   Beam approximately 20.22 × 13.37 arcsec, pixel 4 arcsec. Survey
   description by [Heald et al. (2011), A&A 526 A118](https://ui.adsabs.harvard.edu/abs/2011A%26A...526A.118H/abstract).
   This work uses WSRT HALOGAS-DR1 data. ASTRON, the Netherlands Institute
   for Radio Astronomy, operates the Westerbork Synthesis Radio Telescope
   with support from the Netherlands Foundation for Scientific Research NWO.

The data carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Numerical derivatives and summaries here are new calculations. AI-authored
research draft with code under Apache-2.0 and documentation and results
under CC BY 4.0 following the repository convention.

These optional commands check the upstream bytes without overwriting inputs.

~~~sh
mkdir -p upstream-recheck
curl -fLsS https://astroweb.case.edu/SPARC/MassModels_Lelli2016c.mrt -o upstream-recheck/models
curl -fLsS https://astroweb.case.edu/SPARC/SPARC_Lelli2016c.mrt -o upstream-recheck/sample
curl -fLsS 'https://zenodo.org/records/2552349/files/NGC1003-HR_coldens.fits?download=1' -o upstream-recheck/map
cmp upstream-recheck/models data/MassModels_Lelli2016c.mrt
cmp upstream-recheck/sample data/SPARC_Lelli2016c.mrt
gzip -dc data/NGC1003-HR_coldens.fits.gz | cmp - upstream-recheck/map
~~~

## Context and priority

[Halo acceleration relations](https://academic.oup.com/mnrasl/article/488/1/L41/5528363),
[hooks and bends](https://arxiv.org/abs/2307.09507) and
[Renzo's rule](https://arxiv.org/abs/2508.03569) already motivate using
radial structure to test acceleration laws. Spherical, decreasing
density is a familiar [halo modeling assumption](https://academic.oup.com/mnras/article/443/4/3712/1014379).
The proposed contribution in this dossier is the finite-ring feasibility
criterion combined with explicit calibration limits, velocity-distance
power bounds and target-level counterexamples. The concave envelope, signed second
difference, weighted variance, interval arithmetic and Lipschitz argument
are standard tools. The correction concerns their application to the locked
numbers and a reproducible false rejection. No literature priority or new
law of nature is claimed.

The [SPARC error discussion](https://arxiv.org/pdf/1610.08981#page=3)
uses roughly 10% H I calibration and 25% stellar mass-to-light scatter.
These typical uncertainties and omitted disk geometry make the primary
budget ambitious. [Oman et al.](https://arxiv.org/abs/1706.07478)
show why small kinematic residuals need not guarantee accuracy.
[Marasco et al. Table 1 and the exclusions discussion](https://arxiv.org/html/1909.04048v1)
provide the position angle and alternate inclination used in the gas check.
