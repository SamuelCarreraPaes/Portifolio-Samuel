# G6a — Cubic-order solvability near the scalarization onset

Known EsGB gravity benchmark, same normalization and horizon-fixed expansion as
G5b. F(phi)=alpha phi²/2−beta phi⁴/4. No new theory.
Reference: Silva et al., PRD 99, 064011 (2019), doi:10.1103/PhysRevD.99.064011.

Set x=2/r (background M=1), phi=epsilon u+epsilon³ v, alpha=alpha_c+
epsilon² a2. Metric m=1+epsilon² m2, delta=epsilon² d2 from G5b,
N=1−x m. Define P=exp(delta)N and B=exp(delta)(N−1)(N_r+2N delta_r).
Scalar equation following from the reduced action is (P phi_x)'−2 F_phi B'=0
where primes here denote x derivatives. P0=1−x, B0=−x³/2,
P2=(1−x)d2−x m2,
B2=x³[−d2/2−m2−x m2_x/2+(1−x)d2_x].
At cubic order,
(P0 v')'+3 alpha_c x² v+(P2 u')'+3 a2 x² u−3 beta x² u³−2 alpha_c u B2'=0.
Boundary conditions u(0)=v(0)=0, u(1)=1, v(1)=0, no singular horizon mode.
Self-adjoint zero-mode projection fixes a2:
a2=[∫P2 u'^2 +3 beta ∫x²u⁴ +2 alpha_c(B2(1)−2∫u u' B2)]/[3∫x²u²].
The physical branch control alpha/M_ADM² has coefficient
a2_ADM=a2−2 alpha_c m2(infinity) at fixed dimensionless beta/M_background².
Holding dimensional couplings in fixed ratio rather than a fixed beta in
horizon units changes beta only at higher order.

Pre-execution gates:
- beta/M_background²=0,.25,1,2; calculate continuum integral coefficients
  with two cutoffs/tolerances; require absolute agreement <1e-6.
- Recover positive test-field cubic coefficient with P2=B2=0.
- Independent numerical P1 Galerkin projection and bordered solve for v and
  a2 on 100,200,400 elements, using the mesh's ground eigenvector normalized
  at the horizon and the continuous G5b metric response. Fine a2 absolute
  agreement with quadrature <1e-3, residual <1e-8; v_h=0.
- Check linear dependence on beta (positive slope) and report zero of the
  physical mass-normalized coefficient; do not equate side of bifurcation
  with coupled stability, dynamics, or observational evidence.
- This is an expansion through scalar order epsilon³ / metric order
  epsilon², not a full nonlinear solution. Metric order epsilon⁴ unresolved.

Run from repository root:
python 07_relativistic_geometry/bifurcation.py --output results/g6a_bifurcation.json
