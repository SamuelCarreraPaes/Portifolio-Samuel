"""Analytic isolated angular diffusion, conservation and inviscid regression."""
import argparse,json,math,time
from pathlib import Path
import numpy as np
from scipy.special import jn_zeros,jv
from numba import njit
import polar_hydro as P
import polar_viscosity as V
from perf_regression import fixture

@njit(cache=True)
def pure(U,r,rf,vol,nu,T,factor):
    dr=rf[1]-rf[0];dp=2*np.pi;rate=V.diagonal_bound(r,rf,dr,nu)
    t=0.;steps=0;max_increase=0.;energy0=0.;diss=0.
    for i in range(len(r)):energy0+=.5*U[2,i,0]**2/(U[0,i,0]*r[i]**2)*vol[i]
    E=energy0
    while t<T-1e-13:
        dt=min(T-t,factor/rate)
        L,j,d=V.viscous_rhs(U,r,rf,dr,dp,nu,1e-12,len(r));W=U.copy();W[2]+=dt*L
        L2,j2,d2=V.viscous_rhs(W,r,rf,dr,dp,nu,1e-12,len(r))
        U[2]=.5*(U[2]+W[2]+dt*L2)
        diss+=.5*dt*(d+d2)
        Enew=0.
        for i in range(len(r)):Enew+=.5*U[2,i,0]**2/(U[0,i,0]*r[i]**2)*vol[i]
        max_increase=max(max_increase,(Enew-E)/energy0);E=Enew;t+=dt;steps+=1
    return U,steps,energy0,E,max_increase,diss

def run(n,factor):
    a,b=jn_zeros(2,2);r,rf,phi,vol=P.grid(n,1,a/b,1.);nu=np.full(n+1,.01)
    U=np.zeros((3,n,1));U[0]=1.;Omega=jv(1,b*r)/r
    U[2,:,0]=r*r*Omega;init=P.totals(U,vol,n)
    z,steps,E0,E1,inc,diss=pure(U.copy(),r,rf,vol,nu,1.,factor)
    ref=Omega*np.exp(-.01*b*b)
    err=np.mean(abs(z[2,:,0]/r**2-ref))/np.mean(abs(ref))
    closure=(P.totals(z,vol,n)-init)/np.array([init[0],np.sum(abs(U[2,:,0])*vol)])
    assert max(abs(closure))<1e-11 and inc<1e-12 and E1<E0 and diss>=0
    out={"n":n,"factor":factor,"steps":steps,"relative_l1":float(err),"J_closure_abs_scale":float(closure[1]),
         "energy_initial":E0,"energy_final":E1,"max_relative_energy_increase":inc,"integrated_dissipation":diss}
    print(json.dumps(out),flush=True);return out,z[2,:,0]/r**2

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args()
    r,rf,phi,vol=P.grid(24,8,.04,2.);U=np.zeros((3,24,8));U[0]=1.
    U[2]=r[:,None]**2*.3;nu=np.full(25,.01);dr=rf[1]-rf[0];dp=2*np.pi/8
    L,J,D=V.viscous_rhs(U,r,rf,dr,dp,nu,1e-12,12)
    assert np.max(abs(L))<1e-12 and abs(J)<1e-12 and D<1e-12
    U[2]=r[:,None]**(-.5)*r[:,None]
    L,J,D=V.viscous_rhs(U,r,rf,dr,dp,nu,1e-12,12)
    assert J>0 and D>0 and abs(np.sum(L*vol[:,None]))<1e-12
    regression=[]
    for n,p in ((24,32),(64,96)):
        U,r,rf,phi,vol=fixture(n,p)
        for mode,reflect in ((0,True),(1,False)):
            args=(r,rf,phi,vol,.08,1e-6,.04,mode,reflect,n//4,0.,.05,.35)
            A,B,s=P.evolve(U.copy(),*args,True,True)
            C,F,t=V.evolve(U.copy(),*args,0.)
            eq=np.array_equal(A,C) and np.array_equal(B,F[:8]) and s==t and np.all(F[8:]==0)
            regression.append({"n":n,"p":p,"mode":mode,"bitwise_equal":bool(eq),"steps":s});assert eq
    rows=[];states=[]
    for n,f in ((32,.4),(64,.4),(128,.4),(128,.2)):
        z,U=run(n,f);rows.append(z);states.append(U)
    order=math.log(rows[1]["relative_l1"]/rows[2]["relative_l1"],2)
    sens=float(np.mean(abs(states[2]-states[3]))/np.mean(abs(states[3])))
    gates={"solid_rotation":True,"outward_shear_flux":True,"inviscid_bitwise":True,
           "analytic_diffusion":bool(order>1.7 and rows[2]["relative_l1"]<1e-3 and rows[0]["relative_l1"]>rows[1]["relative_l1"]>rows[2]["relative_l1"]),
           "cfl_sensitivity":sens<1e-3,"conservation_and_dissipation":True}
    out={"runs":rows,"regression":regression,"order":order,"cfl_sensitivity":sens,"gates":gates,"pass":all(gates.values())}
    Path(a.output).write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
    assert out["pass"]
if __name__=="__main__":main()
