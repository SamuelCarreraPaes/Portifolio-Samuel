"""D3: testes independentes, sem usar resultados da barra como referência."""
import argparse, json, math, time
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from numba import njit
import polar_hydro as P

@njit(cache=True)
def rhs1(U,dx,c,contact):
    n=U.shape[1]; q=U.copy()
    for j in range(n):
        q[1,j]/=q[0,j]; q[2,j]/=q[0,j]
    F=np.empty_like(U)
    for j in range(n):
        jp=(j+1)%n; jm=(j-1)%n; jpp=(j+2)%n
        a=np.empty(3); b=np.empty(3)
        for k in range(3):
            ql=q[k,j]; qr=q[k,jp]
            a[k]=ql+.5*P.mc(ql-q[k,jm],qr-ql)
            b[k]=qr-.5*P.mc(qr-ql,q[k,jpp]-qr)
        if a[0]<=0 or b[0]<=0:
            a[0]=q[0,j]; b[0]=q[0,jp]
        fm,fn,ft=P.hll(a[0],a[1],a[2],b[0],b[1],b[2],c,contact)
        F[0,j]=fm; F[1,j]=fn; F[2,j]=ft
    L=np.empty_like(U)
    for j in range(n):
        for k in range(3): L[k,j]=-(F[k,j]-F[k,(j-1)%n])/dx
    return L

@njit(cache=True)
def integrate(U,r,rf,phi,c,T,cfl,contact,ring):
    dx=2*np.pi/len(phi); t=0.; steps=0; minrho=np.min(U[0])
    while t<T-1e-13:
        # ring state (rho, radial momentum, J=r*rho*u_phi)
        maxspeed=np.max(np.abs(U[2 if ring else 1]/U[0]))+c
        dt=min(T-t,cfl*dx/maxspeed)
        if dt<1e-12 or not np.isfinite(dt): raise ValueError("bad dt")
        if ring:
            l,_=P.rhs(U.reshape((3,1,len(phi))),r,rf,phi,rf[1]-rf[0],dx,c,1e-14,t,0.,0,True,1,contact,False)
            L=l.reshape((3,len(phi))); L[1,:]=0.
        else: L=rhs1(U,dx,c,contact)
        V=U+dt*L
        minrho=min(minrho,np.min(V[0]))
        if minrho<=0 or not np.isfinite(V).all(): raise ValueError("nonpositive stage 1")
        if ring:
            l,_=P.rhs(V.reshape((3,1,len(phi))),r,rf,phi,rf[1]-rf[0],dx,c,1e-14,t+dt,0.,0,True,1,contact,False)
            L=l.reshape((3,len(phi))); L[1,:]=0.
        else: L=rhs1(V,dx,c,contact)
        U=.5*(U+V+dt*L)
        minrho=min(minrho,np.min(U[0]))
        if minrho<=0 or not np.isfinite(U).all(): raise ValueError("nonpositive stage 2")
        t+=dt; steps+=1
    return U,steps,minrho

def centers(n): return (np.arange(n)+.5)*2*np.pi/n

def average(n,fun,sub=128):
    x=centers(n)[:,None]+(np.arange(sub)+.5-sub/2)*(2*np.pi/n/sub)
    rho,u,v=fun(x)
    return np.array([np.mean(rho,axis=1),np.mean(rho*u,axis=1),np.mean(rho*v,axis=1)])

def contact_exact(x,t,speed,sharp):
    x=(x-speed*t)%(2*np.pi)
    return np.ones_like(x),np.full_like(x,speed),.3*np.where(x<np.pi,1.,-1.) if sharp else .3*np.sin(x)

def simple(x,t,A=.05,c=1.):
    # Solve x0 + (u0(x0)+c)t = x. Strict monotonic up to A*t < 1.
    z=x-c*t
    for _ in range(10): z-=(z+(A*np.sin(z)+c)*t-x)/(1+A*t*np.cos(z))
    assert np.max(abs(z+(A*np.sin(z)+c)*t-x))<1e-12
    u=A*np.sin(z); return np.exp(u/c),u,np.zeros_like(x)

def star(left,right,c=1.):
    rl,ul=left; rr,ur=right
    def wave(r,r0): return c*((r-r0)/np.sqrt(r*r0) if r>r0 else np.log(r/r0))
    f=lambda r: wave(r,rl)+wave(r,rr)+ur-ul
    lo=min(rl,rr)*1e-10; hi=max(rl,rr)
    while f(hi)<0: hi*=2
    rs=brentq(f,lo,hi,xtol=1e-14); us=ul-wave(rs,rl)
    assert abs(us-(ur+wave(rs,rr)))<1e-10
    speeds=[]
    for r,u,side in [(rl,ul,-1),(rr,ur,1)]:
        if rs>r*(1+1e-12):
            S=(rs*us-r*u)/(rs-r)
            assert abs(S*(rs*us-r*u)-(rs*(us**2+c*c)-r*(u*u+c*c)))<1e-9
            speeds.append(S)
        else:
            speeds.extend([u+side*c,us+side*c])
    return rs,us,speeds

def riemann(xi,left,right,c=1.):
    rl,ul=left; rr,ur=right; rs,us,_=star(left,right,c)
    rho=np.full_like(xi,rs); u=np.full_like(xi,us)
    if rs>rl*(1+1e-12):
        S=(rs*us-rl*ul)/(rs-rl); m=xi<S; rho[m]=rl;u[m]=ul
    else:
        m=xi<ul-c; rho[m]=rl;u[m]=ul
        m=(xi>=ul-c)&(xi<us-c); u[m]=xi[m]+c;rho[m]=rl*np.exp((ul-u[m])/c)
    if rs>rr*(1+1e-12):
        S=(rs*us-rr*ur)/(rs-rr);m=xi>S;rho[m]=rr;u[m]=ur
    else:
        m=xi>ur+c;rho[m]=rr;u[m]=ur
        m=(xi<=ur+c)&(xi>us+c);u[m]=xi[m]-c;rho[m]=rr*np.exp((u[m]-ur)/c)
    return rho,u,np.zeros_like(xi)

def tube(x,t,left,right):
    x=x%(2*np.pi)
    if not t:
        m=x<np.pi
        return np.where(m,left[0],right[0]),np.where(m,left[1],right[1]),np.zeros_like(x)
    r1,u1,v1=riemann((x-np.pi)/t,left,right)
    # second interface at periodic seam, with left and right swapped
    dx=np.where(x<np.pi,x,x-2*np.pi)
    r2,u2,v2=riemann(dx/t,right,left)
    m=abs(x-np.pi)<np.pi/2
    return np.where(m,r1,r2),np.where(m,u1,u2),np.zeros_like(x)

def run(n,fun,T,cfl,contact,ring,scales,kind):
    x=centers(n); r=np.array([1.]); rf=np.array([.95,1.05])
    init=average(n,lambda x:fun(x,0.)); exact=average(n,lambda x:fun(x,T),512)
    if ring: init=init[[0,2,1]]; exact=exact[[0,2,1]]
    t0=time.monotonic(); U,steps,minrho=integrate(init.copy(),r,rf,x,1.,T,cfl,contact,ring)
    if ring: U=U[[0,2,1]]; init=init[[0,2,1]]; exact=exact[[0,2,1]]
    scale=np.maximum(np.mean(abs(init),axis=1),1.)
    closure=(np.mean(U,axis=1)-np.mean(init,axis=1))/scale
    prim=U.copy();prim[1:]/=prim[0]; target=exact.copy();target[1:]/=target[0]
    err=np.mean(abs(prim-target),axis=1)/np.array(scales)
    assert np.max(abs(closure))<1e-10
    res={"case":kind,"n":n,"contact":contact,"ring":ring,"cfl":cfl,"steps":steps,
         "elapsed":time.monotonic()-t0,"min_density":float(minrho),"l1":err.tolist(),
         "closure":closure.tolist(),"vt_min":float(np.min(prim[2])),"vt_max":float(np.max(prim[2])),
         "rho_uniform_max":float(np.max(abs(prim[0]-1.))),"u_initial_maxdiff":float(np.max(abs(prim[1]-init[1]/init[0])))}
    print(json.dumps(res),flush=True)
    return res,prim

def disk(nr,nphi,cfl):
    r,rf,phi,vol=P.grid(nr,nphi,.2,2.); R=r[:,None]; c=.08
    U0=np.zeros((3,nr,nphi)); U0[0]=R**-1; U0[2]=U0[0]*R*np.sqrt(1/R-c*c)
    t0=time.monotonic()
    U,b,steps=P.evolve(U0,r,rf,phi,vol,c,1e-6,0.,0,True,nr,0.,2*np.pi,cfl,True,True)
    q=P.primitive(U,r,1e-6); q0=P.primitive(U0,r,1e-6)
    tot=P.totals(U,vol,nr); init=P.totals(U0,vol,nr); closure=(tot-init)/init
    assert np.isfinite(U).all() and np.min(U[0])>0
    res={"nr":nr,"nphi":nphi,"cfl":cfl,"steps":steps,"elapsed":time.monotonic()-t0,
        "radial_Mach_rms":float(np.sqrt(np.mean(q[1]**2))/c),
        "vphi_rms_rel":float(np.sqrt(np.mean((q[2]/q0[2]-1)**2))),
        "rho_rms_rel":float(np.sqrt(np.mean((q[0]/q0[0]-1)**2))),
        "closure":closure.tolist(),"floor_mass":float(b[7]),"min_density":float(np.min(U[0]))}
    print(json.dumps(res),flush=True); return res,q

def decreasing(arr,k): return all(b[k]<=a[k]+1e-12 for a,b in zip(arr,arr[1:]))
def order(a,b): return math.log(a/b,2) if a>0 and b>0 else 0.
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--suite",choices=["flux","disk"],required=True)
    args=p.parse_args()
    res={"suite":args.suite,"runs":[],"gates":{}}
    def save(): Path(args.output).write_text(json.dumps(res,indent=2))
    if args.suite=="flux":
        for speed in (.4,-.4):
            for sharp in (False,True):
                case=f"contact_{speed}_{'sharp' if sharp else 'smooth'}"; fun=lambda x,t:contact_exact(x,t,speed,sharp)
                for contact in (False,True):
                    a=[]
                    for n in (64,128,256):
                        z,_=run(n,fun,2.,.35,contact,False,(1.,1.,.3),case);res["runs"].append(z);a.append(z);save()
                    e=[x["l1"][2] for x in a]; g=e[-1]<(.1 if sharp else .03) and e[0]>e[1]>e[2] and (sharp or order(e[1],e[2])>1.3)
                    g=g and all(x["rho_uniform_max"]<1e-12 and x["u_initial_maxdiff"]<1e-12 and (not sharp or x["vt_min"]>=-.3-1e-12 and x["vt_max"]<=.3+1e-12) for x in a)
                    res["gates"][f"{case}_{contact}"]={"pass":bool(g),"order":order(e[1],e[2])};save()
        a=[]
        for n in (64,128,256):
            z,_=run(n,simple,1.2,.35,True,True,(.05,.05,1.),"simple");res["runs"].append(z);a.append(z);save()
        e=np.array([x["l1"][:2] for x in a])
        res["gates"]["simple"]={"pass":bool(np.all(e[-1]<.03) and np.all(np.log2(e[1]/e[2])>1.3)),"orders":np.log2(e[1]/e[2]).tolist()};save()
        for case,left,right,T in [("tube",(1.,0.),(.125,0.),.35),("strong",(1.,0.),(.001,0.),.18),("collision",(1.,2.),(1.,-2.),.35),("expansion",(1.,-1.),(1.,1.),.35)]:
            _,_,w=star(left,right);_,_,w2=star(right,left); assert T*max(map(abs,w+w2))<np.pi/2,(case,w,w2)
            fun=lambda x,t:tube(x,t,left,right);scales=((left[0]+right[0])/2,1.,1.);a=[]
            for n in (64,128,256):
                z,U=run(n,fun,T,.35,True,True,scales,case);res["runs"].append(z);a.append(z);save()
            z,V=run(256,fun,T,.2,True,True,scales,case);res["runs"].append(z);save()
            e=np.array([x["l1"][:2] for x in a]); sens=np.mean(abs(U-V),axis=1)/np.array(scales)
            res["gates"][case]={"pass":bool(np.all(e[-1]<(.04 if case=="tube" else .1)) and np.all(e[0]>e[-1]) and np.all(sens[:2]<.03)),"cfl_sensitivity":sens.tolist(),"star":list(star(left,right)[:2])};save()
        res["pass"]=all(v["pass"] for k,v in res["gates"].items() if not k.endswith("_False"))
    else:
        states=[]
        for nr,nphi,cfl in ((48,64,.35),(96,128,.35),(96,128,.2)):
            z,q=disk(nr,nphi,cfl);res["runs"].append(z);states.append(q);save()
        a,b,c=res["runs"];keys=["radial_Mach_rms","vphi_rms_rel","rho_rms_rel"];limits=[.1,.02,.05]
        sens=[float(np.sqrt(np.mean(((states[1][0]-states[2][0])/states[1][0])**2))),float(np.sqrt(np.mean((states[1][1]-states[2][1])**2))/.08),float(np.sqrt(np.mean(((states[1][2]-states[2][2])/states[1][2])**2)))]
        res["gates"]["equilibrium"]={"pass":all(x[k]<v for x in (a,b,c) for k,v in zip(keys,limits)) and all(b[k]<=a[k]+1e-12 for k in keys)}
        res["gates"]["conservation"]={"pass":all(max(map(abs,x["closure"]))<1e-9 and x["floor_mass"]==0. for x in (a,b,c))}
        res["gates"]["cfl"]={"pass":all(x<y for x,y in zip(sens,[.02,.05,.02])),"sensitivity":sens}
        res["pass"]=all(x["pass"] for x in res["gates"].values())
    save(); print("GATES",json.dumps(res["gates"]), "PASS",res["pass"],flush=True)
if __name__=="__main__": main()
