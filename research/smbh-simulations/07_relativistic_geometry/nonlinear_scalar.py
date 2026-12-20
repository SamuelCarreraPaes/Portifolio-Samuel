"""Static scalar-Gauss-Bonnet nonlinear test-field benchmark (no metric response)."""
import argparse, json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from scipy.linalg import eigh_tridiagonal
from scipy.special import lambertw
from scalarization_onset import shooting as linear_shooting

def shot(a,b,A,cut=1e-7):
    F=a*A-b*A**3
    c2=.75*(2*F+3*(a-3*b*A*A)*F)
    def rhs(x,y):
        return [y[1],(y[1]-3*x*x*(a*y[0]-b*y[0]**3))/(1-x)]
    s=solve_ivp(rhs,(1-cut,0),[A-3*F*cut+c2*cut**2,3*F-2*c2*cut],
                method='DOP853',rtol=2e-11,atol=1e-13,dense_output=True)
    if not s.success: raise RuntimeError(s.message)
    def prof(x):
        x=np.asarray(x);y=1-x
        return np.where(x<=1-cut,s.sol(np.minimum(x,1-cut))[0],A-3*F*y+c2*y*y)
    return float(s.y[0,-1]),prof

def branch(a,b):
    A=brentq(lambda A:shot(a,b,A)[0]/A,1e-6,np.sqrt(a/b)*(1-1e-10),xtol=1e-13)
    res,prof=shot(a,b,A)
    return A,res,prof

def fem(a,b,n,prof):
    z,w=np.polynomial.legendre.leggauss(4);t=(z+1)/2;w=w/2
    h=1/n;B=np.stack([1-t,t],axis=1)
    x=(np.arange(n)[:,None]+t)*h
    wt=3*x*x*w*h
    K=((1-(np.arange(n)+.5)*h)/h)[:,None,None]*np.array([[1.,-1.],[-1.,1.]])
    W=np.einsum('eg,gi,gj->eij',wt,B,B)
    ids=np.arange(n)[:,None]+np.arange(2)
    ii=np.broadcast_to(ids[:,:,None],(n,2,2)).ravel()
    jj=np.broadcast_to(ids[:,None,:],(n,2,2)).ravel()
    ok=(ii>0)&(jj>0)
    def asm(T):return coo_matrix((T.ravel()[ok],(ii[ok]-1,jj[ok]-1)),shape=(n,n)).tocsc()
    L=asm(K-a*W)
    u=prof(np.linspace(0,1,n+1))[1:].copy()
    for it in range(20):
        v=np.r_[0,u][ids]@B.T
        loc=np.einsum('eg,gi->ei',wt*v**3,B)
        N=np.bincount(ids.ravel(),weights=loc.ravel(),minlength=n+1)[1:]
        r=L@u+b*N
        err=float(np.max(abs(r)))
        if err<1e-11:break
        J=L+asm(np.einsum('eg,gi,gj->eij',3*b*wt*v**2,B,B))
        u-=spsolve(J,r)
    else:raise RuntimeError('Newton failed')
    assert min(u)>0
    E=.5*u@(L@u)+b/4*np.sum(wt*v**4)
    return {'n':n,'amplitude':float(u[-1]),'residual_inf':err,'energy':float(E),'iterations':it}

def eig(a,b,prof,lo,hi,dx):
    z=np.linspace(lo,hi,round((hi-lo)/dx)+1)[1:-1]
    h=(hi-lo)/(len(z)+1)
    W=lambertw(np.exp(z/2-1)).real;r=2*(1+W);f=W/(1+W)
    phi=prof(2/r)
    V=f*(2/r**3-48*(a-3*b*phi**2)/r**6)
    return float(eigh_tridiagonal(2/h**2+V,np.full(len(z)-1,-1/h**2),
       select='i',select_range=(0,0),eigvals_only=True)[0])

def run():
    ac=brentq(lambda a:linear_shooting(a,1e-7),.3,1.2,xtol=1e-12)
    data=[];boxes=[(-120,200,.2),(-180,300,.1)]
    for k in (1.01,1.025,1.05,1.1,1.25,1.5,2.):
        a=ac*k;A,res,p=branch(a,1.)
        assert abs(res)<1e-9 and min(p(np.linspace(.0001,1,3000)))>0
        rows=[fem(a,1,n,p) for n in (100,200,400)]
        errs=[abs(q['amplitude']/A-1) for q in rows]
        assert errs[-1]<.001 and errs[-1]<errs[0]
        assert all(q['energy']<0 and q['residual_inf']<1e-8 for q in rows)
        ev=[]
        if k>=1.25:
            for box in boxes:
                zero=eig(a,1,lambda x:np.zeros_like(x),*box)
                nonzero=eig(a,1,p,*box)
                assert zero<0 and nonzero>=0
                ev.append({'box':box,'trivial_omega2':zero,'nontrivial_omega2':nonzero})
        data.append({'alpha_multiple':k,'alpha':a,'phi_h':A,'shooting_residual':res,
            'fem':rows,'amplitude_errors':errs,'spectra':ev,
            'profile':[{'x':float(x),'phi':float(y)} for x,y in zip(np.linspace(0,1,21),p(np.linspace(0,1,21)))]})
        print(f'alpha/ac={k:.3f} phi_h={A:.9f} FEM err={errs[-1]:.3g} E={rows[-1]["energy"]:.6g} spectra={ev}',flush=True)
    slope=float(np.polyfit(np.log([q['alpha_multiple']-1 for q in data[:3]]),np.log([q['phi_h'] for q in data[:3]]),1)[0])
    assert abs(slope-.5)<.05,slope
    a=1.25*ac;A,_,p=branch(a,1.);B,_,q=branch(a,2.)
    grid=np.linspace(0,1,500)
    scale=float(np.max(abs(np.sqrt(2)*q(grid)-p(grid)))/A)
    assert scale<1e-7
    print('near-onset slope',slope,'beta scaling error',scale,flush=True)
    return {'checks_pass':True,'scope':'fixed Schwarzschild metric; static test-field and scalar operator only',
      'alpha_critical':ac,'beta':1.,'near_onset_slope':slope,'beta_scaling_error':scale,'branches':data}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
