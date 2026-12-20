"""D1: contabilidade por faces do próprio solucionador, sem alterar seus fluxos."""
import argparse, json, time
from pathlib import Path
import numpy as np
import bar_inflow as B
ROOT=Path(__file__).resolve().parent.parent
R0=.3

class Ledger:
    def __init__(self,s,mask):
        self.s=s; self.mask=mask; self.cells=np.where(mask)
        # Faces entre células (i,j) e (i+1,j)/(i,j+1); máscara zero nos fantasmas.
        m=mask.astype(float)
        sx=m[:-1,:]-m[1:,:]; sy=m[:,:-1]-m[:,1:]
        wx=.5*(m[:-1,:]+m[1:,:]); wy=.5*(m[:,:-1]+m[:,1:])
        self.ix=np.where(sx); self.iy=np.where(sy)
        self.wx=np.where(wx); self.wy=np.where(wy)
        self.sx=sx[self.ix]*s.dy; self.sy=sy[self.iy]*s.dx
        self.Xx=(s.X[:-1,:][self.ix]+s.X[1:,:][self.ix])*.5
        self.Yx=s.Y[:-1,:][self.ix]
        self.Xy=s.X[:,:-1][self.iy]
        self.Yy=(s.Y[:,:-1][self.iy]+s.Y[:,1:][self.iy])*.5
        self.Wx=wx[self.wx]*s.dx*s.dy; self.Wy=wy[self.wy]*s.dx*s.dy
        self.x=s.X[self.cells]; self.y=s.Y[self.cells]; self.dA=s.dx*s.dy
        self.stages=[]; self.integral=np.zeros(4); self.floor=0.
    def measure(self,Fx,Fy,rho,gx,gy):
        fx=Fx[:,self.ix[0],self.ix[1]]; fy=Fy[:,self.iy[0],self.iy[1]]
        mout=np.sum(self.sx*fx[0])+np.sum(self.sy*fy[0])
        jout=np.sum(self.sx*(self.Xx*fx[2]-self.Yx*fx[1]))+np.sum(self.sy*(self.Xy*fy[2]-self.Yy*fy[1]))
        dr=np.sum(self.Wx*Fx[2][self.wx])-np.sum(self.Wy*Fy[1][self.wy])
        grav=0. if gx is None else np.sum(rho[self.cells]*(self.x*gy[self.cells]-self.y*gx[self.cells]))*self.dA
        self.stages.append(np.array([mout,jout,dr,grav]))
    def integrate(self,dt):
        assert len(self.stages)==2
        self.integral+=.5*dt*(self.stages[0]+self.stages[1])
        self.stages.clear()
    def totals(self,U):
        return np.array([np.sum(U[0][self.cells]),np.sum(self.x*U[2][self.cells]-self.y*U[1][self.cells])])*self.dA

class AuditedHydro(B.Hydro2D):
    def _fix(self,U,weight=1.):
        if hasattr(self,"ledger"):
            self.ledger.floor+=weight*np.sum(np.maximum(self.rho_floor-U[0][self.ledger.cells],0.))*self.dx*self.dy
        super()._fix(U,weight)
    def step(self,*args,**kwargs):
        dt=super().step(*args,**kwargs)
        self.ledger.integrate(dt)
        return dt

def fixture(n,cls=B.Hydro2D,a=.04):
    s=cls(n,n,(-2,2),(-2,2),isothermal=True,cs2=B.CS**2,bc="outflow",cfl=.4,rho_floor=1e-6)
    R=np.hypot(s.X,s.Y); sig=np.exp(-(R/1.6)**8)+1e-3
    vc=B.V0*R/np.sqrt(R**2+B.RC**2)
    dlnS=-8*(R/1.6)**8*np.exp(-(R/1.6)**8)/sig
    v=np.sqrt(np.maximum(vc**2+B.CS**2*dlnS,0))
    phi=np.arctan2(s.Y,s.X)
    s.set_primitive(sig,-v*np.sin(phi),v*np.cos(phi),sig*B.CS**2)
    s.gravity=B.make_gravity(a)
    state=dict(M_acc=0.,J_acc=0.)
    s.source=B.make_sink(state)
    if isinstance(s,AuditedHydro):
        s.ledger=Ledger(s,R<R0)
        s.flux_observer=s.ledger.measure
    return s,state

def tests():
    s,_=fixture(24,AuditedHydro)
    rng=np.random.default_rng(152); Fx=rng.normal(size=s.U.shape); Fy=rng.normal(size=s.U.shape)
    D=np.zeros_like(s.U)
    D[:,1:,1:]=-(Fx[:,1:,1:]-Fx[:,:-1,1:])/s.dx-(Fy[:,1:,1:]-Fy[:,1:,:-1])/s.dy
    s.ledger.measure(Fx,Fy,s.U[0],None,None)
    m,j=s.ledger.totals(D); mf,jf,dr,g=s.ledger.stages.pop()
    np.testing.assert_allclose([m,j],[-mf,-jf+dr],rtol=1e-12,atol=1e-12)
    a,_=fixture(32,AuditedHydro); b,_=fixture(32)
    for _ in range(15):
        dt=b.timestep(); a.step(dt); b.step(dt)
    np.testing.assert_array_equal(a.U,b.U)
    print("TESTES: identidade de fluxos artificiais e trajetória idêntica ao legado (15 passos).",flush=True)

def run(n,a=.04,end_periods=2.5,max_seconds=None):
    s,state=fixture(n,AuditedHydro,a)
    assert B.R_SINK<R0
    t0=time.monotonic(); steps=0; records=[]; last_progress=-1
    sl=s.interior; x=s.X[sl]; y=s.Y[sl]; r=np.hypot(x,y)
    ring=np.abs(r-R0)<.03
    def sample():
        rho,u,v,p=s.primitive()
        vr=(x*u[sl]+y*v[sl])/np.maximum(r,1e-12)
        j=x*v[sl]-y*u[sl]
        m=s.ledger.totals(s.U)
        return [s.t,*m,state["M_acc"],state["J_acc"],*s.ledger.integral,s.ledger.floor,
                np.sum((rho[sl]*vr)[ring])*s.dx*s.dy/.06,
                np.sum((rho[sl]*vr*j)[ring])*s.dx*s.dy/.06]
    # Exactly land on samples, including window start/end. Legacy callback instead sampled
    # near requested times; monitor this small timestep difference in comparisons.
    start=1.5*B.T_RAMP if end_periods>=2.5 else .6*end_periods*B.T_RAMP
    finish=end_periods*B.T_RAMP
    targets=np.r_[np.linspace(0,start,max(2,int(start/.02)+1)),
                  np.linspace(start,finish,max(2,int((finish-start)/.02)+1))[1:]]
    for target in targets:
        while s.t<target-1e-13:
            s.step(t_max=target); steps+=1
            if max_seconds and time.monotonic()-t0>max_seconds:
                print(f"STOP {n} a={a}: tempo limite, t={s.t:.4f}, {steps} passos",flush=True)
                return {"n":n,"a_m":a,"complete":False,"t_reached":s.t,"elapsed_seconds":time.monotonic()-t0,"steps":steps}
        frac=int(10*s.t/finish)
        if frac>last_progress:
            print(f"n={n} a={a} progresso {frac*10}% t={s.t:.3f} elapsed={time.monotonic()-t0:.1f}s",flush=True)
            last_progress=frac
        if s.t>=start-1e-10:
            records.append(sample())
    r=np.asarray(records); delta=r[-1]-r[0]
    # cols: t,M,J,Msink,Jsink,fluxM,fluxJ,D,grav,floor,ringM,ringJ
    _,dM,dJ,ms,js,mf,jf,D,g,floor,_,_=delta
    ringM=np.trapezoid(r[:,10],r[:,0]); ringJ=np.trapezoid(r[:,11],r[:,0])
    merr=dM+ms+mf-floor; jerr=dJ+js+jf-D-g
    mass_scale=max(abs(r[0,1]),abs(ms)+abs(mf),1e-30); jscale=max(abs(r[0,2]),abs(js)+abs(jf)+abs(g)+abs(D),1e-30)
    assert abs(merr)/mass_scale<1e-9 and abs(jerr)/jscale<1e-9,(merr,jerr)
    out=dict(n=n,a_m=a,complete=True,end_periods=end_periods,steps=steps,elapsed_seconds=time.monotonic()-t0,
             window=float(delta[0]),initial_mass=float(r[0,1]),initial_J=float(r[0,2]),delta_M=float(dM),
             delta_J=float(dJ),sink_M=float(ms),sink_J=float(js),face_M=float(mf),face_J=float(jf),
             ring_M=float(ringM),ring_J=float(ringJ),discrete_torque=float(D),gravity_torque=float(g),floor_M=float(floor),
             exact_mass_closure_rel=float(merr/mass_scale),exact_J_closure_rel=float(jerr/jscale),
             apparent_ring_J_residual=float(dJ+js+ringJ-g),ring_J_measurement_error=float(ringJ-jf),
             D_over_initial_J=float(D/r[0,2]),D_over_abs_gravity=float(abs(D/g)) if a and abs(g)>1e-15 else None,
             apparent_ring_over_abs_gravity=float(abs((dJ+js+ringJ-g)/g)) if a and abs(g)>1e-15 else None,
             sink_M_rate=float(ms/delta[0]))
    print(json.dumps(out),flush=True)
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("--n",type=int,required=True); p.add_argument("--a",type=float,default=.04)
    p.add_argument("--periods",type=float,default=2.5); p.add_argument("--max-seconds",type=float,default=None)
    p.add_argument("--output",required=True); args=p.parse_args()
    tests()
    out=run(args.n,args.a,args.periods,args.max_seconds)
    Path(args.output).write_text(json.dumps(out,indent=2))
