# G6b — Fully coupled static spherical EsGB branch

Known model R−(grad phi)^2/2 + F(phi) G_GB, F=alpha phi²/2−beta phi⁴/4.
Conventions and reduced field equations as G5b/G6a; reference Silva et al.,
Phys. Rev. D 99, 064011 (2019), doi:10.1103/PhysRevD.99.064011.
Fixed areal horizon r_h=2, x=2/r, N=1−x m(x), ds²=−exp(2delta)Ndt²+
dr²/N+r²dOmega². Solve nonlinear static equations, without amplitude expansion
in the exterior (horizon initialization by Taylor expansion).

Let v=phi_x, k=F_phi, l=F_phiphi, Dbar=1+x³ k v(3N−1)/2,
C_r=x³ k v/2+x⁴(l v²+k v_x)/4.
The two exact reduced metric equations imply
m_x=[−m x² k v(3N−1)/2−N v²/4+4 C_r N(N−1)/x²]/Dbar,
delta_x=[−x v²/4−2m C_r]/Dbar (the x=0 expression is regular).
The scalar equation is (exp(delta)N v)'−2 k (exp(delta)J)'=0,
J=(N−1)(N_r+2N delta_r)=−x³ m(m/2+x N v²/8)/Dbar.
Use chain rule and solve linearly for v_x, then m_x and delta_x.
At horizon m=1, phi=epsilon, v_h=6k_h/(1+sqrt(1−6k_h²)),
continuously connected to Schwarzschild (regularity discriminant 1−96 k_h²/r_h⁴).
Find v_x at horizon by differentiation of scalar equation, rather than
evaluating a zero-over-zero. Shoot alpha to phi(0)=0; shift delta(0)=0.

Pre-execution gates:
- Schwarzschild control phi=0, alpha arbitrary; m=1, delta=0, no deformation.
- beta=1: epsilon=.02,.04,.08,.12,.2,.3. beta=.25: epsilon=.02,.04,.08.
- Shooting with two horizon cutoffs/tolerances, alpha and ADM mass absolute
  agreement <5e-6. Boundary residual |phi(0)|<1e-9.
- Positive N outside horizon (sampled), monotonic nodeless positive phi,
  regular positive horizon discriminant and nonzero ODE denominator outside.
- Re-evaluate original reduced metric and scalar equations via independent
  centered finite differences of profiles at exterior points; absolute
  residuals <1e-5 (compact radial equations).
- At smallest amplitude each beta, mass-normalized and fixed-horizon
  detuning coefficients match G6a to 1% relative or .005 absolute;
  m_ADM shift /epsilon² matches G5b to 1% or .005 absolute.
- Null critical impact parameter at fixed ADM mass matches G5b coefficient
  at smallest epsilon within .005 absolute. This is a static exterior
  solution, not a time evolution, stability, hyperbolicity or observation.

Run from repository root:
python 07_relativistic_geometry/coupled_branch.py --output results/g6b_coupled_branch.json

In spherical symmetry the radial metric and scalar equations imply the
remaining angular metric equation by the diffeomorphism identity in the
regular exterior; no independent angular residual is evaluated here.
The sampled static ODE coefficient is not a hyperbolicity or dynamical
stability test. No inference is made about the interior beyond the horizon.
