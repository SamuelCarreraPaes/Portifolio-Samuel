# G4b — rotating parametric-metric synthetic identifiability
Independent generic benchmark, not a new field theory or data fit.
Off-shell Kerr/Carter form with Sigma=r²+a²cos²(theta),
Delta=r²-2r+a²+p2+p3/r (G=c=M=1). p3=0,p2>=0 is
Kerr-Newman (GR electrovac); p2=0,p3!=0 uses the
Konoplya-Zhidenko radial deformation with sign convention
p3=-eta_KZ. Mixed coefficients synthetic phenomenology.
Only single simple outer horizon and ordinary unstable
photon shell branch in tested region. No stability
or effective stress-energy claim.
Refs: https://csnsdoc.ihep.ac.cn/article/doi/10.1088/1674-1137/ad5660
https://www.benasque.org/2013ere/talks_contr/1014_eiroa-ere2013.pdf
Critical constants xi=(r²+a²-4r Delta/Delta')/a,
eta=16r²Delta/Delta'^2-(xi-a)². Alpha=-xi/sin(i),
beta²=eta+a² cos²(i)-xi² cot²(i), observer infinity.
Find visible interval, area 2*int beta*dalpha, widths,
use Gauss-Legendre angular substitution; compare 64
and 128 nodes <1e-7 relative at controls/injections.
Equatorial critical orbits eta=0, prograde/retrograde,
T=2pi|xi| at infinity, gamma=|xi| sqrt(R''/2)/t'_Mino;
ISCO prograde via circular timelike Omega,E,L and R''=0.
Check critical and ISCO analytical Kerr radii at a=.2,.6,.85
<1e-8; equatorial Kerr vertical shadow diameter 6sqrt(3)
<1e-7; compare a=.001 with G4a p2=.2 p3=.2 shadow area
diameter (relative 1e-5), axis ratio (1e-5), prograde
gamma+ISCO frequency (relative 2e-3). Check circular
timelike R,R' normalized, radial photon instability,
horizon branch. No source emission or transfer function.
Synthetic injections (logM=0,a=.6,i=60deg): Kerr (0,0);
KN (.08,0); cubic displacement (0,.12); mixed (.08,.12).
Seven idealized log observables: shadow area diameter
(logM scaling), H/W, Tplus,Tminus (logM scaling),
gamma+,gamma-, prograde ISCO Omega (inverse mass scaling).
These are an idealized independent-probe catalogue, not
simultaneous observations from one inclined line of sight.
Adopt hypothetical fractional log errors [1%,.3%,1%,1%,
2%,2%,3%], uncorrelated; no observational claims.
Fit synthetic noiseless expectations with bounded Kerr
nuisance logM,a,i, three starts, subsets shadow only,
shadow+periods, full. Also full with shadow calibration
offset freely bounded +/- .05; this models only scale
calibration, not plasma. Record residual norm, best fit.
Full 5-param fit at mixed injection (bounded safe patch,
three starts) and exact-model control, no claim global
identifiability. Near Kerr injection compute whitened
Jacobian for logM,a,i,p2,p3, project p2/p3 columns
orthogonal to nuisance span; compare finite-diff h=1e-4,
5e-5 max abs <1e-3 whitened; report singular values,
rank threshold 1e-6 relative to largest original Jacobian
singular value, with/without free calibration (sixth column).
Kerr noiseless control residual norm <1e-5 for each fit,
mixed full true-family residual norm <1e-5. No imposed
positive discrimination criterion: small residuals/rank
failure are meaningful limitations. No statistical
significance, observations, model comparison evidence,
plasma or proposed field equations.

Initial execution failed the near-static control because a
uniform radial mesh of 400 points missed the narrow
equatorial photon interval for a=.001. This is a numerical
bracketing failure, not evidence of a physical anomaly.
Retain initial log. Replace mesh with two root brackets
split at xi=0, verifying eta>0 there and eta<0 on both
outside ends. No test criteria, injection or error model
changed. Restrict this approach to the ordinary branch
explicitly described above.

Optimization note: the first complete pass found one
underdetermined cubic-shadow-only fit with very small
residual (7.83e-9) but optimizer success flag false.
Preserve diagnostic. Extend evaluation cap from 100 to
300 for all starts, no objective/tolerance changes.
Report final convergence status and norms. A very small
residual still demonstrates a candidate degeneracy;
numerical status is not evidence of global fit uniqueness.
