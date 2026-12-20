# G5a — Nonlinear scalar saturation on a fixed Schwarzschild background

Reproduction benchmark, not a new gravity model. Units G=c=M=1. Action convention
R - (∇φ)^2/2 + F(φ) G_GB, F=αφ²/2−βφ⁴/4, β>0 (couplings in units M²).
See Silva et al., Phys. Rev. D 99, 064011 (2019), DOI 10.1103/PhysRevD.99.064011
for the higher-order coupling and stability context. This test does not solve
their fully coupled gravitational perturbations.

For x=2/r, solve -[(1−x)φ_x]'=3x²(αφ−βφ³), φ(0)=0, regular horizon.
Compute nodeless nontrivial static solutions using horizon shooting and an
independent P1 weak discretization (initialized using the shooting profile).
Control: αcrit from the G4c shooting code, β=1, spherical sector.

Acceptance gates specified before numerical execution:
- Seven supercritical coupling ratios 1.01,1.025,1.05,1.1,1.25,1.5,2,
  check nonnegative profiles and boundary residual below 1e-9.
- P1 meshes 100,200,400; finer amplitude agrees with shooting to 0.1%,
  fine-mesh residual infinity norm below 1e-8.
- Energy functional 1/2∫(1−x)φ_x²−3α/2∫x²φ²+3β/4∫x²φ⁴ negative.
- Near-onset amplitude log-log slope 0.5±0.05 (first three samples).
- β=2 scaling φ -> φ/sqrt(2) at coupling ratio 1.25 to relative 1e-7.
- For ratios 1.25,1.5,2, finite-box radial scalar operator on trivial background
  has negative lowest eigenvalue, nontrivial branch nonnegative, at both boxes
  [-120,200],dx=.2 and [-180,300],dx=.1.
- Analytic positivity check: for ψ0=rφ>0, linearized radial operator L satisfies
  Lψ0/ψ0=2β f G_GB φ² >=0. For smooth compactly supported v,
  ∫v L v = ∫ψ0²[(v/ψ0)']² + ∫(Lψ0/ψ0)v² (tortoise derivatives).
  This controls fixed-metric scalar perturbations, not coupled metric modes.
- A nonnegative operator does not imply dynamical attraction or a universal
  end state, and finite-box positive eigenvalues do not prove a positive gap.

Run from repository root:
python 07_relativistic_geometry/nonlinear_scalar.py --output results/g5a_nonlinear_scalar.json
