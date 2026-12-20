"""Reproduce known Schwarzschild scalar-Gauss-Bonnet linear onset."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import lambertw
from scipy.linalg import eigh_tridiagonal

def fem(n):
    # P1 Galerkin weak form; natural finite-energy condition at horizon.
    yy,ww=np.polynomial.legendre.leggauss(3);t=(yy+1)/2;w=ww/2
    B=np.stack([1-t,t],axis=1);k=[];m=[];rows=[];cols=[];h=1/n
    for e in range(n):
        x=(e+t)*h
        K=(1-(e+.5)*h)/h*np.array([[1.,-1.],[-1.,1.]])
        W=h*np.einsum('g,gi,gj->ij',3*x*x*w,B,B)
        for i in range(2):
            for j in range(2):
                if e+i>0 and e+j>0:
                    rows.append(e+i-1);cols.append(e+j-1);k.append(K[i,j]);m.append(W[i,j])
    A=coo_matrix((k,(rows,cols)),shape=(n,n)).tocsc();M=coo_matrix((m,(rows,cols)),shape=(n,n)).tocsc()
    vals,vec=eigsh(A,k=3,M=M,sigma=0.,which='LM')
    ids=np.argsort(vals);vals=vals[ids];vec=vec[:,ids]
    counts=[]
    for j in range(3):
        z=vec[:,j];mask=abs(z)>1e-8*max(abs(z));sg=np.sign(z[mask]);counts.append(int(np.sum(sg[1:]!=sg[:-1])))
    res=[float(np.linalg.norm(A@vec[:,i]-vals[i]*(M@vec[:,i]))/max(1,np.linalg.norm(A@vec[:,i]))) for i in range(3)]
    return vals,counts,res

def shooting(alpha,cut,profile=False):
    y=cut;c2=3*alpha*(2+3*alpha)/4
    u=1-3*alpha*y+c2*y*y;ux=3*alpha-2*c2*y
    def rhs(x,v):return [v[1],(v[1]-3*alpha*x*x*v[0])/(1-x)]
    grid=np.linspace(1-cut,0,1001) if profile else None
    s=solve_ivp(rhs,[1-cut,0],[u,ux],t_eval=grid,rtol=1e-11,atol=1e-13,method='DOP853')
    assert s.success
    return (s.y[0,-1],s) if profile else s.y[0,-1]

def shoot_roots(cut):
    brackets=[(.3,1.2),(4.,6.),(11.,14.)]
    return np.array([brentq(lambda a:shooting(a,cut),l,r,xtol=1e-12) for l,r in brackets])

def spectrum(alpha,lo,hi,dx):
    z=np.linspace(lo,hi,round((hi-lo)/dx)+1)[1:-1]
    h=(hi-lo)/(len(z)+1);w=lambertw(np.exp(z/2-1)).real
    r=2*(1+w);f=w/(1+w)
    V=f*(2/r**3-48*alpha/r**6)
    eig=eigh_tridiagonal(2/h**2+V,np.full(len(z)-1,-1/h**2),select='i',select_range=(0,0),eigvals_only=True)[0]
    return float(eig)

def run():
    ref=np.array([2.902,19.50,50.93]);a=shoot_roots(1e-6);b=shoot_roots(1e-7)
    e=float(max(abs(a/b-1)));assert e<1e-5 and max(abs(4*b/ref-1))<.003
    prof=[]
    for j,val in enumerate(b):
        end,s=shooting(val,1e-7,True);u=s.y[0,:-1]
        u=u[abs(u)>1e-8*max(abs(u))]
        nodes=int(np.sum(np.sign(u[1:])!=np.sign(u[:-1])))
        assert nodes==j and abs(end)<1e-8,(j,nodes,end)
        prof.append({'nodes':nodes,'boundary_residual':float(end),'samples':[{'x':float(s.t[k]),'phi':float(s.y[0,k])} for k in range(0,1001,100)]})
    rows=[]
    for n in (100,200,400,800):
        v,counts,res=fem(n);assert counts==[0,1,2] and max(res)<1e-7
        err=float(max(abs(v/b-1)))
        rows.append({'N':n,'alpha':v.tolist(),'eta_over_M2':(4*v).tolist(),'node_counts':counts,'max_eigen_residual':max(res),'max_relative_error_vs_shoot':err})
    assert rows[-1]['max_relative_error_vs_shoot']<.001 and all(rows[j]['max_relative_error_vs_shoot']<rows[j-1]['max_relative_error_vs_shoot'] for j in range(1,4))
    dyn=[]
    for mult in (0,.5,.9,1.25,1.5,2.):
        alpha=mult*b[0];ev=[spectrum(alpha,*z) for z in [(-120,200,.2),(-180,300,.1),(-180,300,.05)]]
        if mult<1:
            assert min(ev)>0
        else:
            assert max(ev)<0
            assert max(abs(ev[0]/ev[-1]-1),abs(ev[1]/ev[-1]-1))<.01,(mult,ev)
        dyn.append({'alpha_multiple':mult,'alpha_over_M2':float(alpha),'omega2_boxes':ev,'growth_rate_M':float(np.sqrt(-ev[-1])) if ev[-1]<0 else None})
    print('shooting eta/M²',(4*b).tolist(),'refinement',e,'FEM finest',rows[-1],flush=True)
    print('finite-box modes',dyn,flush=True)
    return {'checks_pass':True,'alpha_over_M2':b.tolist(),'eta_over_M2':(4*b).tolist(),'shooting_refinement':e,
            'modes':prof,'fem':rows,'dynamic_boxes':[[-120,200,.2],[-180,300,.1],[-180,300,.05]],'linear_dynamic_modes':dyn}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
