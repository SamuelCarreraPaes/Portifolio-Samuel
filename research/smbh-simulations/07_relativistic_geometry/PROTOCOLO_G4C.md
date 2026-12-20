# G4c — known quadratic scalar-Gauss-Bonnet onset benchmark
Reproduce Silva et al. Phys Rev Lett 120,131104 (2018):
https://doi.org/10.1103/PhysRevLett.120.131104
https://arxiv.org/abs/1711.02080
Not a proposed theory, no modified metric/backreaction solved.
Action terms R - (grad phi)^2/2 + alpha phi² G_GB/2;
alpha=eta_literature/4, units length². Linear on fixed
Schwarzschild phi=0, G_GB=48M²/r^6, M=1.
Box phi+alpha G_GB phi=0. Static ell=0 mode compact
x=2/r: -[(1-x) phi_x]'=3 alpha x² phi; phi(0)=0,
regular at x=1 (phi_x=3 alpha phi).
Solve first 3 positive alpha via P1 FEM generalized
eigenproblem (natural endpoint at x=1, Dirichlet x=0),
N=100,200,400,800 and independent shooting from horizon
with phi=1 and second-order horizon expansion, cutoff
1e-6 and 1e-7. Literature eta/M² ~2.902,19.50,50.93
(quoted finite-radius result); agree each within .3%.
Finest FEM vs fine shooting <.1%, FEM convergence
improves, shooting refinement <1e-5 relative, radial
node counts 0,1,2 (exclude x=0 boundary). No claim
nonlinear scalar hair or stable branch.
Independent finite-box dynamical scalar equation for
psi=r phi, -psi''_(r*)+V psi=omega² psi, V=f(2/r³-
48 alpha/r⁶), ell=0. r* = r+2log(r/2-1); invert
via Lambert W. Dirichlet on [-120,200], dx=.2 and
[-180,300], dx=.1,.05. Alpha multiples [0,.5,.9,
1.25,1.5,2] of fundamental shooting threshold.
Negative lowest omega² for supercritical cases, positive
finite-box eigenvalue below threshold (not proof of all
modes stable), negative modes larger-box mesh refinement
<1% relative, larger-domain coarse vs fine <1% relative.
Growth rate sqrt(-omega²) in asymptotic coordinate t;
no nonlinear saturation, backreaction, astrophysical
measurements, or constraints.
