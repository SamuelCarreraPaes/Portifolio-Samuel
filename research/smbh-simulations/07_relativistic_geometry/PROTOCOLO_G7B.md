# G7b — Coupled polar local characteristics

The EsGB action is R − (∇phi)^2/2 + F(phi) G_GB with the G6b quartic coupling.
Use local static orthonormal frame with signature (-+++). Define the Riemann
double-dual tensor P by the Ricci contractions in the script. The metric
equation is G_ab + 4 P_acbd ∇^c∇^d F − T_ab/2=0, and scalar equation
□phi+F_phi G_GB=0. Freeze background coefficients. For derivative
replacement ∂_a∂_b→k_a k_b, principal curvature variation is
δR_abcd=(k_c k_b h_ad+k_d k_a h_bc−k_d k_b h_ac−k_c k_a h_bd)/2.
Principal metric equation is δG_ab+4 δP_acbd S^cd+
4 F_phi P_acbd k^c k^d δphi=0, S=∇∇F. Scalar equation is
k² δphi+2F_phi P^abcd δR_abcd=0. All index operations in the orthonormal
frame. Non-principal terms are not included.

For nonzero frequency set h_0a=0 using principal diffeomorphism gauge.
The six spatial equations and scalar equation form the pencil
A omega²+B |k_spatial|². Reflection in direction 3 with k in plane (1,2)
gives a 2×2 odd block and 5×5 even block; verify block separation and absence
of terms linear in omega. Remove the expected zero roots (one odd and
three even) only when separated clearly from the nonzero roots. Verify
the full time-index metric constraints on nonzero eigenvectors.
This diagnostic tests propagation along sampled real directions; not
proof of strong hyperbolicity, absence of ghosts in generic directions,
finite-l mode stability, nonlinear stability, or global causal structure.

Reference Minamitsuji, Mukohyama, Tsujikawa, PRD 109, 104057 (2024),
arXiv:2403.10048; note 4 corrects the large-radius instability claim
in arXiv:2305.05185. Their Fig. 3 is an independent angular control:
phi_h=.15, alpha_p=-10, eta/r_h²≈1.0257 under
xi=eta/8*(phi²+alpha_p phi⁴), i.e. eta/r_h²=a, alpha_p=-b/(2a)
in our r_h=2 convention. Tune a at fixed b/a=20; compare angular
polar squared speeds near the horizon with .78 and 1.30 (rounded).

Gates specified after the first single-case and published-control
explorations, before running the full scan:
- published tuned a within 5e-5, two squared speeds within .005;
- Schwarzschild all 3 nonzero roots =1 within 1e-10;
- verify background metric equations independently, max residual 1e-8;
- at every direction verify zero-root residual <1e-6, imaginary
  parts of nonzero roots <1e-8, squared speeds >.05 (if not, fail and
  inspect zero-root separation and possible instability);
- complete field-equation residual <1e-8 at each nonzero root;
- axial directional squared speed agrees with G7a interpolation
  P0(cos²theta/S0+sin²theta/W0) within 1e-8;
- radial even roots agree with sorted tensor speed and local scalar speed
  from G6c1 (P/K)/(exp(2delta)*N²) within 1e-7;
- near infinity x=1e-5 all roots approach 1 to 1e-7;
- sample x=2/r from 1e-5 to 1−1e-5 using log/linear/log gap grids
  (25/50 subdivisions) and 5/9 angles from 0 to pi/2; compare extrema
  within .001 absolute. Background integration cutoffs 1e-6 and 1e-7,
  tolerances 2e-10 and 2e-12. Horizon itself not sampled.
- Preserve precise scope: these are local high-frequency characteristic
  phase speeds relative to local metric light speed, not travel times.

Run from repository root:
python 07_relativistic_geometry/polar_characteristics.py --background results/g6b_coupled_branch.json --output results/g7b_polar_characteristics.json
