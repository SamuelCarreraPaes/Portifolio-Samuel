"""Finite-l linearized EsGB equations in Regge-Wheeler gauge by metric jets.

Coordinates (t,r,theta,phi); time dependence exp(s*t); m=0 suffices by
spherical symmetry. Complex-step differentiation with respect to real
perturbation jets, not a high-frequency approximation.
"""
import argparse,json
from pathlib import Path
import numpy as np
from numpy.polynomial.legendre import Legendre
from coupled_branch import integrate
from radial_stability import bg_rhs
from scipy.special import wrightomega

def tensors(g,dg,dd,phi,dp,ddp,a,b):
    """dg[...,i,a,b]=g_ab,i and dd[...,i,j,a,b]=g_ab,ij."""
    gi=np.linalg.inv(g)
    # Gamma lower first index Gamma_{a b c}
    gl=.5*(np.einsum('...bac->...abc',dg)+np.einsum('...cab->...abc',dg)-dg)
    gam=np.einsum('...ad,...dbc->...abc',gi,gl)
    R=.5*(np.einsum('...bcad->...abcd',dd)+np.einsum('...adbc->...abcd',dd)
           -np.einsum('...bdac->...abcd',dd)-np.einsum('...acbd->...abcd',dd))
    R+=np.einsum('...ead,...ebc->...abcd',gl,gam)-np.einsum('...eac,...ebd->...abcd',gl,gam)
    ric=np.einsum('...ac,...abcd->...bd',gi,R)
    tr=np.einsum('...bd,...bd->...',gi,ric)
    P=(R+np.einsum('...bc,...ad->...abcd',ric,g)-np.einsum('...bd,...ac->...abcd',ric,g)
       -np.einsum('...ac,...bd->...abcd',ric,g)+np.einsum('...ad,...bc->...abcd',ric,g)
       +.5*tr[...,None,None,None,None]*(np.einsum('...ac,...bd->...abcd',g,g)-np.einsum('...ad,...bc->...abcd',g,g)))
    Fp=a*phi-b*phi**3;Fpp=a-3*b*phi*phi
    hess=ddp-np.einsum('...cab,...c->...ab',gam,dp)
    outer=np.einsum('...a,...b->...ab',dp,dp)
    S=Fp[...,None,None]*hess+Fpp[...,None,None]*outer
    S_up=np.einsum('...ac,...bd,...cd->...ab',gi,gi,S)
    E=ric-.5*tr[...,None,None]*g+4*np.einsum('...acbd,...cd->...ab',P,S_up)
    E-=.5*(outer-.5*np.einsum('...ab,...ab->...',gi,outer)[...,None,None]*g)
    Ru=np.einsum('...ai,...bj,...ck,...dl,...ijkl->...abcd',gi,gi,gi,gi,R,optimize=True)
    GB=np.einsum('...abcd,...abcd->...',P,Ru)
    scalar=np.einsum('...ab,...ab->...',gi,hess)+Fp*GB
    return E,scalar,GB

def radial_metric(x,y,a,b):
    m,u,v,d=y;mx,_,z,dx=bg_rhs(x,y,a,b)
    r=2/x;N=1-x*m;Nr=x*x*(m+x*mx)/2
    dp=-x*x*v/2;pr=x**3*v/2+x**4*z/4
    dr=-x*x*dx/2;f=np.exp(2*d)*N
    return np.array([f,1/N,r*r,u]),np.array([np.exp(2*d)*(Nr+2*N*dr),-Nr/N**2,2*r,dp])

def background(x,y,a,b):
    v,d=radial_metric(x,y,a,b)
    h=1e-23
    dd=np.imag(radial_metric(x+1j*h,y+1j*h*bg_rhs(x,y,a,b),a,b)[1])/h*(-x*x/2)
    return np.stack([v,d,dd])

def jets(B,theta,l,s,h=1e-24,include_pert=True):
    """Batch of baseline and 15 independent radial jets with imaginary amplitude."""
    f,rr,r2,phi=B[0];st=np.sin(theta);ct=np.cos(theta)
    Y=Legendre.basis(l);A=np.array([Y(ct),-st*Y.deriv()(ct),st*st*Y.deriv(2)(ct)-ct*Y.deriv()(ct)])
    sph=np.array([st*st,2*st*ct,2*(ct*ct-st*st)])
    n=16 if include_pert else 1
    g=np.zeros((n,4,4),complex);dg=np.zeros((n,4,4,4),complex);dd=np.zeros((n,4,4,4,4),complex)
    p=np.full(n,phi,complex);dp=np.zeros((n,4),complex);ddp=np.zeros((n,4,4),complex)
    def put(i,j,T,rad,ang,time):
        # T index in batch, derivatives as raw ordinary coordinate partials.
        g[T,i,j]+=rad[0]*ang[0]*time[0]
        for k,(ar,at,au) in enumerate([(0,0,1),(1,0,0),(0,1,0),(0,0,0)]):
            if k==3:continue
            dg[T,k,i,j]+=rad[ar]*ang[at]*time[au]
            for q,(br,bt,bu) in enumerate([(0,0,1),(1,0,0),(0,1,0),(0,0,0)]):
                if q==3:continue
                dd[T,k,q,i,j]+=rad[ar+br]*ang[at+bt]*time[au+bu]
    for (i,j),rad,ang in [((0,0),-B[:,0],[1,0,0]),((1,1),B[:,1],[1,0,0]),((2,2),B[:,2],[1,0,0]),((3,3),B[:,2],sph)]:
        put(i,j,slice(None),rad,ang,[1,0,0])
    dp[:,1]=B[1,3];ddp[:,1,1]=B[2,3]
    if include_pert:
        time=[1,s,s*s]
        angprod=np.array([A[0]*sph[0],A[1]*sph[0]+A[0]*sph[1],A[2]*sph[0]+2*A[1]*sph[1]+A[0]*sph[2]])
        for field in range(5):
            for order in range(3):
                idx=1+3*field+order
                q=np.eye(3)[order]*1j*h
                def prod(rad):
                    return np.array([rad[0]*q[0],rad[1]*q[0]+rad[0]*q[1],
                                     rad[2]*q[0]+2*rad[1]*q[1]+rad[0]*q[2]])
                if field==0:put(0,0,idx,prod(B[:,0]),A,time)
                if field==1:
                    put(0,1,idx,q,A,time);put(1,0,idx,q,A,time)
                if field==2:put(1,1,idx,prod(B[:,1]),A,time)
                if field==3:
                    put(2,2,idx,prod(B[:,2]),A,time);put(3,3,idx,prod(B[:,2]),angprod,time)
                if field==4:
                    p[idx]+=q[0]*A[0]
                    dp[idx,:3]+=[q[0]*A[0]*s,q[1]*A[0],q[0]*A[1]]
                    ddp[idx,:3,:3]+=[[q[0]*A[0]*s*s,q[1]*A[0]*s,q[0]*A[1]*s],
                                    [q[1]*A[0]*s,q[2]*A[0],q[1]*A[1]],
                                    [q[0]*A[1]*s,q[1]*A[1],q[0]*A[2]]]
    return g,dg,dd,p,dp,ddp

def operator(B,theta,l,s,a,b,h=1e-24):
    E,S,GB=tensors(*jets(B,theta,l,s,h),a,b)
    # Mixed orthonormal scaling + angular basis projection. Avoid Y zeros.
    st=np.sin(theta);ct=np.cos(theta);Y=Legendre.basis(l)
    y=Y(ct);dy=-st*Y.deriv()(ct)
    # Tensor difference projects onto the trace-free tensor harmonic.
    ddy=st*st*Y.deriv(2)(ct)-ct*Y.deriv()(ct)
    tf=ddy-ct/st*dy
    f,rr,r2,_=B[0]
    rows=np.stack([E[:,0,0]/(f*y),E[:,0,1]/(np.sqrt(f*rr)*y),E[:,1,1]/(rr*y),
                   E[:,0,2]/(np.sqrt(f*r2)*dy),E[:,1,2]/(np.sqrt(rr*r2)*dy),
                   (E[:,2,2]+E[:,3,3]/st**2)/(2*r2*y),
                   (E[:,2,2]-E[:,3,3]/st**2)/(r2*tf),S/y],axis=0)
    metric_diag=np.array([f,rr,r2,r2*st**2])
    bgres=max(np.max(abs(E[0]/np.sqrt(np.outer(metric_diag,metric_diag)))),abs(S[0]))
    return np.imag(rows[:,1:])/h,float(bgres),float(GB[0].real)


class Reduced:
    def __init__(self,a,b,e,l,s,cut=1e-7,rtol=2e-12):
        self.a,self.b,self.e,self.l,self.s=a,b,e,l,s
        self.bg,_=integrate(a,b,e,cut,rtol)
        self.dinf=self.bg.y[3,-1]
    def B(self,r):
        x=2/r;y=self.bg.sol(x);y[3]-=self.dinf
        return background(x,y,self.a,self.b)
    def full(self,r,theta=.7):
        B=self.B(r)
        # Analytic polynomial dependence on s; for real s one call suffices.
        if np.isreal(self.s):
            return operator(B,theta,self.l,float(np.real(self.s)),self.a,self.b)
        c0,br,gb=operator(B,theta,self.l,0.,self.a,self.b)
        c1=operator(B,theta,self.l,1.,self.a,self.b)[0]
        cm=operator(B,theta,self.l,-1.,self.a,self.b)[0]
        return c0+self.s*(c1-cm)/2+self.s**2*((c1+cm)/2-c0),br,gb
    def algebra(self,r,C=None):
        if C is None:C=self.full(r)[0]
        # State (H1,K,phi,phi_r); solve 5 first-order/algebraic equations.
        rows=[6,1,2,3,4];unknown=[0,6,1,4,10];known=[3,9,12,13]
        other=sorted(set(range(15))-set(unknown+known))
        block=C[np.ix_(rows,unknown)]
        assert np.max(abs(C[np.ix_(rows,other)]))<1e-9*max(1,np.max(abs(C)))
        mat=np.linalg.solve(block,-C[np.ix_(rows,known)])
        return mat, np.linalg.cond(block)
    def d_algebra(self,r,h):
        return (self.algebra(r-2*h)[0]-8*self.algebra(r-h)[0]+8*self.algebra(r+h)[0]-self.algebra(r+2*h)[0])/(12*h)
    def reduce(self,r,step=1e-4):
        C,br,GB=self.full(r)
        A,cond=self.algebra(r,C)
        h=step*min(r-2,r)
        Ap=self.d_algebra(r,h)
        dtype=A.dtype
        # state-derivative map, unknown final row = scalar second derivative
        D=np.array([A[3],A[4],np.array([0,0,0,1]),np.zeros(4)],dtype=dtype)
        def build(D):
            J=np.zeros((15,4),dtype=dtype)
            J[[0,6,1,4,10]]=A
            J[[3,9,12,13]]=np.eye(4)
            # r differentiation of algebraic H2 and first derivatives H0',H1',K'
            J[[7,2,5,11]]=Ap[[1,2,3,4]]+A[[1,2,3,4]]@D
            J[14]=D[3]
            return J
        J=build(D)
        tmp=D.copy();tmp[3,0]=1
        coeff=(C[7]@(build(tmp)-J))[0]
        assert abs(coeff)>1e-10
        D[3]=-(C[7]@J)/coeff
        J=build(D)
        res=C@J
        identity=(Ap[0]+A[0]@D-A[2])
        # A genuine solution must fulfill all unused equations AND H0 derivative identity.
        err=max(np.max(abs(res))/(1+np.max(abs(C))*np.max(abs(J))),
                np.max(abs(identity))/(1+np.max(abs(Ap))+np.max(abs(A))*np.max(abs(D))))
        return D,J,float(err),float(cond),br

def zerilli_potential(r,l):
    f=1-2/r;n=(l-1)*(l+2)/2
    return 2*f*(n*n*(n+1)*r**3+3*n*n*r*r+9*n*r+9)/(r**3*(n*r+3)**2)

def z_row(r,J,l):
    f=1-2/r;n=(l-1)*(l+2)/2
    # Zerilli-Moncrief normalization, M=1.
    return r/(n+1)*(J[9]+f/(n+3/r)*(J[6]-r*J[10]))


def scaled_matrix(o,r,step=1e-4):
    """dX/dz for X=(Zproxy,K,r*phi,r*f*phi_r), z Schwarzschild tortoise.
    Zproxy equals the Zerilli-Moncrief field on Schwarzschild only.
    """
    s=o.s;l=o.l;n=(l-1)*(l+2)/2;f=1-2/r;fp=2/r**2
    D,J,err,cond,br=o.reduce(r,step)
    T=np.array([[-r*f/(n*r+3)/s,r*r/(n*r+3),0,0],[0,1,0,0],
                [0,0,r,0],[0,0,0,r*f]])
    Tp=np.array([[-(3+2*n)/(n*r+3)**2/s,0,0,0],[0,0,0,0],[0,0,1,0],[0,0,0,1.]])
    # d[(r-2)/(nr+3)]/dr = (3+2n)/(nr+3)^2.
    Tp[0,1]=(n*r*r+6*r)/(n*r+3)**2
    M=f*(Tp+T@D)@np.linalg.inv(T)
    return M,err,cond,br,J

def gr_control(o,r):
    M,err,cond,br,J=scaled_matrix(o,r)
    l=o.l;n=(l-1)*(l+2)/2;f=1-2/r
    # Independent known Schwarzschild K=A(r)*Z+Z_z reconstruction.
    A=(n*(n+1)*r*r+3*n*r+6)/(r*r*(n*r+3))
    Ap=np.imag((n*(n+1)*(r+1e-24j)**2+3*n*(r+1e-24j)+6)/((r+1e-24j)**2*(n*(r+1e-24j)+3)))/1e-24
    L=np.array([[-A,1,0,0],[1,0,0,0],[0,0,1,0],[0,0,f/r,1]])
    Lp=np.zeros((4,4));Lp[0,0]=-Ap;Lp[3,2]=2/r**3-f/r**2
    U=(f*Lp+L@M)@np.linalg.inv(L)
    # (Z_z,Z,Psi,Psi_z), with d/dz.
    Vz=zerilli_potential(r,l);Vs=f*(l*(l+1)/r**2+2/r**3-48*o.a/r**6)
    ref=np.array([[0,o.s**2+Vz,0,0],[1,0,0,0],[0,0,0,1],[0,0,o.s**2+Vs,0]])
    # Verify Moncrief reconstruction separately.
    zcalc=z_row(r,J,l)
    zref=np.array([-r*f/(n*r+3)/o.s,r*r/(n*r+3),0,0])
    return float(np.max(abs(U-ref))),float(np.max(abs(zcalc-zref)))


def audit(data):
    ac=data['alpha_critical'];err=zerr=0.;count=0
    for l in [2,3,4]:
        for s in [.1,.13+.31j]:
            o=Reduced(ac,1,0.,l,s)
            for r in [2.01,2.1,3.,4.,10.,100.]:
                er,ze=gr_control(o,r);err=max(err,er);zerr=max(zerr,ze);count+=1
    assert err<1e-8 and zerr<1e-8
    rows=[]
    for c in data['branches']:
        a,b,e=[c[k] for k in ('alpha_horizon_units','beta','epsilon')]
        ang=res=bg=refine=0.;count_case=0
        for l in [2,3,4]:
            for s in [.1,.13+.31j]:
                o=Reduced(a,b,e,l,s)
                for r in [2.01,2.1,3.,4.,10.,100.]:
                    C,br,_=o.full(r,.7);Ca=o.full(r,1.1)[0]
                    # Angular equations divided by exact spherical harmonic projections.
                    ang=max(ang,float(np.max(abs(C-Ca))/(1+np.max(abs(C)))))
                    M,er,co,br,_=scaled_matrix(o,r,1e-4)
                    M2,er2,*_=scaled_matrix(o,r,2e-4)
                    res=max(res,er,er2);bg=max(bg,br)
                    refine=max(refine,float(np.max(abs(M-M2))/(1+np.max(abs(M2)))))
                    count_case+=1
        assert ang<1e-9 and res<1e-8 and bg<1e-8 and refine<1e-6
        rows.append({'beta':b,'epsilon':e,'cases':count_case,'angular_projection_error':ang,
                     'full_equation_relative_residual':res,'background_residual':bg,'derivative_refinement_relative_error':refine})
        print('operator audit',rows[-1],flush=True)
    return {'GR_controls':count,'GR_operator_max_abs_error':err,'GR_Zerilli_reconstruction_max_abs_error':zerr,'cases':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    Path(args.output).write_text(json.dumps(audit(json.loads(Path(args.background).read_text())),indent=2,allow_nan=False)+'\n')
