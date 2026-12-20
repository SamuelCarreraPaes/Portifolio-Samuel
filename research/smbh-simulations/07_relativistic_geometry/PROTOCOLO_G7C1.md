# G7c1 — Finite multipolar polar operator and bounded spectral experiment

Same EsGB action and static backgrounds as G6b. References: Martel and Poisson,
PRD 71,104003 (2005), arXiv:gr-qc/0502028; Blázquez-Salcedo et al.,
PRD 102,024086 (2020), arXiv:2006.06006 (Appendix, four-component system).
Use t,r,theta,phi coordinates, Regge-Wheeler gauge, l>=2, m=0, exp(s*t).
Metric perturbations h_tt=f H0 Y, h_tr=H1 Y, h_rr=H2 Y/N,
h_AB=r² K Y Omega_AB; scalar perturbation q Y. Construct all first and
second coordinate partials of g and phi from local radial jets. Complex-step
linearization of exact metric equation G+4 P.S−T/2 and scalar
□phi+F_phi G_GB=0 (see G7b conventions). For complex s, reconstruct
quadratic dependence of full coefficient matrix from real s=0,+1,−1.
Project tt,tr,rr,tθ,rθ, angular trace, angular trace-free, scalar equations
onto their spherical harmonics with orthonormal scaling. Retain all
lower-order terms; do not use merely the principal symbol.

For state (H1,K,q,q_r), solve five equations (TF,tr,rr,tθ,rθ) for
(H0,H2,H0_r,H1_r,K_r). Differentiate their maps with respect to r
(five-point centered differences along static background); insert in scalar
equation, solve for q_rr and reconstruct all 15 jets. Independently check
all eight equations and H0 derivative identity. This is for s != 0;
zero-frequency equivalence and singular algebra points require separate work.
Full matrix angular projection check at theta=.7 and 1.1.
For l=2,3,4, s=.1 and .13+.31i, r=2.01,2.1,3,4,10,100:
Schwarzschild GR transformation Z=(r²K−r*f0*H1/s)/(nr+3),
n=(l−1)(l+2)/2, f0=1−2/r. Check Zerilli-Moncrief definition separately.
K=A(r)Z+Z_z with A=(n(n+1)r²+3nr+6)/(r²(nr+3))
and z=r+2ln(r/2−1). Verify transformed matrix vs independent Zerilli
and scalar potential V_s=f0[l(l+1)/r²+2/r³−48alpha/r⁶].
Gate maximum absolute error 1e-8. Audit all nine backgrounds same
frequency/multipole/r grids, angular projection error <1e-9,
relative full-equation residual <1e-8, background residual <1e-8,
derivative refinement 1e-4→2e-4 relative matrix difference <1e-6.

Exploratory numerical box test after initial operator verification:
State (Zproxy,K,r*q,r*f0*q_r), where Zproxy is the Schwarzschild
expression used only as a convenient invertible combination on hair.
Numerically fit affine matrix A+B*s² from s=.1,.2, with extra
sampled checks at .13+.31i and .8. Near horizon use a larger relative
derivative step .005 for r<2.08 to limit cancellation. Require normalized
matrix discrepancy <2e-6 at checked nodes. Midpoint discretization in
reference z with clustered resolution near [-7,18]. Set Zproxy=r*q=0
at both boundaries. Generalized homogeneous eigensolver excludes
numerically infinite roots. Since the pencil is singular and numerically
approximated, large spurious roots can occur (observed in exploratory run);
before full run limit interpretation to |s²|<=1, count/report all discarded
finite roots, including those with positive real part. The band is not a
validated cutoff for physical instability. Complex roots within band must
be reported; for s²>0 a finite-box growing mode is indicated. Check
eigenpair residual <1e-7 for 12 leading in-band roots. No claims about
spectrum in other regions, full exterior or radiative boundary conditions.
Stable Schwarzschild control alpha=alpha_crit and intentionally unstable
scalar control alpha=20, l=2, box [-16,60], central step .4. Independent
fine scalar finite-difference ground-state s² must agree with one of
12 leading roots to .003 absolute; expect respectively 0 and 2 real
positive eigenvalues in band based on exploratory run.
Nine G6b solutions: coarse [-16,60], central step .8; refined/expanded
[-18,100], central step .4. Do not interpret changed finite-box eigenvalues
as numerical convergence of physical modes, since domain also changes.
Report in-band counts and excluded roots. No QNM or full-domain stability
claims; future work should solve genuine ingoing/outgoing or decaying
boundary conditions, independently check high-frequency outliers and
the s=0 reduction.

Run from repository root:
python 07_relativistic_geometry/polar_finite_operator.py --background results/g6b_coupled_branch.json --output results/g7c1_operator.json
python 07_relativistic_geometry/polar_box_spectrum.py --background results/g6b_coupled_branch.json --output results/g7c1_box.json

Post-run diagnostic (not part of original gates): every standard hairy
finite-box run had one positive-real out-of-band root; do not treat it
as a physical growing mode or suppress its existence. Test three selected
backgrounds (small/large beta=1, largest beta=.25) on the same box [-16,60],
central step .6. Change only the Zproxy boundary row to L X=0 with
L=(1,u,0,v), choosing u,v by least squares so L B≈0 at each boundary;
keep scalar Dirichlet. This is a different finite-box boundary condition.
Report positive out-of-band roots explicitly and compare leading in-band
root. A root that disappears under this change is boundary-sensitive;
this is evidence against interpreting it as a genuine exterior instability,
not a proof it is spurious or that arbitrarily high frequencies are stable.
Run:
python 07_relativistic_geometry/polar_box_boundary_audit.py --background results/g6b_coupled_branch.json --output results/g7c1_boundary_audit.json
