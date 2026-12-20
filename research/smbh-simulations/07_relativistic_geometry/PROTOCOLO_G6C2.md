# G6c2 — Zero-frequency nodal diagnostic in the radial sector
G6c1 finite Dirichlet boxes do not resolve arbitrarily slow modes near the
bifurcation. Explore static regular zero-frequency Jacobi fields using
nearby G6b solutions without adjusting the asymptotic scalar value.
This is a converged numerical nodal diagnostic, not a proof of global
positivity or a calculation of growth rates.

At fixed dimensional alpha,beta vary the horizon radius r_h=2s and phi_h=e.
The auxiliary integrator uses dimensionless alpha/s²,beta/s² and x'=s x.
Differentiate at fixed r. In G6c1 gauge the constraint n=A f_r+B f has
A_h=0; B_h=4 N'_h F_phi,h/D_h. Thus ds/de=B_h/(N_x,h−B_h v_h),
where N_x,h=−1−m_x,h and v_h=phi_x,h. This removes homogeneous mass
perturbation (check local constraint independently). The resulting regular
zero-frequency field may have nonzero constant at infinity; it is a
diagnostic, not itself a normalizable mode. For a regular self-adjoint
radial Sturm-Liouville problem with positive kinetic and radial coefficients,
a zero-frequency horizon-regular solution with a node in the exterior
indicates a negative radial eigenvalue in the full domain. No nodes sampled
does not prove global mode stability; endpoints and complete operator need
care. See Silva et al. PRD 99 064011 (2019) for the sensitivity to coupling.

Exploratory runs showed opposite asymptotic signs for the beta families;
the following convergence checks are specified after that exploration:
- central parameter increments 1e-5 and 5e-6; compare f(infinity) to 1e-7
  absolute and node radii to 0.5% relative where present.
- verify n=A f_r+B f within 1e-7 on exterior samples.
- verify zero-frequency Euler-Lagrange equation from G6c1 quadratic action
  with independent centered finite differences; max absolute residual 1e-5.
- report number of sampled sign changes, bracket each root; never assert
  all possible nodes detected. Near-horizon regular f_h>0 is fixed by
  normalization; negative f(infinity) implies at least one node.
- no growth rate, nonradial perturbation, nonlinear stability or full
  gauge-fixed strong hyperbolicity claims.

Run:
python 07_relativistic_geometry/zero_frequency.py --background results/g6b_coupled_branch.json --output results/g6c2_zero_frequency.json
