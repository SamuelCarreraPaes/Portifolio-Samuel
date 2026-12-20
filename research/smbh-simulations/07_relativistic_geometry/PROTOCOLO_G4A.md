# G4a — generic static spherical metric degeneracy benchmark
Phenomenological metric comparison, not a field equation or theory.
G=c=M=1 shape calculations, areal radius, metric
ds²=-f dt²+dr²/f+r²dOmega²,
f=1-2/r+p2/r²+p3/r³. This is a truncation of the
parameterized mass profile class in the literature, not a
new metric proposal. p2>=0,p3=0 is electrovac RN with
Q_charge²/M²=p2 in GR. p3!=0 is a generic exterior
deformation, no claim of field source or stability.
https://link.springer.com/article/10.1140/epjc/s10052-022-10612-6
https://arxiv.org/abs/1407.3086
Predefined grid p2=0,.2,.5; p3=-.2,0,.2. Determine outer
simple horizon f=0, f>0 exterior, outer unstable photon
sphere r f'-2 f=0, b_c=r/sqrt(f), circular light coordinate
period=2pi*b_c; circular-orbit Lyapunov exponent relative
to asymptotic t, lambda=sqrt(f*(2f-r² f'')/(2r²)).
Dimensionless gamma=lambda*b_c. ISCO r>r_ph from
r f f''+3 f f'-2r f'^2=0 and Omega=sqrt(f'/(2r)).
Check Schwarzschild analytical r_h=2,r_ph=3,b=3sqrt3,
r_ISCO=6, gamma=1, Omega_ISCO*b=1/(2sqrt2).
Check p3=0 RN horizon and photon radius analytic <1e-9,
polynomial roots vs numeric brent roots <1e-9. Check
ISCO independent finite-difference derivative of circular
orbit L²=r³f'/(2f-rf') absolute relative scaled <1e-6.
No assumption of physical matter or new field equations.
Scale M to fit Schwarzschild shadow b and compare
critical light period, exactly redundant; evaluate
gamma and Omega_ISCO*b after matching shadow.
Synthetic local identifiability: finite-difference
Jacobian of log obs = log(b_phys), log(period_phys),
log(gamma), log(Omega_ISCO*b) versus log(M),p2,p3 at
Schwarzschild for step 1e-4 and 5e-5. Record singular
values/rank (relative threshold 1e-7), condition number
of independent observable subspace, no data fit. Gate
finite difference refinement <1e-5 absolute; first two
rows equal <1e-8; rank expected 1 for b+period and 3
when adding both other shape observables, if not then
report deficiency. Note these idealized observables
are not independent measured astronomical constraints.
