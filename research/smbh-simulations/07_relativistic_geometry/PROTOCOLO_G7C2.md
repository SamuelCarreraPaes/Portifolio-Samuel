# G7c2 — Matched real growing modes, l=2, decaying asymptotic conditions

G6b backgrounds, G7c1 full finite-multipolar reduction. Time convention
exp(s t), real s>0. Physical growing-mode boundary conditions are ingoing
at the future horizon and outgoing at infinity, i.e. radial decay at both
ends for real positive s. Reference: Blazquez-Salcedo et al., PRD 102,
024086 (2020), arXiv:2006.06006. Not a damped quasinormal-mode calculation.

Use G7c1 state X=(Zproxy,K,r*q,r*f0*q_r), z=r+2ln(r/2−1), f0=1−2/r.
Approximate reduced matrix by A(z)+s² B(z) from s=.1 and .2; keep
approximation checks. Near horizon fit polynomial in q_h=1−2/r (do not
confuse q_h with scalar perturbation q), using degree 3 or 4, q_h samples
.0006.. .008 or .0004.. .006. Join at q_h=.0015 to a cubic spline of
direct matrices over central z mesh step .4/.22, outer geometric grid
through z=400/800. Use leading fitted matrix at q_h=0 to determine
positive-real eigenspace by ordered real Schur decomposition, representing
ingoing/decaying subspace for s>0. Its two positive and two negative
exponents should approach ±s exp(d_inf)/(1+m_x,h), where N'_h=(1+m_x,h)/2.
Start at q_h=2e-6/1e-7. At outer z=min(400 or 800,max(140,4/s or 8/s))
select local negative-real eigenspace approximating decay at infinity.
This is a leading/frozen-coefficient approximation at finite endpoints;
compare both endpoint placements, fits, and integration tolerances.
No exact Frobenius series or outgoing damped-QNM conditions implemented.

To avoid ill conditioning from exponential growing/decaying columns,
integrate each oriented 2-dimensional subspace as its normalized wedge
(6 coordinates). Orient initial basis by positive determinant of rows
Zproxy and r*q. The induced matrix on wedge coordinates is tested on
random matrices against direct differentiation; pairing of two wedges
equals full four-column determinant. Match at z=3. A zero of normalized
matching determinant indicates subspaces intersect. Solve sign-change
brackets with Brent. Check norm and Plucker simplicity relation.
Independent numerical propagation by Magnus (two Gauss points, fourth order)
and oriented QR, compared at selected frequencies. This shares operator
and endpoint approximation, not an independent derivation.

Gates declared after exploratory stable and unstable Schwarzschild and
largest hairy solution runs, before full scan:
- Profiles: relative join error <2e-5; interpolation/affine tests against
  full reduced matrix at six interior z and s=.01,.35,1, <3e-5; fitted
  horizon eigenvalues relative error vs analytic exponents <.02 at
  s=.01,.03,.1,1.
- Controls Schwarzschild alpha_crit (no reference negative scalar
  eigenvalues) and alpha=20 (two growing scalar modes). Independent
  scalar finite difference z∈[-100,200], dx=.025; compare rates to
  4e-5 absolute, matching residual <2e-5. Stable control no sign changes.
- Both profiles: real s∈[.01,1], 33 log-spaced samples plus .34,.39,.64,.72.
  Compare signed matching curves <.005 absolute across profiles.
  Propagation QR vs wedge <3e-4 at .015,.1,.4,.8 on both controls, and
  at found roots; repeat selected fine-profile hairy cases (beta=1
  epsilon=.02,.3; beta=.25 epsilon=.08).
- Record any sign changes/roots; do not assume no roots a priori.
  Scan cannot exclude tangential zeros/even multiplicity or narrow
  intervals, real s below .01 or above 1, complex s, or other l.
  Do not classify out-of-band G7c1 roots as disproved. The three prior
  radial instabilities remain. No inference about nonlinear dynamics,
  ghost-free theory or full strong hyperbolicity.

Run from repository root:
python 07_relativistic_geometry/polar_bound_modes.py --background results/g6b_coupled_branch.json --output results/g7c2_bound_modes.json
