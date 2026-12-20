# G7c3 — Complex growing-mode spectral matching

Scope: G6b static spherical exteriors, G7c1 reduced polar l=2 operator, G7c2
asymptotic condition approximations. Convention exp(s t). Re(s)>0 describes
growth; Im(s) nonzero describes oscillation. Search rectangle
Re(s)=[.025,1], Im(s)=[-.6,.6]. Not damped QNMs or all modes.

Method: use G7c2 coefficient profiles A(z)+s^2 B(z), with horizon polynomial
and central/tail interpolation; independently check actual complex reduction
at 6 interior radial points and 3 complex frequencies. Fixed outer cut
z=100 (coarse)/180 (fine) to avoid nonanalytic s-dependent cutoffs.
Horizon start q_h=2e-6/1e-7, leading limiting matrix; outer local matrix
negative-real spectrum. Finite cutoffs and leading asymptotic conditions
remain approximations. Horizon/outer conditions require two eigenvalues
on either side of the imaginary axis.

At each endpoint, ordered complex Schur plus Sylvester correction gives
the oblique spectral projector (not the orthogonal Schur projector).
Apply it to the same two coordinate seeds; wedge the resulting columns.
This removes arbitrary eigenvector phase; a spectral projector is analytic
where the spectrum is separated, and the chosen frame is analytic where
it is nondegenerate. Normalize by positive real norm, not complex phase.
Integrate the six-coordinate compound ODE with endpoint eigenvalue sum
subtracted (nonvanishing analytic scalar factor). Real norm control
preserves phase. Pair the two wedges to form the determinant; independently
propagate QR/Magnus at three points in each profile, tracking accumulated
phase and the same scalar factor. Sample interior projector rank/gap on a
15x15 grid; not a validated analytic certificate. Test conjugation at
three points; contour sampling otherwise uses conjugation symmetry.

Winding is the sum of principal arguments of consecutive determinant
ratios around a counterclockwise closed rectangle divided by 2*pi.
Reference: Humpherys & Lytle, Root following in Evans function computation,
SIAM J Numer Anal 53 (2015); Blazquez-Salcedo et al. PRD 102, 024086 (2020),
arXiv:2006.06006. Only numerical winding evidence for the approximate
operator and selected compact region, not an interval proof of analyticity
or absence of zeros. No direct proof of endpoint convergence.

Exploration: uniform 12/24 intervals per edge gave a spurious winding -2
on the known stable Schwarzschild control (phase aliasing). 48 and 96
intervals gave 0; largest phase increments at 96 still exceeded 1 rad.
Unstable Schwarzschild alpha=20 gave winding 2 at 96 intervals on both
profiles. Do not use the coarse exploratory counts as physical evidence.

Gates declared after exploration and before complete run:
- G7c2 profile gates and complex interpolation/affine error <3e-5.
- Spectral projector residual <1e-10; seed wedge norm >1e-8 and normalized
  seed wedge margin >1e-4, at all evaluated boundary/interior points.
- Independent manufactured oscillatory control: two shifted Pöschl-Teller
  channels y''=[(s +/- i*.23)^2 - 2*.4^2 sech^2(.4 z)] y; exact bound roots
  s=.4 +/- .23i. Recover both by root solve, error <1e-6, residual <1e-7,
  winding 2. Algebraic winding of polynomial with same type of roots =2.
- Physical controls: alpha_critical Schwarzschild winding 0; alpha=20
  Schwarzschild winding 2, from independent scalar FD reference rates.
- For each physical case/profile start with 64/96 intervals per edge,
  double obligatorily, then bisect every segment with phase increment >.65
  rad or neighboring magnitude ratio >1.6; all final increments <.66 rad,
  min sampled determinant magnitude >1e-4, doubled-grid winding equals
  final adaptive count, and both endpoint/discretization profiles agree.
- Conjugation residual <1e-9; complex QR/wedge difference <3e-4.
- Record all results including any nonzero winding. No assertion of zero
  for non-control backgrounds. Root localization would be a follow-up if
  a nonzero count appears. Real s near zero, high frequency or high
  growth, other multipoles, nonlinear instabilities remain untested;
  three previously found radial instabilities remain.
- The manufactured pair verifies complex-zero detection but is not a
  physical black-hole model. QR shares operator and endpoint conditions.

Run from smbh-simulations:
OPENBLAS_NUM_THREADS=1 python 07_relativistic_geometry/polar_complex_modes.py --background results/g6b_coupled_branch.json --output results/g7c3_complex_modes.json --workers 4

Supplementary root localization after starting the full run (not a
predeclared gate): with both ComplexProfile(20,1,0,2,fine) profiles,
Brent solve the real part of match_complex(s)[0] on each independent
scalar_reference(20,2) rate +/- .001 (xtol=1e-10). Evaluate the
absolute complex residual at the numerically returned root. Results in
g7c3_real_root_crosscheck.json. This crosscheck locates the known roots
in addition to merely counting them.

Results packaging: run
python 07_relativistic_geometry/g7c3_pack_results.py results/g7c3_complex_modes.json
to produce readable summary (all metrics without curves), plus lossless gzip
archives for the controls and groups of three backgrounds. Each archive is
verified by decoding it and comparing its contents with the original data.
The archive groups retain all final contour sample coordinates and complex
determinants. Intermediate uniform grids are subsets of the final contour.
