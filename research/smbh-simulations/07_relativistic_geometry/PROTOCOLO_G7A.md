# G7a — Axial (odd-parity) perturbations of static spherical EsGB solutions

Reference: Blázquez-Salcedo et al., Phys. Rev. D 101, 104006 (2020),
arXiv:2003.02862, equations (11)-(14). Our action has kinetic term
−(∇phi)^2/2, so phi=2 varphi in that reference and the composite coupling
F(phi)=lambda² f(varphi). Set metric N=1−xm, lapse exp(delta), x=2/r.
With C=dF/dr, C_r=d²F/dr², define
P0=1−4 C (N delta_r+N_r/2),
S0=1−4 N C_r−2 N_r C,
W0=1−4 N C/r.
For angular number l>=2, L=(l−1)(l+2), the axial master field Q obeys
w Q_tt=(p Q_r)'−q Q, where
p=exp(delta)N/(r² S0), q=L exp(delta)/(r⁴ W0),
w=exp(−delta)/(r² N P0).
If these three dimensionless coefficients are strictly positive on the
entire exterior, the quadratic form int(p Q_r²+q Q²)dr is nonnegative for
compact supported trials, implying no negative normalizable axial modes
with the appropriate self-adjoint domain. This criterion is conditional;
numerical sampling is not an analytic proof of positivity everywhere.
Relative squared characteristic speeds in a local background orthonormal
frame: radial P0/S0, angular P0/W0 (principal large-l limit). No implication
about full coupled polar sector, global causality, or strong hyperbolicity.

For computational reference z=r+2 ln(r/2−1), f0=1−2/r, Q=r psi:
W=w r² f0, P=p r²/f0, Ccross=p r, V=f0*(p+q r²).
W psi_tt=(P psi_z)'−(V−Ccross_z)psi.
Compute derivative along background using complex-step chain rule.
Extend near-horizon coefficients by fits in qh=1−x (Veff→0).
Only axial quadrupole l=2 is time evolved; all l>=2 share positivity criterion.

Pre-run gates:
- Schwarzschild P0=S0=W0=1, W=P=1, potential equals Regge-Wheeler
  f0[l(l+1)/r²−6/r³] to 1e-8 absolute for l=2,3,4.
- Check signs and speed ranges on 1400 compact grid samples x=1e-8..1−1e-6
  for all nine G6b backgrounds, and analytic endpoint limits (P0=S0 at
  horizon, W0=1; all approach 1 at infinity), plus denser scan consistency.
- Time evolution of l=2 using second-order centered spatial flux and
  leapfrog integration, Gaussian initial perturbation; domain [-180,220],
  obs z=20, stop at t=100 (no boundary signal reaches observer in GR;
  also check coordinate signal speed on each grid). dx=.2 and .1, dt=.4dx,
  third .05 grid if necessary.
- Fit single damped sinusoid in two predetermined time windows [35,65]
  and [45,75] with nonlinear least squares. Schwarzschild fundamental
  reference omega M=.37367−.08896i; error <2% in each part for late window;
  resolution variation <1%, relative RMS fit residual <5% in late window.
  For all backgrounds report estimates and window sensitivity, no claim
  of precision frequency shift unless exceeds numerical and fit sensitivity.
- Monitor no exponential growth in this finite-time axial evolution, but
  do not infer general mode stability solely from finite simulations.
  No polar/rotation/nonlinear dynamics claim.

Post-first-run validation extension, specified before rerun: check the
conserved staggered leapfrog energy (closed Dirichlet grid) to 1e-8 relative
in every run, sampled every 25 steps and final step. Require peak amplitude
at observer during t>=90 less than 10% of overall peak on fine grid.
Save sampled waveforms for Schwarzschild and largest beta=1 amplitude.
These are finite-time checks only. Fit sensitivity remains explicitly in data.

Run:
python 07_relativistic_geometry/axial_perturbations.py --background results/g6b_coupled_branch.json --output results/g7a_axial.json
