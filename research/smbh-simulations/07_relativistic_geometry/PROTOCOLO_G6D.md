# G6d — Radial bound-mode growth rates in known EsGB model

Use the exact static spherical exterior backgrounds G6b and the constrained
quadratic form G6c1. For perturbation exp(gamma t) with gamma>0, solve
-(P psi_z)' +(V-C_z)psi = -gamma² W psi.
The radial flux h=(P psi_z+C psi)/psi satisfies
h_z=V+gamma² W−(h−C)²/P.
Use t=log(x/(1−x)), dz/dt=−2/x and match at t=0.
At the regular future horizon and at infinity the bound mode decays along the
reference tortoise line: h tends to C+gamma sqrt(PW) and C−gamma sqrt(PW)
respectively. Include the first-order regular horizon correction in q=1−x,
fitting smooth coefficient limits W,P,C,V in q. At outer finite radius use
asymptotic decaying boundary condition. Coefficients from radial_stability.py;
interpolate on a uniform logit mesh using cubic splines. Repeat with refined
mesh/near-horizon boundary/outer radius.

Pre-execution checks:
- Schwarzschild positive coupling alpha=2 alpha_c has known tachyonic mode
  from G4c; match growth sqrt(-omega²) from FD in [-180,300], dx=.05 to
  relative 0.5%. Match residual <1e-8.
- For beta=.25 and e=.02,.04,.08, bracket gamma>0 using G6c2 node radius as
  numerical scale (not an assumed relation). Refine horizon/outer boundaries
  and coefficient mesh; relative growth agreement <2%.
- Independent mass-lumped Galerkin eigenvalue with nonuniform reference
  tortoise grid, central fine mesh and extended geometric tail meshes,
  coefficients extrapolated to horizon analytically using fitted Taylor
  limits for q below the cutoff; Dirichlet ends ≥10 decay lengths.
  Require negative eigenvalue and agreement in gamma <5% (refined grid).
- For beta=1, evaluate a finite set of positive gamma matching residuals,
  report sign changes only, no guarantee of completeness.
- Times normalized to ADM mass (physical gamma M_ADM; time/M_ADM its inverse).
  No nonradial, nonlinear, global hyperbolicity or observational assertion.
  Numerical mode growth does not imply any particular final state.
Reference: Blazquez-Salcedo et al., PRD 98,084011 (2018),
doi:10.1103/PhysRevD.98.084011.

Execution amended before completed results: use projective phase
theta=atan(h) continued through poles (match sin(theta_L−theta_R)) rather
than direct Riccati integration; same scalar equation and conditions.
Cap exterior radius at max(400,40/gamma) when the original outer boundary
would be excessively distant, without exceeding the initialized domain.
For Schwarzschild control bracket around the independent growth estimate.
The initial execution was interrupted with no result; retain all checks.

Run from repository root:
python 07_relativistic_geometry/growth_rates.py --background results/g6b_coupled_branch.json --nodes results/g6c2_zero_frequency.json --output results/g6d_growth_rates.json

The two methods share the G6c1 perturbation operator and G6b static backgrounds;
their agreement checks numerical spectral solution, not independent field theory
derivation. The scan of beta=1 backgrounds is finite and does not exclude all
negative modes. No nonlinear evolution was simulated.
