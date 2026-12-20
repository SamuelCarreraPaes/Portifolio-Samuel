"""Euler adiabático axisimétrico r-z, sem swirl, meia esfera z>=0."""
import numpy as np
from numba import njit
from hydro2d import _mc

@njit(cache=True,inline="always")
def hll(rl,ul,vl,pl,rr,ur,vr,pr,gamma):
    cl=np.sqrt(gamma*pl/rl);cr=np.sqrt(gamma*pr/rr)
    sl=min(ul-cl,ur-cr);sr=max(ul+cl,ur+cr)
    el=pl/(gamma-1)+.5*rl*(ul*ul+vl*vl);er=pr/(gamma-1)+.5*rr*(ur*ur+vr*vr)
    a0=rl*ul;a1=rl*ul*ul+pl;a2=rl*ul*vl;a3=(el+pl)*ul
    b0=rr*ur;b1=rr*ur*ur+pr;b2=rr*ur*vr;b3=(er+pr)*ur
    if sl>=0:return a0,a1,a2,a3
    if sr<=0:return b0,b1,b2,b3
    d=sr-sl
    return ((sr*a0-sl*b0+sl*sr*(rr-rl))/d,(sr*a1-sl*b1+sl*sr*(rr*ur-rl*ul))/d,
            (sr*a2-sl*b2+sl*sr*(rr*vr-rl*vl))/d,(sr*a3-sl*b3+sl*sr*(er-el))/d)

@njit(cache=True,inline="always")
def rec(q,k,i,j,axis,side):
    v=q[k,i,j];n,p=q.shape[1:]
    if axis==0 and i>0 and i<n-1:
        return v+side*.5*_mc(v-q[k,i-1,j],q[k,i+1,j]-v)
    if axis==1 and j>0 and j<p-1:
        return v+side*.5*_mc(v-q[k,i,j-1],q[k,i,j+1]-v)
    return v

@njit(cache=True)
def primitive(U,phi,gamma):
    q=np.empty_like(U);n,p=U.shape[1:]
    for i in range(n):
        for j in range(p):
            rho=U[0,i,j]
            if rho<=0 or not np.isfinite(rho):raise ValueError("invalid density")
            u=U[1,i,j]/rho;v=U[2,i,j]/rho
            pr=(gamma-1)*(U[3,i,j]-rho*phi[i,j]-.5*rho*(u*u+v*v))
            if pr<=0 or not np.isfinite(pr):raise ValueError("invalid pressure")
            q[0,i,j]=rho;q[1,i,j]=u;q[2,i,j]=v;q[3,i,j]=pr
    return q

@njit(cache=True)
def valid(U,phi,gamma):
    for i in range(U.shape[1]):
        for j in range(U.shape[2]):
            rho=U[0,i,j]
            if rho<=0 or not np.isfinite(rho):return False
            gas=U[3,i,j]-rho*phi[i,j]-.5*(U[1,i,j]**2+U[2,i,j]**2)/rho
            if gas<=0 or not np.isfinite(gas):return False
    return True

@njit(cache=True)
def rhs(U,r,rf,z,zf,phi,phir,phiz,gr,gz,gamma,reflect,first_order=False):
    q=primitive(U,phi,gamma);n,p=U.shape[1:];dr=rf[1]-rf[0];dz=zf[1]-zf[0]
    side=0 if first_order else 1
    F=np.zeros((4,n+1,p));G=np.zeros((4,n,p+1))
    # Axis face has zero area; no singular ghost flux.
    for i in range(1,n+1):
        l=i-1;h=min(i,n-1)
        for j in range(p):
            a0=rec(q,0,l,j,0,side);a1=rec(q,1,l,j,0,side);a2=rec(q,2,l,j,0,side);a3=rec(q,3,l,j,0,side)
            b0=rec(q,0,h,j,0,-side);b1=rec(q,1,h,j,0,-side);b2=rec(q,2,h,j,0,-side);b3=rec(q,3,h,j,0,-side)
            if min(a0,b0,a3,b3)<=0:
                a0=q[0,l,j];a1=q[1,l,j];a2=q[2,l,j];a3=q[3,l,j]
                b0=q[0,h,j];b1=q[1,h,j];b2=q[2,h,j];b3=q[3,h,j]
            if i==n:b1=-a1 if reflect else max(a1,0.)
            f0,f1,f2,f3=hll(a0,a1,a2,a3,b0,b1,b2,b3,gamma)
            if i==n and (reflect or f0<0.):
                f0,f1,f2,f3=hll(a0,a1,a2,a3,a0,-a1,a2,a3,gamma)
                f0=0.;f2=0.;f3=0.
            F[0,i,j]=rf[i]*f0;F[1,i,j]=rf[i]*f1;F[2,i,j]=rf[i]*f2;F[3,i,j]=rf[i]*(f3+phir[i,j]*f0)
    for i in range(n):
        for j in range(p+1):
            l=max(j-1,0);h=min(j,p-1)
            a0=rec(q,0,i,l,1,side);a1=rec(q,2,i,l,1,side);a2=rec(q,1,i,l,1,side);a3=rec(q,3,i,l,1,side)
            b0=rec(q,0,i,h,1,-side);b1=rec(q,2,i,h,1,-side);b2=rec(q,1,i,h,1,-side);b3=rec(q,3,i,h,1,-side)
            if min(a0,b0,a3,b3)<=0:
                a0=q[0,i,l];a1=q[2,i,l];a2=q[1,i,l];a3=q[3,i,l]
                b0=q[0,i,h];b1=q[2,i,h];b2=q[1,i,h];b3=q[3,i,h]
            if j==0:a1=-b1
            elif j==p:b1=-a1 if reflect else max(a1,0.)
            f0,f1,f2,f3=hll(a0,a1,a2,a3,b0,b1,b2,b3,gamma)
            if j==0:
                f0=0.;f2=0.;f3=0.
            elif j==p and (reflect or f0<0.):
                f0,f1,f2,f3=hll(a0,a1,a2,a3,a0,-a1,a2,a3,gamma)
                f0=0.;f2=0.;f3=0.
            G[0,i,j]=f0;G[1,i,j]=f2;G[2,i,j]=f1;G[3,i,j]=f3+phiz[i,j]*f0
    L=np.empty_like(U);mass=0.;energy=0.
    for i in range(n):
        A=.5*(rf[i+1]**2-rf[i]**2)
        for j in range(p):
            for k in range(4):L[k,i,j]=-(F[k,i+1,j]-F[k,i,j])/A-(G[k,i,j+1]-G[k,i,j])/dz
            L[1,i,j]+=q[3,i,j]*dr/A+q[0,i,j]*gr[i,j]
            L[2,i,j]+=q[0,i,j]*gz[i,j]
        mass+=2*np.pi*A*G[0,i,p];energy+=2*np.pi*A*G[3,i,p]
    for j in range(p):
        mass+=2*np.pi*dz*F[0,n,j];energy+=2*np.pi*dz*F[3,n,j]
    return L,np.array([mass,energy])

@njit(cache=True)
def evolve(U,r,rf,z,zf,phi,phir,phiz,gr,gz,gamma,reflect,t0,tend,cfl,source,ton):
    dr=rf[1]-rf[0];dz=zf[1]-zf[0];t=t0;steps=0;rejects=0;fallback=0
    budget=np.zeros(2)
    while t<tend-1e-13:
        q=primitive(U,phi,gamma);dt=tend-t
        if t<ton:dt=min(dt,ton-t)
        for i in range(len(r)):
            for j in range(len(z)):
                cs=np.sqrt(gamma*q[3,i,j]/q[0,i,j])
                dt=min(dt,cfl/((abs(q[1,i,j])+cs)/dr+(abs(q[2,i,j])+cs)/dz))
        low=False
        L,f=rhs(U,r,rf,z,zf,phi,phir,phiz,gr,gz,gamma,reflect,low)
        while True:
            if dt<1e-12:
                print("collapse t, dt, steps, rejects, fallback",t,dt,steps,rejects,fallback,"rho_min",np.min(q[0]),"p_min",np.min(q[3]))
                raise ValueError("step collapsed")
            W=U+dt*L
            if valid(W,phi,gamma):
                L2,f2=rhs(W,r,rf,z,zf,phi,phir,phiz,gr,gz,gamma,reflect,low)
                Q=.5*(U+W+dt*L2)
                if t<ton:Q+=dt*source
                if valid(Q,phi,gamma):break
            rejects+=1
            if not low:
                low=True
                L,f=rhs(U,r,rf,z,zf,phi,phir,phiz,gr,gz,gamma,reflect,low)
            else:dt*=.5
        if low:fallback+=1
        U=Q;budget+=.5*dt*(f+f2);t+=dt;steps+=1
    return U,budget,steps,rejects,fallback

def grid(nr,nz,L,gravity=False):
    rf=np.linspace(0,L,nr+1);zf=np.linspace(0,L,nz+1)
    r=(rf[:-1]+rf[1:])/2;z=(zf[:-1]+zf[1:])/2
    R=r[:,None];Z=z[None,:];R2=R**2+Z**2+.1**2
    vol=np.pi*(rf[1:]**2-rf[:-1]**2)[:,None]*(zf[1]-zf[0])*np.ones((1,nz))
    if gravity:
        phi=.5*np.log(R2);phir=.5*np.log(rf[:,None]**2+Z**2+.1**2)
        phiz=.5*np.log(R**2+zf[None,:]**2+.1**2);gr=-R/R2;gz=-Z/R2
    else:
        phi=np.zeros((nr,nz));phir=np.zeros((nr+1,nz));phiz=np.zeros((nr,nz+1));gr=np.zeros_like(phi);gz=np.zeros_like(phi)
    return r,rf,z,zf,phi,phir,phiz,gr,gz,vol

def initial(rho,p,phi,gamma=5/3):
    U=np.zeros((4,*phi.shape));U[0]=rho;U[3]=p/(gamma-1)+rho*phi
    return U
def totals(U,vol):return np.array([np.sum(U[k]*vol) for k in (0,3)])
