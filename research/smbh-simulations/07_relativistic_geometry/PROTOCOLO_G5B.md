# G5b — Leading-order spherical metric response

Known Einstein-scalar-Gauss-Bonnet action (same normalization as G4c/G5a).
Perturbative benchmark at the ground-state onset α=αc, fixed horizon radius
r_h=2 (background mass unit), asymptotic lapse normalized to one. With scalar
φ=εu+O(ε³), u_h=1 and φ(∞)=0, metric ansatz
ds²=−exp(2δ)N dt²+dr²/N+r²dΩ², N=1−2m/r,
m=1+ε²m₂(r)+O(ε⁴), δ=ε²δ₂(r)+O(ε⁴).
Possible detuning α−αc=O(ε²) and quartic coupling affect the next scalar order,
not the leading metric response. A matched full branch is NOT constructed.

Dropping radial boundary terms, the spherical reduced Lagrangian is
exp(δ)[2(1−N−rN')−r²Nφ'²/2−4 C(N−1)(N'+2Nδ')],
where C=F_φ φ', and primes are r derivatives. In particular the GB density
times the radial volume element is 4 [exp(δ)(N−1)(N'+2Nδ')]'.
Variation in δ,N yields
2(1−N−rN')−r²Nφ'²/2+8 C' N(N−1)+4 C(3N−1)N'=0,
δ'[2r−4 C(3N−1)]=r²φ'²/2−4 C'(N−1).
At O(ε²), substitute N₀=1−2/r, C₂=αc u u' and obtain
m₂'=r²N₀u'²/8−2 C₂' N₀(N₀−1)−C₂(3N₀−1)N₀',
δ₂'=[r²u'²/2−4 C₂'(N₀−1)]/(2r).
Integrate m₂(r_h)=0 and δ₂(∞)=0. The areal coordinate and lapse normalization
fix the spherical coordinate convention. Compare observables at fixed physical
ADM mass, not just fixed background horizon radius.

Pre-execution gates:
- Symbolic variation of reduced L reproduces both equations.
- Compact coordinate integrations with two horizon cutoffs and tolerances
  agree on m₂(∞), δ₂(horizon), m₂(3), δ₂(3) within 1e-6 absolute.
- Quadrature agrees with ODE values within 1e-7.
- First-law consistency at fixed horizon: δS=4πF(φ_h)=2παc ε² and
  T₀=1/(8π), hence m₂(∞)=αc/4 at this order (within 1e-6).
- Evaluate the two original reduced radial equations on the truncated fields:
  on exterior samples, residuals must scale as O(ε⁴) (ratio approximately 16
  on halving ε), since the order-ε² gravitational equations are solved.
  Scalar equation is only solved at O(ε); its next order remains open.
- Null circular orbit from d(A/r²)/dr=0, A=exp(2δ)N.
  b_c=r_ph/sqrt(A(r_ph)). Evaluate ε=.04,.02,.01; compare fixed ADM
  mass impact parameter to analytical coefficient at O(ε²), tolerance 1%.
  Do not treat ε as a measured field amplitude, and do not claim detectability.
- No claim of nonlinear equilibrium, stability, rotation or observational
  evidence.

Run:
python 07_relativistic_geometry/metric_response.py --output results/g5b_metric_response.json
