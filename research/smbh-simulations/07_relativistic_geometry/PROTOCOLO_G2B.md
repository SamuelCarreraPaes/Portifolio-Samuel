# G2b — Kerr null capture/scattering separatrix
Fixed-background GR reference only. Units G=c=M=E=1.
Spherical photon radii: Schwarzschild 3 (xi=3, eta=18);
Kerr (a,r*)=(.5,3),(.9,1.9),(.9,3.5),(.99,1.5).
Use standard xi=Lz/E, eta=Q/E² from R=R'=0, eta>0,
initial r=12, mu=cos(theta)=0, positive mu velocity;
inward radial velocity. Change only eta by signed eps*eta*
(eps=1e-3,...,1e-7). Positive eta change makes R negative
at r* (scattering), negative permits capture. Integrate to
outgoing r=12 or ingoing r_h+.08; no crossing of horizon.
Record crossing of fixed band r*±h, h=min(.2,(r*-r_h)/4).
Mino parameter gamma, d affine/dgamma=Sigma for E=1.
R(r)=r⁴+(a²-xi²-eta)r²+2[(xi-a)²+eta]r-a²eta.
Use stable polynomial about critical point:
R_c=(r-r*)²[(r-r*)²+4r*(r-r*)+6r*²+a²-xi²-eta*],
R=R_c-delta_eta*Delta. Check direct critical residuals.
Integrate radial acceleration R'/2 and mu acceleration
(a²-xi²-eta)mu-2a²mu³ via DOP853 (tol 1e-11,1e-13).
Track t, phi and affine only as parameter/coordinate reference;
not physical multiple-image arrival times, not common endpoints.
Independent band dwell integral: scatter 2*integral turn->upper
dr/sqrt(R), regularized via r=turn+s² and polynomial divided
difference; capture integral lower->upper. Check all class
predictions and events, invariants scaled to initial magnitude
<1e-8; compare dwell rel error quad vs finest <0.3%, coarse vs
fine <0.3%. For eps=1e-5..1e-7 fit Mino band dwell vs
-log(eps), predicted slope 1/kappa where kappa=sqrt(R''_c/2);
relative difference <3% per case and branch. Endpoint radial
turns/boundary and mu phase are coordinate diagnostics. No
full optical Jacobi map in this experiment; G2a is separate.
Kerr separatrix, log residence and sensitivity are known GR.
Reference: https://link.springer.com/article/10.1007/s41114-025-00057-0
