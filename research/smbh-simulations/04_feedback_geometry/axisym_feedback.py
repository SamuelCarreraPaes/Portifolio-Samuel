"""E2: 2x2 axisymmetric geometric/energy-injection experiment."""
import argparse,json,time,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"02_hydro"))
import axisym_hydro as A
G=5/3;PHEMI=.125;MDOT=.01;V=5.;TON=.4;TEND=1.2
MODES=("control","iso_thermal","iso_kinetic","jet_thermal","jet_kinetic")

def source(mode,r,z,phi,vol):
    R=r[:,None];Z=z[None,:];S=np.hypot(R,Z);src=np.zeros((4,*S.shape))
    if mode=="control":return src,0.,0.,0.,0.
    mask=(S<.05) if mode.startswith("iso") else ((R<.025)&(Z<.05))
    volume=float(np.sum(vol[mask]));src[0,mask]=MDOT/volume
    if mode.endswith("kinetic"):
        if mode.startswith("iso"):
            src[1,mask]=src[0,mask]*V*np.broadcast_to(R,S.shape)[mask]/S[mask]
            src[2,mask]=src[0,mask]*V*np.broadcast_to(Z,S.shape)[mask]/S[mask]
        else:src[2,mask]=src[0,mask]*V
    src[3,mask]=PHEMI/volume+src[0,mask]*phi[mask]
    Ephi=float(np.sum(src[0]*phi*vol)*TON)
    assert abs(np.sum(src[0]*vol)-MDOT)<1e-14 and abs(np.sum((src[3]-src[0]*phi)*vol)-PHEMI)<1e-14
    if mode.endswith("kinetic"):
        assert abs(np.sum(.5*(src[1,mask]**2+src[2,mask]**2)/src[0,mask]*vol[mask])-PHEMI)<1e-14
    return src,MDOT*TON,PHEMI*TON,Ephi,volume

def run(n,mode):
    t0=time.monotonic();r,rf,z,zf,phi,pr,pz,gr,gz,vol=A.grid(n,n,1.,True);S=np.hypot(r[:,None],z[None,:])
    rho=(1+S*S/.1**2)**-1;U=A.initial(rho,.5*rho,phi);I=A.totals(U,vol)
    src,Minj,Einj,Ephi,Vinj=source(mode,r,z,phi,vol)
    U,b,ns,nr,nf=A.evolve(U,r,rf,z,zf,phi,pr,pz,gr,gz,G,False,0.,TON,.3,src,TON)
    U,c,nt,ntr,nft=A.evolve(U,r,rf,z,zf,phi,pr,pz,gr,gz,G,False,TON,TEND,.3,src,TON)
    B=b+c;T=A.totals(U,vol)
    closure=(T-I+B-np.array([Minj,Einj+Ephi]))/np.maximum(abs(I),Einj+1e-12)
    assert np.max(abs(closure))<1e-9 and A.valid(U,phi,G)
    result={"n":n,"mode":mode,"steps":ns+nt,"rejected_steps":nr+ntr,"fallback_steps":nf+nft,"elapsed_seconds":time.monotonic()-t0,
            "injected_mass_hemi":Minj,"injected_energy_hemi":Einj,"injected_potential_energy_hemi":Ephi,
            "injection_volume_hemi":Vinj,"boundary_mass":float(B[0]),"boundary_energy_total":float(B[1]),
            "closure":closure.tolist()}
    print(json.dumps(result),flush=True)
    return U,result,(r,z,phi,vol,S)

def diagnose(U,C,info,ctrl,geom):
    r,z,phi,vol,S=geom
    q=A.primitive(U,phi,G);qc=A.primitive(C,phi,G)
    E=info["injected_energy_hemi"];Ep=info["injected_potential_energy_hemi"]
    d={}
    for radius in (.3,.5,.9,10.):
        m=S<radius
        tot=float(np.sum((U[3]-C[3])[m]*vol[m]))
        therm=float(np.sum((q[3]-qc[3])[m]*vol[m])/(G-1));kin=float(np.sum((.5*q[0]*(q[1]**2+q[2]**2)-.5*qc[0]*(qc[1]**2+qc[2]**2))[m]*vol[m]))
        grav=float(np.sum(((q[0]-qc[0])*phi)[m]*vol[m]))
        assert abs(tot-therm-kin-grav)<1e-10
        d[str(radius)]={"raw_retention":tot/E,"corrected_retention":(tot-Ep)/E,"thermal_excess":therm/E,"kinetic_excess":kin/E,"potential_excess":grav/E}
    escape=(info["boundary_energy_total"]-ctrl["boundary_energy_total"])/E
    closure=d["10.0"]["corrected_retention"]+escape;assert abs(closure-1)<1e-9
    core=S<.15;region=S<.5
    wt=q[0]*vol;wc=qc[0]*vol
    entropy=np.log(q[3]/q[0]**G);ec=np.log(qc[3]/qc[0]**G)
    theta=np.arctan2(r[:,None],z[None,:]);shell=(S>.1)&(S<.5);dt=q[3]/q[0]-qc[3]/qc[0]
    m1=shell&(theta<np.radians(30));m2=shell&(theta>np.radians(60))
    polar=float(np.average(dt[m1],weights=vol[m1]));equator=float(np.average(dt[m2],weights=vol[m2]))
    return {"radii":d,"excess_escape":escape,"energy_closure_injected_scale":closure,
            "mass_core_frac_removed":float(1-np.sum(wt[core])/np.sum(wc[core])),
            "entropy_core_excess":float(np.average(entropy[core],weights=wt[core])-np.average(ec[core],weights=wc[core])),
            "velocity_rms_R0p5":float(np.sqrt(np.average((q[1]**2+q[2]**2)[region],weights=wt[region]))),
            "control_velocity_rms_R0p5":float(np.sqrt(np.average((qc[1]**2+qc[2]**2)[region],weights=wc[region]))),
            "anis_heating_contrast":float((polar-equator)/(abs(polar)+abs(equator)+1e-30)),
            "polar_temp_excess":polar,"equatorial_temp_excess":equator}

def main():
    p=argparse.ArgumentParser();p.add_argument("--n",type=int,required=True);p.add_argument("--output",required=True);a=p.parse_args()
    e1=[json.loads((Path(a.output).parent/f"e1_{name}.json").read_text()) for name in ("sedov","atmosphere")]
    assert all(x["pass"] for x in e1)
    C,ctrl,geom=run(a.n,"control");out={"n":a.n,"control":ctrl,"runs":{}}
    for mode in MODES[1:]:
        U,info,geom=run(a.n,mode);info["diagnostics"]=diagnose(U,C,info,ctrl,geom)
        out["runs"][mode]=info;Path(a.output).write_text(json.dumps(out,indent=2))
        print(json.dumps({"mode":mode,"R0p5":info["diagnostics"]["radii"]["0.5"],"escape":info["diagnostics"]["excess_escape"]}),flush=True)
    out["complete"]=True;Path(a.output).write_text(json.dumps(out,indent=2))
if __name__=="__main__":main()
