# G3b — Kerr equatorial common receiver arrival-time benchmark
G=c=M=E=1. Same source and receiver as G3a: static,
r_s=12, r_o=16, theta=pi/2 and phi_s=0, phi_o=pi/2.
These are specified coordinate-labelled stationary worldlines,
not fixed proper separation as spin varies. a/M=0,.5,.9,.99.
Carter Q=0, inward then outward null paths with positive
phi target pi/2+2*pi*n and negative -(3*pi/2+2*pi*n),
n=0,1,2. One emission event, same receiver worldline
within each spin, distinct arrival events.
Equatorial R=r⁴ times affine v_r²; quartic
R=r*(r³+(a²-b²)r+2(b-a)²).
Parametrize signed b by turn: b=a+s*rturn²/(sqrt(Delta)+s*a).
Integrate t and phi via r=rturn+x², use polynomial divided
difference w=3*rturn²+a²-b²+3*rturn*x²+x⁴.
Compute circular critical r and b via standard Kerr solution.
Independent affine ODE: r''=(b²-a²)/r³-3(b-a)²/r⁴,
t'=[(r²+a²)P/Delta+a(b-a)]/r²,
phi'=[(b-a)+a*P/Delta]/r². DOP853 1e-10 and 1e-12,
max step .1; endpoint r_o outgoing, no horizon crossings.
Gates: angular endpoint error <.003 rad, elapsed time
relative quadrature/ODE and ODE refinement <.001, radial
constraint <1e-8. Compare a=0 to G3a <1e-7 relative time.
Receiver proper difference sqrt(1-2/r_o)* coordinate
arrival difference, independent of spin at this equatorial
static worldline. No photon proper time. Same-direction
loop increment asymptotic 2*pi*abs(bcrit), compare
n=2 minus n=1; report deviations, <2% for a<=.9 gate,
.99 exploratory near-extremal (no imposed asymptotic
gate at such low n, all numerical gates still apply).
No off-equatorial endpoints, emitter orbital motion,
plasma or observed data.
Reference: https://phyweb.physics.nus.edu.sg/~phyteoe/kerr/
and https://arxiv.org/abs/gr-qc/0305007

Original gate outcome: spin .9 positive n2/n1 discrepancy
2.911739% exceeds 2% as preregistered. Do not reclassify it
as a pass. Continue running all cases (record failed gate
rather than aborting); no change to solver or original limits.
Follow-up preregistered after this finding, before extending:
at .9 and .99 positive only, evaluate n=3,4,5,6 with
identical quadrature/ODE numerical gates; compare last
increment n6/n5 vs circular period <2%. This is an
additional stress experiment, not revised original pass,
and a finite-loop diagnostic. Keep initial failure log.
