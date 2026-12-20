# G3a — same emission event, static receiver, Schwarzschild
G=c=M=1. Static source at r=12, theta=pi/2, phi=0,
static receiver r=16, theta=pi/2, phi=pi/2. Choose
inward then outward null paths with azimuth +pi/2+2pi*n
or -(3pi/2+2pi*n), n=0,1,2. Common emission event,
common receiver worldline, distinct arrival events.
Use radial turning radius root with b=rt/sqrt(1-2M/rt).
Quadrature using r=rt+s² and factor of cubic at exact
turning point. Independently integrate second-order
affine radial equation and t,phi to outgoing receiver
using DOP853 tol 1e-10,1e-12, max step .10.
Controls M=0 flat straight route: rturn=9.6, time=20
at phi=pi/2, errors <1e-7. In GR endpoint angular
error <.003 rad, relative elapsed t agreement <.001
and ODE resolution convergence <.001, constraint <1e-8.
Fixed static receiver proper-clock arrival differences
= sqrt(1-2/16) times differences in BL Schwarzschild t.
Not photon proper time, not a source clock, not coordinate
elapsed times of paths with different observer endpoints.
At n=2 minus n=1, delay per extra winding approaches
6*pi*sqrt(3) M (coordinate), relative discrepancy <.005
for each branch; compare same static receiver proper
clock also. This is standard GR reference, no plasma,
backreaction, spin, expansion or astrophysical observation.
Reference: Bozza & Mancini https://arxiv.org/abs/gr-qc/0305007

Numerical note after first execution: scipy quadrature issued a
roundoff warning at the near-critical bracket; the equivalent
factored denominator was then rewritten as
w=2*rturn²*(rturn-3M)/(rturn-2M)+3*rturn*s²+s⁴,
removing cancellation at s=0. All prescribed gates were kept,
rerun with Python warnings as errors; all six transit times
changed by <2.3e-12 M from first result. No change to physics,
endpoints, branches or tolerances. Reproduction:
python -W error 07_relativistic_geometry/arrival_delay.py
--output results/g3a_arrival_delay.json
