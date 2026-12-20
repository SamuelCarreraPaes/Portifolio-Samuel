"""Exact-background Schwarzschild/Kerr geodesic benchmarks (G=c=M=1)."""
import argparse,json,math
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp,quad

def focus(tol):
    # r is the independent integration variable for comparisons.
    # dr/dlambda=-1; dtheta/dr=theta²/2; dA/dr=-theta*A.
    grid=np.geomspace(10.,.02,500)
    def ode(r,y):return [.5*y[0]**2,-y[0]*y[1]]
    a=solve_ivp(ode,(10.,.02),[-.2,1.],t_eval=grid,rtol=tol,atol=tol*1e-4,method="DOP853")
    assert a.success
    exact=np.array([-2/grid,(grid/10)**2])
    e=np.max(abs((a.y-exact)/exact),axis=1)
    # Timelike Jacobi fields in freely-falling orthonormal frame,
    # integrate in r to avoid terminating at an approximate proper time.
    def tidal(r,y):
        vr=-math.sqrt(2/r)
        x,dx,z,dz,t=y
        return [dx/vr,2*x/r**3/vr,dz/vr,-z/r**3/vr,1/vr]
    b=solve_ivp(tidal,(10.,.02),[1.,0.,1.,0.,0.],t_eval=grid,rtol=tol,atol=tol*1e-4,method="DOP853")
    assert b.success
    R=grid/10.;xr=R*R/5+.8/np.sqrt(R);zt=2*np.sqrt(R)-R
    tau=(2/(3*np.sqrt(2)))*(10**1.5-grid**1.5)
    et=[np.max(abs(b.y[0]/xr-1)),np.max(abs(b.y[2]/zt-1)),np.max(abs(b.y[4]-tau))]
    return {"rtol":tol,"null_relative_error_max":e.tolist(),"tidal_relative_error_max":et[:2],"proper_time_abs_error_max":et[2]}

def samples():
    rows=[]
    for r in (10.,5.,3.,2.1,2.,1.9,1.,.5,.1,.02):
        R=r/10.;x=.2*R*R+.8/np.sqrt(R);y=2*np.sqrt(R)-R
        rows.append({"r_over_M":r,"null_area_fraction":R*R,"null_expansion_M":-2/r,"flat_radial_null_area_fraction":R*R,
                     "K_times_M4":48/r**6,"tidal_radial_scale":float(x),"tidal_transverse_scale":float(y),
                     "tidal_volume_scale":float(x*y*y),"proper_time_remaining_to_singularity_over_M":2/(3*np.sqrt(2))*r**1.5,
                     "static_clock_ratio":math.sqrt(1-2/r) if r>2 else None})
    return rows

def causal():
    vals=[]
    for r0 in (1.9,2.,2.1):
        def stop(v,r):return r[0]-.05
        stop.terminal=True;stop.direction=-1
        sol=solve_ivp(lambda v,r:[.5*(1-2/r[0])],(0.,10.),[r0],events=stop,rtol=1e-10,atol=1e-12,method="DOP853")
        assert sol.success
        end=float(sol.y[0,-1])
        gate=(end<r0 if r0<2 else (end>r0 if r0>2 else abs(end-r0)<1e-10))
        vals.append({"start_r":r0,"end_r":end,"v_end":float(sol.t[-1]),"pass":bool(gate)})
    return vals

def critical(a,sign):
    rp=2*(1+math.cos(2/3*math.acos(-sign*a)))
    b=a+sign*rp**1.5
    rh=1+math.sqrt(1-a*a)
    poly=rp**3+(a*a-b*b)*rp+2*(b-a)**2
    dpoly=3*rp**2+a*a-b*b
    return rp,b,rh,max(abs(poly),abs(dpoly))

def root(a,b,M=1.):
    rr=np.roots([1.,0.,a*a-b*b,2*M*(b-a)**2])
    rh=M+math.sqrt(M*M-a*a)
    roots=[float(x.real) for x in rr if abs(x.imag)<1e-8 and x.real>rh+1e-10]
    return max(roots) if roots else None

def scatter(a,b,M=1.):
    turn=root(a,b,M);assert turn is not None
    # Q=1+A*x²+B*x³=(1-x)(1+x-B*x²), eliminating root cancellation.
    B=2*M*(b-a)**2/turn**3
    def f(s):
        x=1-s*s
        # P/Delta computed after scaling by r².
        p=1+(a*a-a*b)*x*x/turn**2;d=1-2*M*x/turn+a*a*x*x/turn**2
        return 2*((b-a)+a*p/d)/(turn*math.sqrt(1+x-B*x*x))
    ang,err=quad(f,0.,1.,epsabs=1e-10,epsrel=1e-10,limit=300)
    return turn,2*abs(ang)-math.pi,2*abs(ang)/(2*math.pi),err

def captured_angle(a,b,rh):
    # Integration in horizon-regular ingoing Kerr azimuth.
    def f(r):
        p=r*r+a*a-a*b;Delta=r*r-2*r+a*a
        R=p*p-Delta*(b-a)**2
        assert R>0 and p+math.sqrt(R)>0
        sq=math.sqrt(R)
        return ((b-a)+a*(b-a)**2/(p+sq))/sq
    angle,err=quad(f,rh,50.,epsabs=1e-9,epsrel=1e-9,limit=300)
    return angle,err

def rays():
    out=[];gates=[];epsilons=(1e-2,1e-3,1e-4,1e-5,1e-6)
    for a in (0.,.5,.9):
        for sign in (1,-1):
            rp,bc,rh,err=critical(a,sign);assert err<1e-10
            omegaH=a/(2*rh);omega_at_h=2*a/(rh**3+a*a*rh+2*a*a)
            assert abs(omegaH-omega_at_h)<1e-12
            rows=[]
            for e in epsilons:
                bs=bc*(1+e);bt=bc*(1-e)
                rt,defl,w,errq=scatter(a,bs)
                assert root(a,bt) is None
                angle,errc=captured_angle(a,bt,rh)
                rows.append({"eps":e,"scattering_b":bs,"capture_b":bt,"turning_r":rt,"deflection_rad":defl,"total_orbit_angle_turns":w,
                             "capture_ingoing_azimuth_rad_from_r50":angle,"quadrature_abs_err_est":max(errq,errc)})
            slope=float(np.polyfit(-np.log(epsilons[1:]),[x["deflection_rad"] for x in rows[1:]],1)[0])
            ok=(abs(slope-1)<.03) if a==0. else True
            assert ok
            if a==0:assert abs(rp-3)<1e-12 and abs(abs(bc)-3*np.sqrt(3))<1e-12
            out.append({"a_over_M":a,"sign":sign,"horizon_r":rh,"photon_orbit_r":rp,"bcritical":bc,"double_root_residual":err,
                        "omega_H_M":omegaH,"strong_deflection_slope":slope,"rays":rows})
    _,flat,_,_=scatter(0.,5.,0.)
    assert abs(flat)<1e-10
    return out,flat

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args()
    c,f=focus(1e-8),focus(1e-11)
    for z in (c,f):print(json.dumps(z),flush=True)
    # Finer tolerance should reduce each error (allow machine roundoff).
    e0=np.array(c["null_relative_error_max"]+c["tidal_relative_error_max"]+[c["proper_time_abs_error_max"]])
    e1=np.array(f["null_relative_error_max"]+f["tidal_relative_error_max"]+[f["proper_time_abs_error_max"]])
    focal_gate=bool(np.max(e0)<1e-5 and np.all(e1<=e0+1e-12));assert focal_gate
    caus=causal();assert all(x["pass"] for x in caus)
    out,flat=rays()
    result={"units":"G=c=M=1; test particles, exact stationary background","radial_validation":[c,f],"focal_gate":focal_gate,
            "radial_samples":samples(),"causal":caus,"equatorial_rays":out,"flat_deflection":flat,
            "horizon_proper_time_remaining_radial_E1":4/3,"checks_pass":True}
    Path(a.output).write_text(json.dumps(result,indent=2))
    print(json.dumps({"focal_gate":focal_gate,"causal":caus,"flat_deflection":flat,
        "critical":[{k:x[k] for k in ("a_over_M","sign","horizon_r","photon_orbit_r","bcritical","strong_deflection_slope")} for x in out]},indent=2))
if __name__=="__main__":main()
