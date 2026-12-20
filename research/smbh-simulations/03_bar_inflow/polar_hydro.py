"""D2: protótipo isotérmico polar de volumes finitos, J conservado explicitamente."""
import numpy as np
from numba import njit
import math

@njit(cache=True,inline="always")
def mc(a,b):
    if a*b<=0: return 0.
    return math.copysign(min(2*abs(a),2*abs(b),.5*abs(a+b)),a)

@njit(cache=True,inline="always")
def hll(rl,ul,vl,rr,ur,vr,c,contact=False):
    al=min(ul-c,ur-c); ar=max(ul+c,ur+c)
    f0l=rl*ul; f1l=rl*(ul*ul+c*c); f2l=rl*ul*vl
    f0r=rr*ur; f1r=rr*(ur*ur+c*c); f2r=rr*ur*vr
    if al>=0: return f0l,f1l,f2l
    if ar<=0: return f0r,f1r,f2r
    fm=(ar*f0l-al*f0r+al*ar*(rr-rl))/(ar-al)
    fn=(ar*f1l-al*f1r+al*ar*(rr*ur-rl*ul))/(ar-al)
    ft=(ar*f2l-al*f2r+al*ar*(rr*vr-rl*vl))/(ar-al)
    if contact: ft=fm*(vl if fm>=0 else vr)
    return fm,fn,ft

@njit(cache=True)
def primitive(U,r,floor):
    nr,np_=U.shape[1:]
    q=np.empty_like(U)
    maxu=0.; maxphi=0.
    for i in range(nr):
        for j in range(np_):
            rho=max(U[0,i,j],floor); u=U[1,i,j]/rho; v=U[2,i,j]/(rho*r[i])
            q[0,i,j]=rho; q[1,i,j]=u; q[2,i,j]=v
    return q

@njit(cache=True,inline="always")
def reconstruct_radial(q,k,left,right,j,i,nr):
    ql=q[k,left,j]; qr=q[k,right,j]
    a=ql; b=qr
    if i>1 and i<nr: a+=.5*mc(ql-q[k,left-1,j],q[k,left+1,j]-ql)
    if i>0 and i<nr-1: b-=.5*mc(qr-q[k,right-1,j],q[k,right+1,j]-qr)
    return a,b

@njit(cache=True,inline="always")
def reconstruct_azimuth(q,k,i,j,jp,jm,jpp):
    ql=q[k,i,j]; qr=q[k,i,jp]
    return ql+.5*mc(ql-q[k,i,jm],qr-ql),qr-.5*mc(qr-ql,q[k,i,jpp]-qr)

@njit(cache=True)
def rhs(U,r,rf,phi,dr,dp,c,floor,t,am,mode,reflect,cut,contact=False,diode=False):
    nr,np_=U.shape[1:]
    q=primitive(U,r,floor)
    Fx=np.zeros((3,nr+1,np_))
    Fy=np.zeros((3,nr,np_))
    for j in range(np_):
        for i in range(nr+1):
            left=max(0,i-1); right=min(nr-1,i)
            a0,b0=reconstruct_radial(q,0,left,right,j,i,nr)
            a1,b1=reconstruct_radial(q,1,left,right,j,i,nr)
            a2,b2=reconstruct_radial(q,2,left,right,j,i,nr)
            if i==0:
                a1=-b1 if reflect else min(b1,0.)
            elif i==nr:
                b1=-a1 if reflect else max(a1,0.)
            if a0<=0 or b0<=0:
                a0=q[0,left,j]; b0=q[0,right,j]
            f0,f1,f2=hll(a0,a1,a2,b0,b1,b2,c,contact)
            if diode and not reflect:
                if i==0 and f0>0.:
                    f0,f1,f2=hll(b0,-b1,b2,b0,b1,b2,c,contact)
                elif i==nr and f0<0.:
                    f0,f1,f2=hll(a0,a1,a2,a0,-a1,a2,c,contact)
                if (i==0 and f0>1e-13) or (i==nr and f0<-1e-13):
                    raise ValueError("fluxo entrando na fronteira diodo")
            Fx[0,i,j]=rf[i]*f0; Fx[1,i,j]=rf[i]*f1; Fx[2,i,j]=rf[i]**2*f2
    for i in range(nr):
        for j in range(np_):
            jp=(j+1)%np_; jm=(j-1)%np_; jpp=(j+2)%np_
            a0,b0=reconstruct_azimuth(q,0,i,j,jp,jm,jpp)
            a1,b1=reconstruct_azimuth(q,1,i,j,jp,jm,jpp)
            a2,b2=reconstruct_azimuth(q,2,i,j,jp,jm,jpp)
            if a0<=0 or b0<=0:
                a0=q[0,i,j]; b0=q[0,i,jp]
            f0,f1,f2=hll(a0,a2,a1,b0,b2,b1,c,contact)
            Fy[0,i,j]=f0; Fy[1,i,j]=f2; Fy[2,i,j]=r[i]*f1
    L=np.empty_like(U); torque=0.
    omega=1/1.2; ramp=2*np.pi/omega
    amp=am*np.sin(.5*np.pi*min(t/ramp,1.))**2
    for i in range(nr):
        ri=r[i]; volume=.5*(rf[i+1]**2-rf[i]**2)*dp
        for j in range(np_):
            jm=(j-1)%np_
            for k in range(3):
                L[k,i,j]=-(Fx[k,i+1,j]-Fx[k,i,j])*dp/volume-(Fy[k,i,j]-Fy[k,i,jm])*dr/volume
            if mode==0:
                gr=-1/ri**2; tq=0.
            else:
                phase=2*(phi[j]-omega*t); ur=ri**2
                gr=-ri/(ur+.05**2)+amp*8*ri*(1-ur)/(1+ur)**3*np.cos(phase)
                tq=-2*amp*4*ur/(1+ur)**2*np.sin(phase)
            rho=q[0,i,j]; v=q[2,i,j]
            L[1,i,j]+=rho*((v*v+c*c)/ri+gr)
            L[2,i,j]+=rho*tq
            if i<cut: torque+=rho*tq*volume
    # Signed outward fluxes from the inner annulus through both radial boundaries.
    # Inner boundary terms separate, outer radial face at the selected cut.
    m_out=np.sum(Fx[0,cut,:])*dp; j_out=np.sum(Fx[2,cut,:])*dp
    m_in=-np.sum(Fx[0,0,:])*dp; j_in=-np.sum(Fx[2,0,:])*dp
    return L,np.array([m_out,j_out,m_in,j_in,torque])

@njit(cache=True)
def fix(U,vol,floor,cut,weight):
    add=0.
    for i in range(U.shape[1]):
        for j in range(U.shape[2]):
            if U[0,i,j]<floor:
                if i<cut: add+=weight*(floor-U[0,i,j])*vol[i]
                U[0,i,j]=floor
    return add

@njit(cache=True)
def evolve(U,r,rf,phi,vol,c,floor,am,mode,reflect,cut,t0,tend,cfl,contact=False,diode=False):
    dr=rf[1]-rf[0]; dp=2*np.pi/len(phi); t=t0; steps=0
    budget=np.zeros(8)
    while t<tend-1e-13:
        q=primitive(U,r,floor); dt=tend-t
        for i in range(len(r)):
            for j in range(len(phi)):
                dt=min(dt,cfl*dr/(abs(q[1,i,j])+c),cfl*r[i]*dp/(abs(q[2,i,j])+c))
        if not np.isfinite(dt) or dt<1e-10: raise ValueError("passo temporal inválido")
        l0,f0=rhs(U,r,rf,phi,dr,dp,c,floor,t,am,mode,reflect,cut,contact,diode)
        U1=U+dt*l0; budget[7]+=fix(U1,vol,floor,cut,.5)
        l1,f1=rhs(U1,r,rf,phi,dr,dp,c,floor,t+dt,am,mode,reflect,cut,contact,diode)
        U=.5*U+.5*(U1+dt*l1); budget[7]+=fix(U,vol,floor,cut,1.)
        budget[:5]+=.5*dt*(f0+f1)
        if mode==1:
            f=1-np.exp(-dt/.05)
            for i in range(len(r)):
                if r[i]<.06:
                    for j in range(len(phi)):
                        dm=max(f*(U[0,i,j]-10*floor),0.)
                        frac=dm/U[0,i,j]
                        if i<cut:
                            budget[5]+=dm*vol[i]; budget[6]+=frac*U[2,i,j]*vol[i]
                        for k in range(3): U[k,i,j]*=1-frac
        t+=dt; steps+=1
    return U,budget,steps

def grid(nr,np_,rmin,rmax):
    rf=np.linspace(rmin,rmax,nr+1); r=(rf[:-1]+rf[1:])/2
    phi=(np.arange(np_)+.5)*2*np.pi/np_
    vol=.5*(rf[1:]**2-rf[:-1]**2)*2*np.pi/np_
    return r,rf,phi,vol

def totals(U,vol,cut):
    return np.array([np.sum(U[k,:cut]*vol[:cut,None]) for k in (0,2)])
