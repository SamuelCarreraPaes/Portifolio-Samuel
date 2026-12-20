"""Testa o protótipo D2a e D2b; não promove o solver sem gates."""
import argparse,json,time
from pathlib import Path
import numpy as np
import polar_hydro as P
RAMP=2*np.pi*1.2
def run(nr,nphi,mode,am,periods,contact=False,diode=False):
    t0=time.monotonic(); r,rf,phi,vol=P.grid(nr,nphi,.2 if mode==0 else .04,2.)
    U=np.zeros((3,nr,nphi)); R=r[:,None]; c=.08
    if mode==0:
        U[0]=1.; U[2]=np.sqrt(R)
    else:
        s=np.exp(-(R/1.6)**8)+1e-3
        dln=-8*(R/1.6)**8*np.exp(-(R/1.6)**8)/s
        v=np.sqrt(np.maximum(R**2/(R**2+.05**2)+c*c*dln,0))
        U[0]=s; U[2]=s*R*v
    cut=nr if mode==0 else int(np.argmin(abs(rf-.3)))
    start=0. if mode==0 else (1.5*RAMP if periods==2.5 else .6*periods*RAMP)
    finish=2*np.pi if mode==0 else periods*RAMP
    steps=0
    if start:
        U,_,steps=P.evolve(U,r,rf,phi,vol,c,1e-6,am,mode,False,cut,0.,start,.35,contact,diode)
        print(f"Polar {nr}x{nphi} a={am} início janela t={start:.3f}, elapsed={time.monotonic()-t0:.1f}s",flush=True)
    init=P.totals(U,vol,cut)
    U,b,n=P.evolve(U,r,rf,phi,vol,c,1e-6,am,mode,mode==0,cut,start,finish,.35,contact,diode); steps+=n
    assert np.isfinite(U).all() and np.all(U[0]>0)
    d=P.totals(U,vol,cut)-init
    me=(d[0]+b[0]+b[2]+b[5]-b[7])/init[0]
    je=(d[1]+b[1]+b[3]+b[6]-b[4])/init[1]
    q=P.primitive(U,r,1e-6)
    res={"nr":nr,"nphi":nphi,"mode":"kepler" if mode==0 else "bar","a_m":am,"periods":periods,
         "contact_upwind":contact,"diode":diode,"steps":steps,"elapsed_seconds":time.monotonic()-t0,"r_cut":float(rf[cut]),"window":finish-start,
         "mass_closure_rel":float(me),"J_closure_rel":float(je),"outer_M":float(b[0]),"outer_J":float(b[1]),
         "inner_M":float(b[2]),"inner_J":float(b[3]),"gravity_torque":float(b[4]),"sink_M":float(b[5]),
         "sink_J":float(b[6]),"floor_M":float(b[7]),"delta_M":float(d[0]),"delta_J":float(d[1])}
    if mode==0:
        res["radial_rms_Mach"]=float(np.sqrt(np.mean(q[1]**2))/c)
        res["azimuth_velocity_rms_rel"]=float(np.sqrt(np.mean((q[2]*np.sqrt(R)-1)**2)))
        res["density_rms_rel"]=float(np.sqrt(np.mean((q[0]-1)**2)))
    assert abs(me)<1e-9 and abs(je)<1e-9,res
    print(json.dumps(res),flush=True)
    return res
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--pilot-periods",type=float,default=.5)
    p.add_argument("--contact",action="store_true"); p.add_argument("--diode",action="store_true")
    args=p.parse_args()
    shear_hll=P.hll(1.,0.,.5,1.,0.,1.5,.08,False)
    shear_contact=P.hll(1.,0.,.5,1.,0.,1.5,.08,True)
    assert abs(shear_hll[0])<1e-14 and abs(shear_hll[2]+.04)<1e-14
    assert abs(shear_contact[0])<1e-14 and abs(shear_contact[2])<1e-14
    for u in (-.04,.04,-.2,.2):
        assert np.allclose(P.hll(1.,u,.5,1.,u,.5,.08,True),[u,u*u+.08**2,u*.5],rtol=1e-13,atol=1e-14)
    out={"kepler":[],"bar":[],"contact_upwind":args.contact,"diode":args.diode,"shear_test":{"hll":list(shear_hll),"contact":list(shear_contact)},"uniform_flux_test":True}
    def save(): Path(args.output).write_text(json.dumps(out,indent=2))
    for nr,np_ in ((48,64),(96,128)):
        out["kepler"].append(run(nr,np_,0,0.,1.,args.contact,args.diode)); save()
    a,b=out["kepler"]
    gate=all(x["radial_rms_Mach"]<.1 and x["azimuth_velocity_rms_rel"]<.02 for x in (a,b)) and all(b[k]<=a[k]+1e-12 for k in ("radial_rms_Mach","azimuth_velocity_rms_rel"))
    out["kepler_gate"]=bool(gate); save()
    print("Kepler gate:",gate,flush=True)
    if gate:
        # Short pilot explicitly separated from full-late Cartesian runs.
        for am in (0.,.04):
            for nr,np_ in ((64,96),(96,128)):
                out["bar"].append(run(nr,np_,1,am,args.pilot_periods,args.contact,args.diode)); save()
