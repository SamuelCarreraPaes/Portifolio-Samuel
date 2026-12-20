"""Nonlinear spherical EsGB static branch; exact exterior equations."""
import argparse,json
from pathlib import Path
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scalarization_onset import shooting
from metric_response import model
from bifurcation import continuum

x,m,u,v,a,b=sp.symbols('x m u v a b')
N=1-x*m;k=a*u-b*u**3
D=1+x**3*k*v*(3*N-1)/2
J=-x**3*m*(m/2+x*N*v**2/8)/D
jfun=sp.lambdify((x,m,u,v,a,b),[J,*[sp.diff(J,q) for q in (x,m,u,v)]],'numpy',cse=True)

def parts(x,m,u,v,a,b):
    N=1-x*m;k=a*u-b*u**3;l=a-3*b*u*u
    D=1+x**3*k*v*(3*N-1)/2
    cr0=x**3*k*v/2+x**4*l*v*v/4
    cr1=x**4*k/4
    # N-1=-xm, avoiding division by x at infinity.
    m0=(-m*x*x*k*v*(3*N-1)/2-N*v*v/4
        -N*m*(2*x*x*k*v+x**3*l*v*v))/D
    m1=-N*m*x**3*k/D
    d0=(-x*v*v/4-2*m*cr0)/D;d1=-2*m*cr1/D
    J,Jx,Jm,Ju,Jv=jfun(x,m,u,v,a,b)
    S0=(-m-x*m0+N*d0)*v-2*k*(Jx+Jm*m0+Ju*v+d0*J)
    S1=N+(-x*m1+N*d1)*v-2*k*(Jm*m1+Jv+d1*J)
    return m0,m1,d0,d1,S0,S1,D,J

def horizon(a,b,e):
    k=a*e-b*e**3;disc=1-6*k*k
    if disc<=0:raise ValueError('no real regular horizon root')
    v=6*k/(1+np.sqrt(disc))
    q=np.array([1.,1.,e,v])
    m0,m1,d0,d1,S0,S1,_,_=parts(*q,a,b)
    assert abs(S0)<1e-10 and abs(S1)<1e-10 and abs(m1)<1e-12
    deriv=np.array([np.imag(np.array(parts(*(q.astype(complex)+1j*1e-24*np.eye(4)[i]),a,b))[4:6])/1e-24 for i in range(4)]).T
    A=deriv[:,0]+deriv[:,1]*m0+deriv[:,2]*v
    assert abs(deriv[1,3])<1e-10
    z=-A[0]/(A[1]+deriv[0,3])
    assert np.isfinite(z)
    return v,z,m0,d0+d1*z,disc

def integrate(a,b,e,cut,rtol):
    vh,zh,mh,dh,disc=horizon(a,b,e)
    def rhs(x,y):
        m,u,v,d=y
        m0,m1,d0,d1,S0,S1,D,J=parts(x,m,u,v,a,b)
        z=-S0/S1
        return [m0+m1*z,v,z,d0+d1*z]
    y0=[1-cut*mh,e-cut*vh+.5*cut**2*zh,vh-cut*zh,-cut*dh]
    s=solve_ivp(rhs,(1-cut,0),y0,rtol=rtol,atol=rtol*.01,method='DOP853',dense_output=True)
    if not s.success:raise RuntimeError(s.message)
    return s,disc

def find_branch(beta,e,ac,a2,cut,rtol):
    guess=ac+a2*e*e
    span=max(.008,.5*e*e)
    def fun(a):return integrate(a,beta,e,cut,rtol)[0].y[1,-1]
    a=brentq(fun,guess-span,guess+span,xtol=2e-13)
    s,disc=integrate(a,beta,e,cut,rtol)
    return a,s,disc

def diagnostics(a,b,e,s,disc):
    M=float(s.y[0,-1]);dinf=s.y[3,-1]
    xp=np.linspace(0,s.t[0],401)
    y=s.sol(xp);N=1-xp*y[0]
    assert abs(y[1,0])<1e-9 and np.min(N)>0 and np.min(y[1,1:])>0 and np.min(y[2])>0
    ds=[];s1=[]
    for x,m,u,v in zip(xp,*y[:3]):
        q=parts(x,m,u,v,a,b);ds.append(q[6]);s1.append(q[5])
    assert min(ds)>0 and min(np.array(s1)/N)>0
    def derived(t):
        m,u,v,d=s.sol(t);N=1-t*m;J=parts(t,m,u,v,a,b)[-1]
        return np.array([m,u,v,d,np.exp(d-dinf)*N*v,np.exp(d-dinf)*J])
    res=[]
    for x in np.linspace(.05,.97,50):
        h=1e-5;m,u,v,d,F,B=derived(x)
        mx,ux,vx,dx,Fx,Bx=(derived(x-2*h)-8*derived(x-h)+8*derived(x+h)-derived(x+2*h))/(12*h)
        N=1-x*m;k=a*u-b*u**3;l=a-3*b*u*u
        C=-x*x*k*v/2;Cp=x**3*k*v/2+x**4*(l*v*v+k*vx)/4
        Nr=x*x*(m+x*mx)/2;dr=-x*x*dx/2;r=2/x;p=-x*x*v/2
        E1=2*(1-N-r*Nr)-r*r*N*p*p/2+8*Cp*N*(N-1)+4*C*(3*N-1)*Nr
        E2=dr*(2*r-4*C*(3*N-1))-r*r*p*p/2+4*Cp*(N-1)
        res.append([abs(E1),abs(E2),abs(Fx-2*k*Bx),abs(ux-v)])
    err=np.max(res,axis=0)
    assert max(err)<1e-5,err
    def orbit(x):
        m,u,v,d=s.sol(x);m0,m1,d0,d1,S0,S1,D,J=parts(x,m,u,v,a,b)
        z=-S0/S1;mx=m0+m1*z;dx=d0+d1*z;N=1-x*m
        return x*(m+x*mx-2*N*dx)-2*N
    x=brentq(orbit,.5,.85);m,u,v,d=s.sol(x)
    bc=2/x/np.sqrt(np.exp(2*(d-dinf))*(1-x*m))
    return {'beta':b,'epsilon':e,'alpha_horizon_units':a,'ADM_mass':M,
          'alpha_ADM_units':a/M**2,'beta_ADM_units':b/M**2,
          'delta_h':float(-dinf),'scalar_charge':float(2*y[2,0]),
          'b_crit_over_ADM':float(bc/M),'r_ph_over_ADM':float(2/x/M),
          'horizon_discriminant':disc,'min_Dbar':float(min(ds)),
          'min_scalar_determinant_over_N':float(min(np.array(s1)/N)),
          'residual_inf':err.tolist(),'boundary_residual':float(y[1,0]),
          'samples':[{'x':float(x),'m':float(m),'phi':float(u),'delta':float(d-dinf)}
                      for x,m,u,d in zip(xp[::40],y[0,::40],y[1,::40],y[3,::40])]}

def run():
    ac=brentq(lambda a:shooting(a,1e-7),.3,1.2,xtol=1e-13)
    ctrl,_=integrate(ac,1,0,1e-6,2e-11)
    assert np.max(abs(ctrl.y[0]-1))<1e-12 and np.max(abs(ctrl.y[1:]))<1e-12
    mdl=model(1e-7,2e-12);coef,_=continuum(mdl);vals=mdl[4]
    bcoef=vals[2]-vals[3]-vals[0];rows=[]
    for b,eps in [(1.,(.02,.04,.08,.12,.2,.3)),(.25,(.02,.04,.08))]:
        for e in eps:
            a2=coef[0]+coef[1]*b
            a,s,disc=find_branch(b,e,ac,a2,1e-5,2e-10)
            af,sf,df=find_branch(b,e,ac,a2,1e-6,2e-12)
            ref=max(abs(a-af),abs(s.y[0,-1]-sf.y[0,-1]))
            assert ref<5e-6
            r=diagnostics(af,b,e,sf,df);M=r['ADM_mass']
            r.update({'refinement_error':float(ref),'a2_horizon_measured':(af-ac)/e**2,
                'a2_ADM_measured':(af/M**2-ac)/e**2,
                'm2_ADM_measured':(M-1)/e**2,
                'b2_relative_measured':(r['b_crit_over_ADM']/(3*np.sqrt(3))-1)/e**2})
            if e==.02:
                for key,expected in [('a2_horizon_measured',a2),('a2_ADM_measured',coef[2]+coef[1]*b),('m2_ADM_measured',vals[0]),('b2_relative_measured',bcoef)]:
                    assert abs(r[key]-expected)<max(.005,.01*abs(expected)),(key,r[key],expected)
            rows.append(r)
            print('beta',b,'eps',e,'alpha',af,'M',M,'alpha ADM',r['alpha_ADM_units'],'b/M',r['b_crit_over_ADM'],'res',max(r['residual_inf']),'ref',ref,flush=True)
    return {'checks_pass':True,'scope':'fully coupled static spherical exterior only','alpha_critical':ac,
      'schwarzschild_control':True,'branches':rows,'perturbative_reference':{'a2_horizon_intercept':float(coef[0]),'a2_ADM_intercept':float(coef[2]),'a2_slope':float(coef[1]),'m2_ADM':float(vals[0]),'b2_relative':float(bcoef)}}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
