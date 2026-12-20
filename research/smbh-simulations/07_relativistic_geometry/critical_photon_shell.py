"""Kerr critical null trajectories: separated Mino evolution and quadrature."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp,quad
from scipy.optimize import brentq

CASES=[(0.,3.),(.5,3.),(.9,1.9),(.9,3.5),(.99,1.5)]
EPS=10.**(-np.arange(3,8,dtype=float))

def critical(a,r):
    if a==0:
        return 3.,18.
    xi=(r*r*(r-3)+a*a*(r+1))/(a*(1-r))
    eta=-r**3*(r*(r-3)**2-4*a*a)/(a*a*(r-1)**2)
    return xi,eta

def setup(a,rc,xi,qc,delta):
    q=qc+delta;A0=a*a-xi*xi-qc;A=A0-delta
    k2=6*rc*rc+A0
    def R(r):
        x=r-rc
        return x*x*(x*x+4*rc*x+k2)-delta*(r*r-2*r+a*a)
    def Rp(r):
        x=r-rc
        return 4*x**3+12*rc*x*x+2*k2*x-delta*(2*r-2)
    def U(z):return q+A*z*z-a*a*z**4
    return q,A,k2,R,Rp,U

def integral(a,rc,xi,qc,de,h):
    q,A,k2,R,Rp,U=setup(a,rc,xi,qc,de)
    if de>0:
        turn=brentq(R,rc,rc+h,xtol=1e-14)
        # R(turn+s²)/s² from expanded quartic; avoids cancellation.
        def f(s):
            x=s*s
            return 2/np.sqrt(Rp(turn)+(6*turn*turn+A)*x+4*turn*x*x+x**3)
        v,e=quad(f,0,np.sqrt(rc+h-turn),epsabs=1e-10,epsrel=1e-10)
        return 2*v,2*e,turn
    v,e=quad(lambda r:1/np.sqrt(R(r)),rc-h,rc+h,points=[rc],epsabs=1e-10,epsrel=1e-10)
    return v,e,None

def evolve(a,rc,xi,qc,de,h,rtol):
    q,A,k2,R,Rp,U=setup(a,rc,xi,qc,de)
    rh=1+np.sqrt(1-a*a)
    def rhs(g,y):
        r,v,z,w,aff,t,phi=y
        P=r*r+a*a-a*xi;D=r*r-2*r+a*a;sin2=1-z*z
        return [v,Rp(r)/2,w,A*z-2*a*a*z**3,r*r+a*a*z*z,
                (r*r+a*a)*P/D+a*(xi-a*sin2),a*P/D+xi/sin2-a]
    def cap(_,y): return y[0]-rh-.08
    def ret(_,y): return y[0]-12
    def up(_,y): return y[0]-rc-h
    def down(_,y):return y[0]-rc+h
    def turn(_,y):return y[1]
    cap.terminal=True;cap.direction=-1;ret.terminal=True;ret.direction=1
    turn.direction=1
    y=[12.,-np.sqrt(R(12.)),0.,np.sqrt(q),0.,0.,0.]
    s=solve_ivp(rhs,[0,30],y,method='DOP853',rtol=rtol,atol=rtol*.02,
                max_step=.005,events=[cap,ret,up,down,turn])
    if not s.success:raise RuntimeError(s.message)
    hit,escape,upper,lower,turns=s.t_events
    scatter=len(escape)==1 and len(hit)==0
    capture=len(hit)==1 and len(escape)==0
    assert scatter or capture, (a,rc,de,s.message)
    if scatter:
        assert len(upper)==2 and len(turns)==1 and not len(lower),(upper,lower,turns)
        dwell=upper[1]-upper[0];rturn=float(s.y_events[4][0,0])
    else:
        assert len(upper)==1 and len(lower)==1 and not len(turns),(upper,lower,turns)
        dwell=lower[0]-upper[0];rturn=None
    r,v,z,w=s.y[:4]
    constraint_r=float(max(abs(v*v-R(r)))/max(1,abs(R(12.))))
    constraint_mu=float(max(abs(w*w-U(z)))/max(1,abs(q)))
    yy=s.y[:,-1]
    return {'kind':'scatter' if scatter else 'capture','dwell_mino':float(dwell),
            'radial_turn':rturn,'r_final':float(yy[0]),'mu_final':float(yy[2]),
            'affine_total':float(yy[4]),'bl_t_total':float(yy[5]),
            'bl_phi_total':float(yy[6]),'constraint_radial_scaled':constraint_r,
            'constraint_polar_scaled':constraint_mu}

def run():
    cases=[]
    for a,rc in CASES:
        xi,qc=critical(a,rc)
        assert qc>0
        rh=1+np.sqrt(1-a*a);h=min(.2,(rc-rh)/4)
        D=rc*rc-2*rc+a*a;P=rc*rc+a*a-a*xi
        B=(xi-a)**2+qc
        raw=[P*P-D*B,4*rc*P-(2*rc-2)*B]
        assert max(abs(np.array(raw)))<1e-9
        kap=np.sqrt(6*rc*rc+a*a-xi*xi-qc)
        c={'spin':a,'critical_r':rc,'horizon_r':rh,'xi':xi,'eta':qc,
           'band_half_width':h,'kappa_mino':float(kap),'critical_residual':raw,'branches':{}}
        for sign,label in [(1.,'scatter'),(-1.,'capture')]:
            rows=[]
            for eps in EPS:
                de=sign*eps*qc
                val,err,root=integral(a,rc,xi,qc,de,h)
                coarse=evolve(a,rc,xi,qc,de,h,1e-11)
                fine=evolve(a,rc,xi,qc,de,h,1e-13)
                assert fine['kind']==coarse['kind']==label
                for z in (fine,coarse):
                    assert max(z['constraint_radial_scaled'],z['constraint_polar_scaled'])<1e-8
                e=float(abs(fine['dwell_mino']/val-1));ref=float(abs(coarse['dwell_mino']/fine['dwell_mino']-1))
                if root is not None:
                    assert abs(root-fine['radial_turn'])<1e-4
                rows.append({'epsilon':float(eps),'quad_dwell':float(val),'quad_error_est':float(err),
                             'quad_turn':root,'quad_relative_disagreement':e,
                             'refinement_relative_disagreement':ref,'fine':fine,'coarse':coarse})
                assert max(e,ref)<.003,(a,rc,label,eps,e,ref)
            X=-np.log(EPS[-3:]);y=np.array([p['fine']['dwell_mino'] for p in rows[-3:]])
            fit=float(np.polyfit(X,y,1)[0]);err=float(abs(fit*kap-1))
            assert err<.03,(a,rc,label,fit,kap,err)
            c['branches'][label]={'slope_fit':fit,'slope_predicted':float(1/kap),'slope_relative_error':err,'rows':rows}
            print(f"a={a} r*={rc} {label}: slope={fit:.9f} pred={1/kap:.9f} rel={err:.3e} dwell_last={y[-1]:.6f}",flush=True)
        cases.append(c)
    return {'units':'G=c=M=E=1','checks_pass':True,'cases':cases}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    result=run();Path(a.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
