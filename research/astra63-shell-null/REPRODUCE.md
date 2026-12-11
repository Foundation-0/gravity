# Reproduction and provenance

All core checks run offline with Python 3.12.14 and its standard library
on a CPU. The full replay took about eight seconds here. Git 2.56.1 was
used for isolation and history. All calculations use Python standard library modules.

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
the common catalogue convention. The calculator uses full precision
after reading the locked target identifiers and radii.

## Source and recorded order

The analysis branch is **astra63/rising-baryon-null**.
Only research/astra63-shell-null is changed relative to the base.
The following commands reproduce the upstream comparison and check out
the completed research checkpoint in a new directory. The final publication
commit updates only documentation and its checksums.
The repository copy enables the optional function parity check, whereas
the standalone archive checks the printed formula independently.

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
power bounds and target-level counterexamples. No literature priority
or new law of nature is claimed.

The [SPARC error discussion](https://arxiv.org/pdf/1610.08981#page=3)
uses roughly 10% H I calibration and 25% stellar mass-to-light scatter.
These typical uncertainties and omitted disk geometry make the primary
budget ambitious. [Oman et al.](https://arxiv.org/abs/1706.07478)
show why small kinematic residuals need not guarantee accuracy.
[Marasco et al. Table 1 and the exclusions discussion](https://arxiv.org/html/1909.04048v1)
provide the position angle and alternate inclination used in the gas check.
