"""Leading-order Einstein-scalar-Gauss-Bonnet metric response near onset."""
import argparse,json
from pathlib import Path
import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp, quad
from scipy.optimize import brentq
from scalarization_onset import shooting

def verify_variation():
    r=sp.symbols('r',positive=True)
    N,d,p,C=[sp.Function(k)(r) for k in ['N','d','phi','C']]
    D=lambda v:sp.diff(v,r)
    L=sp.exp(d)*(2*(1-N-r*D(N))-r*r*N*D(p)**2/2-4*C*(N-1)*(D(N)+2*N*D(d)))
    ed=2*(1-N-r*D(N))-r*r*N*D(p)**2/2+8*D(C)*N*(N-1)+4*C*(3*N-1)*D(N)
    en=D(d)*(2*r-4*C*(3*N-1))-r*r*D(p)**2/2+4*D(C)*(N-1)
    for v,expected in [(d,ed),(N,en)]:
        EL=(sp.diff(L,v)-D(sp.diff(L,D(v))))/sp.exp(d)
        assert sp.simplify(EL-expected)==0

def model(cut,rtol):
    ac=brentq(lambda a:shooting(a,cut),.3,1.2,xtol=1e-13)
    c=.75*ac*(2+3*ac)
    def fun(x,v):return [v[1],(v[1]-3*ac*x*x*v[0])/(1-x)]
    s=solve_ivp(fun,(1-cut,0),[1-3*ac*cut+c*cut**2,3*ac-2*c*cut],
      method='DOP853',rtol=rtol,atol=rtol*.01,dense_output=True)
    assert s.success and abs(s.y[0,-1])<1e-9
    def profile(x):
        if x>=1-cut:
            y=1-x;return 1-3*ac*y+c*y*y,3*ac-2*c*y,2*c
        u,v=s.sol(x)
        return u,v,(v-3*ac*x*x*u)/(1-x)
    def sources(x):
        u,v,w=profile(x)
        C=-ac*x*x*u*v/2
        Cp=ac*(x**4*(v*v+u*w)/4+x**3*u*v/2)
        m=-(1-x)*v*v/4-4*(Cp/x if x else 0)*(1-x)+C*(2-3*x)
        d=-x*v*v/4-2*Cp
        return np.array([m,d])
    z=solve_ivp(lambda x,y:sources(x),(0,1),[0.,0.],method='DOP853',
                rtol=rtol,atol=rtol*.01,dense_output=True)
    assert z.success
    mshift=z.y[0,-1]
    def metric(x):
        m,d=z.sol(x);return m-mshift,d
    xph=2/3
    vals=np.array([metric(0)[0],metric(1)[1],*metric(xph)])
    qa=np.array([-quad(lambda x:sources(x)[0],0,1,epsabs=1e-10)[0],
      quad(lambda x:sources(x)[1],0,1,epsabs=1e-10)[0],
      -quad(lambda x:sources(x)[0],xph,1,epsabs=1e-10)[0],
      quad(lambda x:sources(x)[1],0,xph,epsabs=1e-10)[0]])
    err=float(max(abs(qa-vals)))
    assert err<1e-7 and abs(vals[0]-ac/4)<1e-6,(vals,ac,err)
    return ac,profile,sources,metric,vals,err

def diagnostics(ac,profile,sources,metric,vals,eps):
    def quantities(x):
        m,d=metric(x);mx,dx=sources(x)
        N=1-x*(1+eps**2*m)
        Nr=x*x/2*(1+eps**2*(m+x*mx))
        dr=-x*x/2*eps**2*dx
        return N,Nr,eps**2*d,dr
    residuals=[]
    for x in np.linspace(.08,.98,47):
        u,v,w=profile(x);N,Nr,d,dr=quantities(x);r=2/x
        pr=-eps*x*x*v/2
        prr=eps*(x**4*w/4+x**3*v/2)
        # Use quadratic coupling: quartic contribution is higher order.
        C=ac*eps*u*pr;Cp=ac*(pr*pr+eps*u*prr)
        E1=2*(1-N-r*Nr)-r*r*N*pr*pr/2+8*Cp*N*(N-1)+4*C*(3*N-1)*Nr
        E2=dr*(2*r-4*C*(3*N-1))-r*r*pr*pr/2+4*Cp*(N-1)
        residuals.append([abs(E1),abs(E2)])
    res=np.max(residuals,axis=0)
    def orbit(x):
        N,Nr,d,dr=quantities(x);r=2/x
        return r*(Nr+2*N*dr)-2*N
    x=brentq(orbit,.55,.8,xtol=1e-14)
    N,Nr,d,dr=quantities(x)
    M=1+eps**2*vals[0];r=2/x;b=r/np.sqrt(np.exp(2*d)*N)
    # b has no first-order contribution from the orbit displacement, since b'(r0)=0.
    # Relative coefficient at fixed ADM mass = m2(3)-d2(3)-m2(infty).
    bcoef=vals[2]-vals[3]-vals[0]
    measured=(b/(3*np.sqrt(3)*M)-1)/eps**2
    assert abs(measured/bcoef-1)<.01,(measured,bcoef)
    return {'epsilon':eps,'r_ph_over_ADM':float(r/M),'b_crit_over_ADM':float(b/M),
       'relative_b_coefficient_measured':float(measured),'metric_residuals_inf':res.tolist()}

def run():
    verify_variation()
    l=model(1e-6,2e-10);h=model(1e-7,2e-12)
    err=float(max(abs(l[4]-h[4])))
    assert err<1e-6
    ac,p,s,m,vals,qerr=h
    rows=[diagnostics(ac,p,s,m,vals,e) for e in (.04,.02,.01)]
    ratios=np.array([v['metric_residuals_inf'] for v in rows[:-1]])/np.array([v['metric_residuals_inf'] for v in rows[1:]])
    assert np.max(abs(ratios/16-1))<.05,ratios
    coef=float(vals[2]-vals[3]-vals[0])
    print('alpha_c',ac,'m2_ADM,d2_h,m2_ph,d2_ph',vals,'quadrature error',qerr,'refinement',err,flush=True)
    print('relative shadow coefficient fixed ADM',coef,'residual ratios',ratios,flush=True)
    print('diagnostics',rows,flush=True)
    return {'checks_pass':True,'scope':'O(epsilon^2) metric at onset; no complete nonlinear branch',
      'alpha_critical':ac,'m2_ADM':float(vals[0]),'delta2_h':float(vals[1]),
      'm2_at_r3':float(vals[2]),'delta2_at_r3':float(vals[3]),
      'first_law_error':float(abs(vals[0]-ac/4)),'quadrature_error':qerr,'refinement_error':err,
      'relative_shadow_coefficient_fixed_ADM':coef,'residual_ratios':ratios.tolist(),
      'diagnostics':rows,'profile':[{'x':float(x),'u':float(p(x)[0]),
       'm2':float(m(x)[0]),'delta2':float(m(x)[1])} for x in np.linspace(0,1,21)]}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
