# G6c1 — Coupled radial perturbation quadratic form and finite-box tests
Known EsGB model G6b. Work in spherical polar-areal gauge in the exterior.
For time-dependent fields, the reduced Lagrangian modulo boundary terms is
the static radial Lagrangian of G5b plus
e^(-delta) r² phi_t²/(2N) +4 e^(-delta)(1−N)F_phi phi_t N_t/N².
The latter follows from the spherical Gauss-Bonnet divergence
4 ∂r[e^delta(N−1)(N_r+2N delta_r)] −4 ∂t[e^(-delta)(1−N)N_t/N²].
The lapse constraint linearized about a static solution:
−D n' + E_N n + F2 f'' + F1 f' + F0 f=0,
D=2r−4C(3N−1), C=F_phi phi_r. n=delta N, f=delta phi.
Use the local fixed-mass perturbation n=A f'+B f, A=F2/D,
B=(E_N A−D A'+F1)/D; require leftover f coefficient vanish on background.
Homogeneous static mass perturbations excluded. Compact supported trials
have n=0 outside support; the linear momentum constraint must also be
consistent by the time diffeomorphism identity and zero exterior integration
constant. This is a radial sector calculation only.

Take Hessian of static L with respect to N,N_r,phi,phi_r, hold lapse fixed
after imposing its linearized constraint. Substitute n, integrate f'' terms
by parts; temporal kinetic coefficient K from the time-dependent action
including mixed N_t phi_t. Transform to ψ=r f and Schwarzschild reference
tortoise z=r+2 ln(r/2−1), yielding weight W, stiffness P and spatial form
integral (P ψ_z²+2 Ccross ψ ψ_z+V ψ²) dz. Mass-lumped FEM with Dirichlet boundaries.

Gates prior to execution: recover W=P=1 and V−Ccross_z=Schwarzschild
scalar potential to 1e-7 absolute in control; leftover lapse constraint
coefficient <1e-7 absolute on exterior sample; positive W and P in each
sample and quadrature node; report lowest eigenvalue in two boxes without
declaring stability from positive eigenvalues. Static background cutoff and
finite box exclude the near horizon/infinite tails, particularly important
near bifurcation. No claim of nonradial stability, full strong hyperbolicity,
or nonlinear dynamical attraction. Negative variational eigenvalue, if
convergent, is evidence for radial instability; positive finite-box eigenvalues
alone are not evidence of global absence of negative modes.

Extension after initial successful run, before rerun: independent finite
difference eigenvalue control (G4c spectrum) at alpha/alpha_crit=.5 and 2
in box [-28,300], dx=.1; sign agreement and absolute difference <1e-5.
Sample compact radii x=1e-8..1−1e-6 using 1400 points (logarithmic near
endpoints), W and P positive and leftover lapse coefficient <1e-7. This
extends the samples beyond the outer nodes in G6c2 but is still not an
analytic global sign proof. Preserve original scope and criteria.

Run:
python 07_relativistic_geometry/radial_stability.py --background results/g6b_coupled_branch.json --output results/g6c1_radial_stability.json
