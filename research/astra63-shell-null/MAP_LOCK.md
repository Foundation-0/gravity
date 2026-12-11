# Auxiliary gas-map check · 2026-12-11 UTC

This is a feasibility diagnostic after the SPARC demonstration, before
reading pixels. Use only the HALOGAS DR1 v1 high-resolution column map of
NGC1003 (Heald et al., Zenodo 2552349). Its header and history were checked.
SHA256 c14ffdbfe8f99069dc49665469c23b0f2abd3e23d2b9a269defc947ec4b619e5.
The published warp is already known. Use the whole map for a design
stress check, no split, no figure of merit based on rotation outcomes,
no new targets. The velocity cube and velocity map are excluded.
Keep the original radii, nominal distance and SPARC gas contributions.

At inclination 67 deg, position angle 276.3 deg east of north, use a local
flat sky about the FITS centre. Use finite signed column pixels within
800 arcsec projected radius, fixed-plane deprojection and azimuthal
averaging at 1 arcsec bin width. Compute gas acceleration using a
Plummer-softened ring kernel with h = 0.6 kpc, midpoint quadrature in
azimuth (2048 points). Compare the three accelerations to the SPARC gas
terms allowing an arbitrary common positive conversion. Report the smallest
maximum fractional error, including whether 5% is feasible. Independently
vary inclination over 64, 67, 70, 70.4 degrees, centre over reference
and 10 arcsec east, h over 0.3, 0.6, 1.0 kpc. Report every combination.
Check the nominal result at half radial bin width and 4096 angles.
This diagnoses the fragility of a *flat* gas reconstruction, not the
true gas field in a known warped disk. No recalibration of the test.
