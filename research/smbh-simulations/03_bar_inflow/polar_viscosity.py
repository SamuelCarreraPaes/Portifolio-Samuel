"""D5: radial shear closure for the polar conserved angular momentum."""
import numpy as np
from numba import njit
import polar_hydro as P

@njit(cache=True)
def viscous_rhs(U,r,rf,dr,dp,nu,floor,cut):
    n,p=U.shape[1:]
    F=np.zeros((n+1,p)); diss=0.
    for i in range(1,n):
        for j in range(p):
            a=max(U[0,i-1,j],floor);b=max(U[0,i,j],floor)
            rho=2*a*b/(a+b)
            ol=U[2,i-1,j]/(a*r[i-1]**2)
            or_=U[2,i,j]/(b*r[i]**2)
            F[i,j]=-rf[i]**3*nu[i]*rho*(or_-ol)/dr
            diss+=F[i,j]*(ol-or_)*dp
    L=np.empty((n,p))
    for i in range(n):
        A=.5*(rf[i+1]**2-rf[i]**2)
        for j in range(p): L[i,j]=-(F[i+1,j]-F[i,j])/A
    return L,np.sum(F[cut,:])*dp,diss

@njit(cache=True)
def diagonal_bound(r,rf,dr,nu):
    # Harmonic density <= 2*rho_i. Conservative linear diffusion CFL
    # bound independent of the density, including very dilute cells.
    bound=0.
    for i in range(len(r)):
        A=.5*(rf[i+1]**2-rf[i]**2)
        a=rf[i]**3*nu[i] if i>0 else 0.
        b=rf[i+1]**3*nu[i+1] if i<len(r)-1 else 0.
        bound=max(bound,2*(a+b)/(r[i]**2*A*dr))
    return bound

@njit(cache=True)
def evolve(U,r,rf,phi,vol,c,floor,am,mode,reflect,cut,t0,tend,cfl,alpha):
    dr=rf[1]-rf[0];dp=2*np.pi/len(phi);t=t0;steps=0
    budget=np.zeros(10) # first eight exactly D4; index8 viscous J outward, 9 global dissipation
    nu=alpha*c*c*np.sqrt(rf**2+.05**2)
    rate=diagonal_bound(r,rf,dr,nu)
    while t<tend-1e-13:
        q=P.primitive(U,r,floor);dt=tend-t
        for i in range(len(r)):
            for j in range(len(phi)):
                dt=min(dt,cfl*dr/(abs(q[1,i,j])+c),cfl*r[i]*dp/(abs(q[2,i,j])+c))
        if rate>0:dt=min(dt,.4/rate)
        if not np.isfinite(dt) or dt<1e-10:raise ValueError("step invalid")
        l0,f0=P.rhs(U,r,rf,phi,dr,dp,c,floor,t,am,mode,reflect,cut,True,True)
        if alpha>0:
            v0,j0,d0=viscous_rhs(U,r,rf,dr,dp,nu,floor,cut);l0[2]+=v0
        U1=U+dt*l0;budget[7]+=P.fix(U1,vol,floor,cut,.5)
        l1,f1=P.rhs(U1,r,rf,phi,dr,dp,c,floor,t+dt,am,mode,reflect,cut,True,True)
        if alpha>0:
            v1,j1,d1=viscous_rhs(U1,r,rf,dr,dp,nu,floor,cut);l1[2]+=v1
            budget[8]+=.5*dt*(j0+j1);budget[9]+=.5*dt*(d0+d1)
        U=.5*U+.5*(U1+dt*l1);budget[7]+=P.fix(U,vol,floor,cut,1.)
        budget[:5]+=.5*dt*(f0+f1)
        if mode==1:
            f=1-np.exp(-dt/.05)
            for i in range(len(r)):
                if r[i]<.06:
                    for j in range(len(phi)):
                        dm=max(f*(U[0,i,j]-10*floor),0.)
                        frac=dm/U[0,i,j]
                        if i<cut:
                            budget[5]+=dm*vol[i];budget[6]+=frac*U[2,i,j]*vol[i]
                        for k in range(3):U[k,i,j]*=1-frac
        t+=dt;steps+=1
    return U,budget,steps
