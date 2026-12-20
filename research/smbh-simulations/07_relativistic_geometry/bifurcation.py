"""Cubic-order solvability in known EsGB near Schwarzschild onset."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.sparse import coo_matrix,bmat,csc_matrix
from scipy.sparse.linalg import eigsh,spsolve
from metric_response import model

def coefficients(mdl,x):
    _,_,sources,metric,_,_=mdl
    m,d=metric(x);mx,dx=sources(x)
    return (1-x)*d-x*m,x**3*(-d/2-m-x*mx/2+(1-x)*dx)

def continuum(mdl):
    ac,u,_,_,vals,_=mdl
    opts={'epsabs':1e-10,'epsrel':1e-10}
    J=quad(lambda x:3*x*x*u(x)[0]**2,0,1,**opts)[0]
    Q=quad(lambda x:3*x*x*u(x)[0]**4,0,1,**opts)[0]
    I=quad(lambda x:coefficients(mdl,x)[0]*u(x)[1]**2,0,1,**opts)[0]
    H=coefficients(mdl,1)[1]-2*quad(lambda x:u(x)[0]*u(x)[1]*coefficients(mdl,x)[1],0,1,**opts)[0]
    shift=(I+2*ac*H)/J
    slope=Q/J
    return np.array([shift,slope,shift-2*ac*vals[0]]),[J,Q,I,H]

def fem(mdl,n,beta_values):
    z,w=np.polynomial.legendre.leggauss(4);t=(z+1)/2;w=w/2
    B=np.stack((1-t,t),axis=1);h=1/n;D=np.array([-1,1])/h
    ids=np.arange(n)[:,None]+np.arange(2)
    ii=np.broadcast_to(ids[:,:,None],(n,2,2)).ravel()
    jj=np.broadcast_to(ids[:,None,:],(n,2,2)).ravel()
    ok=(ii>0)&(jj>0)
    def mat(T):
        return coo_matrix((T.ravel()[ok],(ii[ok]-1,jj[ok]-1)),shape=(n,n)).tocsc()
    def vec(T):return np.bincount(ids.ravel(),weights=T.ravel(),minlength=n+1)[1:]
    x=(np.arange(n)[:,None]+t)*h;wt=w*h
    K=mat(np.einsum('eg,i,j->eij',(1-x)*wt,D,D))
    W=mat(np.einsum('eg,gi,gj->eij',3*x*x*wt,B,B))
    ev,V=eigsh(K,M=W,k=1,sigma=0,which='LM',v0=np.ones(n))
    ac=float(ev[0]);u=V[:,0]/V[-1,0];U=np.r_[0,u][ids]
    ug=U@B.T;du=U@D
    P,T=np.array([coefficients(mdl,v) for v in x.ravel()]).reshape(n,4,2).transpose(2,0,1)
    Wu=W@u
    # Residual forcing in Galerkin form, include horizon surface term.
    v0=vec(-np.einsum('eg,e,i->ei',P*wt,du,D)
           +2*ac*np.einsum('eg,e,gi->ei',T*wt,du,B)
           +2*ac*np.einsum('eg,eg,i->ei',T*wt,ug,D))
    v0[-1]-=2*ac*coefficients(mdl,1)[1]
    q=vec(np.einsum('eg,gi->ei',3*x*x*wt*ug**3,B))
    e=np.zeros(n);e[-1]=1
    A=bmat([[K-ac*W,csc_matrix(-Wu[:,None])],[csc_matrix(e[None,:]),None]],format='csc')
    rows=[]
    for beta in beta_values:
        rhs=np.r_[v0-beta*q,0.]
        sol=spsolve(A,rhs);res=float(np.max(abs(A@sol-rhs)))
        assert res<1e-8 and abs(sol[-2])<1e-10
        projection=-u@(v0-beta*q)/(u@Wu)
        assert abs(projection-sol[-1])<1e-8
        rows.append({'beta':beta,'a2':float(sol[-1]),'residual_inf':res,
                     'v_h':float(sol[-2]),'v_max_abs':float(np.max(abs(sol[:-1])))})
    return {'n':n,'alpha_critical':ac,'branches':rows}

def run():
    coarse=model(1e-6,2e-10);fine=model(1e-7,2e-12)
    c,_=continuum(coarse);a,integrals=continuum(fine)
    err=float(max(abs(c-a)));assert err<1e-6 and a[1]>0
    betas=[0.,.25,1.,2.]
    rows=[{'beta':b,'a2_horizon_fixed':float(a[0]+a[1]*b),
           'a2_ADM_normalized':float(a[2]+a[1]*b),'a2_test_field':float(a[1]*b)}
          for b in betas]
    meshes=[fem(fine,n,betas) for n in (100,200,400)]
    errs=[max(abs(f['a2']-r['a2_horizon_fixed']) for f,r in zip(m['branches'],rows)) for m in meshes]
    assert errs[-1]<1e-3 and errs[-1]<errs[0]
    zero=float(-a[2]/a[1])
    print('coefficients horizon intercept, slope, ADM intercept:',a,'refinement',err,flush=True)
    print('beta for zero ADM coefficient',zero,'FEM errors',errs,flush=True)
    print('branches',rows,flush=True)
    return {'checks_pass':True,'scope':'cubic scalar/second-order metric solvability only; not stability',
        'alpha_critical':fine[0],'coefficient_at_beta_zero_horizon_fixed':float(a[0]),
        'slope_beta':float(a[1]),'coefficient_at_beta_zero_ADM_normalized':float(a[2]),
        'beta_zero_ADM_coefficient':zero,'quadrature_integrals':integrals,
        'refinement_error':err,'fem_absolute_errors':errs,'fem':meshes,'branches':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
