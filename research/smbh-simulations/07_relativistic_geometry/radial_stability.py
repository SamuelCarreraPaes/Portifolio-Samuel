"""Constrained spherical quadratic action for static EsGB backgrounds."""
import argparse,json
from pathlib import Path
import numpy as np
import sympy as sp
from scipy.sparse import coo_matrix
from scipy.linalg import eigh_tridiagonal
from scipy.special import lambertw
from scipy.sparse.linalg import eigsh
from coupled_branch import integrate,parts
from scalarization_onset import spectrum

r,N,Nr,u,p,d,dr,a,b=sp.symbols('r N Nr u p d dr a b')
k=a*u-b*u**3
L=sp.exp(d)*(2*(1-N-r*Nr)-r*r*N*p*p/2-4*k*p*(N-1)*(Nr+2*N*dr))
Hfun=sp.lambdify((r,N,Nr,u,p,d,dr,a,b),list(sp.hessian(L,(N,Nr,u,p))),'numpy',cse=True)

def bg_rhs(x,y,a,b):
    m,u,v,d=y
    m0,m1,d0,d1,S0,S1,_,_=parts(x,m,u,v,a,b)
    z=-S0/S1
    return np.array([m0+m1*z,v,z,d0+d1*z])

def local(x,y,a,b):
    m,u,v,d=y;mx,ux,z,dx=bg_rhs(x,y,a,b)
    r=2/x;N=1-x*m;Nr=x*x*(m+x*mx)/2;dr=-x*x*dx/2
    p=-x*x*v/2;pr=x**3*v/2+x**4*z/4
    k=a*u-b*u**3;l=a-3*b*u*u;C=k*p;Cp=l*p*p+k*pr
    D=2*r-4*C*(3*N-1);Dp=2-4*(Cp*(3*N-1)+3*C*Nr)
    A=8*N*(N-1)*k/D
    Ap=8*((2*N-1)*Nr*k+N*(N-1)*l*p)/D-A*Dp/D
    EN=-2-r*r*p*p/2+8*Cp*(2*N-1)+12*C*Nr
    F1=-r*r*N*p+16*N*(N-1)*l*p+4*(3*N-1)*Nr*k
    B=(EN*A-D*Ap+F1)/D
    h=Hfun(r,N,Nr,u,p,d,dr,a,b)
    H=np.stack([np.broadcast_to(q,np.shape(x)) for q in h]).reshape(4,4,*np.shape(x))
    Q02=A*(B*H[1,0]+H[1,2]);Q12=A*(A*H[1,0]+H[1,3])
    Tkin=4*np.exp(-d)*(1-N)*k*A/N**2
    return A,Ap,B,EN,D,N,k,l,p,pr,Nr,dr,H,Q02,Q12,Tkin

def profiles(x,y,a,b):
    q=local(x,y,a,b);A,Ap,B,EN,D,N,k,l,p,pr,Nr,dr,H,Q02,Q12,Tkin=q
    h=1e-24;dy=bg_rhs(x,y,a,b)
    qc=local(x+1j*h,y+1j*h*dy,a,b)
    def deriv(i):return -x*x/2*np.imag(qc[i])/h
    Bp=deriv(2);Q02p=deriv(13);Q12p=deriv(14);Tkinp=deriv(15)
    # 3 remaining coefficients of T^T H T, where n=A f'+B f.
    V0=np.array([B,Bp,np.ones_like(x),np.zeros_like(x)])
    V1=np.array([A,Ap+B,np.zeros_like(x),np.ones_like(x)])
    dot=lambda v,w:np.einsum('i...,ij...,j...->...',v,H,w)
    s00=dot(V0,V0);s01=dot(V0,V1)-Q02p;s11=dot(V1,V1)-2*Q02-Q12p
    r=2/x;d=y[3]
    K=np.exp(-d)*r*r/N+8*np.exp(-d)*(1-N)*k*B/N**2-Tkinp
    P=-s11
    # f coefficient of linearized Hamiltonian constraint, independent from Hessian.
    F0=8*N*(N-1)*((a-3*b*y[1]**2)*pr-6*b*y[1]*p*p)+4*(3*N-1)*Nr*l*p
    residual=-D*Bp+EN*B+F0
    return K,P,s01,s00,residual

def radial(z,s,a,b):
    w=lambertw(np.exp(z/2-1)).real;x=1/(1+w);r=2/x
    y=s.sol(x);y[3]-=s.y[3,-1]
    K,P,S,T,res=profiles(x,y,a,b)
    # ψ=r f and reference Schwarzschild tortoise coordinate.
    f0=w/(1+w)
    return K*f0/r**2,P/(r**2*f0),-P/r**3-S/r**2,P*f0/r**4+2*S*f0/r**3-T*f0/r**2,res

def eig(s,a,b,lo,hi,step):
    n=round((hi-lo)/step);h=(hi-lo)/n
    pts,w=np.polynomial.legendre.leggauss(4);t=(1+pts)/2;w=w/2
    z=lo+(np.arange(n)[:,None]+t)*h
    W,P,C,V,res=radial(z.ravel(),s,a,b)
    W,P,C,V=[q.reshape(n,4) for q in (W,P,C,V)]
    assert np.min(W)>0 and np.min(P)>0
    B=np.array([1-t,t]);D=np.array([-1,1])/h
    # Integrate cross term 2 C ψ ψ' in spatial form.
    em=h*np.einsum('eg,g,ig,jg->eij',W,w,B,B)
    ek=h*(np.einsum('eg,g,i,j->eij',P,w,D,D)+np.einsum('eg,g,ig,j->eij',C,w,B,D)+np.einsum('eg,g,i,jg->eij',C,w,D,B)+np.einsum('eg,g,ig,jg->eij',V,w,B,B))
    diag=ek[:-1,1,1]+ek[1:,0,0];off=ek[1:-1,0,1]
    # positive row sum mass lumping, convergence checked by refinement.
    mass=em[:-1,1,:].sum(axis=1)+em[1:,0,:].sum(axis=1)
    diag=diag/mass;off=off/np.sqrt(mass[:-1]*mass[1:])
    ev=eigh_tridiagonal(diag,off,select='i',select_range=(0,0),eigvals_only=True)[0]
    return float(ev),float(max(abs(res))),float(min(W.ravel())),float(min(P.ravel()))

def run(src):
    data=json.loads(Path(src).read_text())
    ac=data['alpha_critical'];rows=[]
    # Schwarzschild control: compare against the exact G4c scalar operator.
    z=np.linspace(-20,100,1000);w=lambertw(np.exp(z/2-1)).real;r=2*(1+w);f=w/(1+w)
    s,_=integrate(1.25*ac,1.,0.,1e-7,2e-12)
    W,P,C,V,R=radial(z,s,1.25*ac,1.)
    # numerical derivative of the cross term, compare independent analytic potential.
    h=1e-3
    Cp=(radial(z-2*h,s,1.25*ac,1.)[2]-8*radial(z-h,s,1.25*ac,1.)[2]+8*radial(z+h,s,1.25*ac,1.)[2]-radial(z+2*h,s,1.25*ac,1.)[2])/(12*h)
    err=float(max(abs(V-Cp-f*(2/r**3-48*1.25*ac/r**6))))
    print('control coefficients',max(abs(W-1)),max(abs(P-1)),err,flush=True)
    assert max(abs(W-1))<1e-8 and max(abs(P-1))<1e-8 and err<1e-7
    # Extension: additional above/below-threshold controls against the independent G4c operator.
    ctrl=[]
    for mult in (.5,2.):
        sc,_=integrate(mult*ac,1.,0.,1e-7,2e-12)
        box=(-28,300,.1)
        ev=eig(sc,mult*ac,1.,*box)[0];ref=spectrum(mult*ac,*box)
        assert ev*ref>0 and abs(ev-ref)<1e-5
        ctrl.append({'alpha_multiple':mult,'FEM_omega2':ev,'FD_omega2':ref})
        print('independent spectrum control',ctrl[-1],flush=True)
    for entry in data['branches']:
        a=entry['alpha_horizon_units'];b=entry['beta'];e=entry['epsilon']
        s,_=integrate(a,b,e,1e-7,2e-12)
        z=np.linspace(-24,300,1800)
        W,P,C,V,R=radial(z,s,a,b)
        print('branch',b,e,'W/P range',min(W),max(W),min(P),max(P),'constraint',max(abs(R)),flush=True)
        assert min(W)>0 and min(P)>0 and max(abs(R))<1e-7
        xc=np.r_[np.geomspace(1e-8,.1,400),np.linspace(.1,.9,600),1-np.geomspace(.1,1e-6,400)]
        yc=s.sol(xc);yc[3]-=s.y[3,-1]
        Kc,Pc,_,_,Rc=profiles(xc,yc,a,b)
        Wc=Kc*(1-xc)*xc**2/4;Pc=Pc*xc**2/(4*(1-xc))
        assert min(Wc)>0 and min(Pc)>0 and max(abs(Rc))<1e-7
        tests=[eig(s,a,b,*box) for box in [(-24,150,.2),(-28,300,.1)]]
        print('finite eig',tests,flush=True)
        rows.append({'beta':b,'epsilon':e,'W_range':[float(min(W)),float(max(W))],'P_range':[float(min(P)),float(max(P))],
                     'speed2_range':[float(min(P/W)),float(max(P/W))],'constraint_residual':float(max(abs(R))), 'compact_scan':{'x_min':float(min(xc)),'x_max':float(max(xc)),'W_min':float(min(Wc)),'P_min':float(min(Pc)),'speed2_min':float(min(Pc/Wc))},
                     'boxes':[{'omega2':t[0],'constraint_residual':t[1],'W_min':t[2],'P_min':t[3]} for t in tests]})
    return {'scope':'constrained spherical linear quadratic action, sampled exterior and finite Dirichlet boxes','checks_pass':True,'Schwarzschild_potential_error':err,'independent_spectrum_controls':ctrl,'branches':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.background),indent=2,allow_nan=False)+'\n')
