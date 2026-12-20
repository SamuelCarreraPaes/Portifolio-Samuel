"""E1: uniform, spherical Sedov, and hydrostatic validation."""
import argparse,json,time
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator
import axisym_hydro as A
G=5/3

def shock_radii(U,r,z,L):
    interp=RegularGridInterpolator((r,z),U[0],bounds_error=False,fill_value=1.)
    s=np.linspace(.08,L*.9,3000);angles=np.deg2rad(np.linspace(5,85,17));rads=[]
    for th in angles:
        y=interp(np.stack([s*np.sin(th),s*np.cos(th)],axis=1))
        ix=np.where(y>1.2)[0]
        assert len(ix)>0 and ix[-1]<len(s)-1
        i=ix[-1];rads.append(s[i]+(s[i+1]-s[i])*(y[i]-1.2)/(y[i]-y[i+1]))
    a=np.array(rads);m=np.median(a);return float(m),float(np.sqrt(np.mean((a-m)**2))/m),a.tolist()

def uniform():
    r,rf,z,zf,phi,pr,pz,gr,gz,vol=A.grid(24,24,1.)
    U=A.initial(1.,1.,phi);L,b=A.rhs(U,r,rf,z,zf,phi,pr,pz,gr,gz,G,True)
    val=float(np.max(abs(L)));assert val<1e-12 and np.max(abs(b))<1e-12;return val

def run(n,mode):
    t0=time.monotonic();L=1.4 if mode=="sedov" else 1.
    r,rf,z,zf,phi,pr,pz,gr,gz,vol=A.grid(n,n,L,mode!="sedov");S=np.hypot(r[:,None],z[None,:])
    if mode=="sedov":
        U=A.initial(1.,1e-5,phi);mask=S<.0525;U[3,mask]+=.5/np.sum(vol[mask])
        ts=(.05,.08,.12,.18,.25,.35);reflect=True
    else:
        rho=(1+S*S/.1**2)**-1;U=A.initial(rho,.5*rho,phi);ts=(.4,1.2);reflect=False
    init=A.totals(U,vol);B=np.zeros(2);steps=0;rejects=0;fallback=0;t=0.;rows=[]
    for x in ts:
        U,b,ns,nr,nf=A.evolve(U,r,rf,z,zf,phi,pr,pz,gr,gz,G,reflect,t,x,.3,np.zeros_like(U),0.)
        B+=b;steps+=ns;rejects+=nr;fallback+=nf;t=x
        tot=A.totals(U,vol);closure=(tot-init+B)/np.maximum(abs(init),1e-12)
        q=A.primitive(U,phi,G)
        row={"t":t,"closure":closure.tolist(),"steps":steps,"rejected_steps":rejects,"fallback_steps":fallback,
             "min_density":float(q[0].min()),"min_pressure":float(q[3].min())}
        assert max(abs(closure))<1e-9
        if mode=="sedov":
            radius,scatter,angles=shock_radii(U,r,z,L);exact=1.15*t**.4
            row.update(radius=radius,reference_radius=exact,relative_error=radius/exact-1,angular_rms=scatter,angular_radii=angles)
        else:
            M=q[0]*vol;mach2=(q[1]**2+q[2]**2)/(G*q[3]/q[0])
            row.update(Mach_rms=float(np.sqrt(np.sum(M*mach2)/np.sum(M))))
        rows.append(row);print(json.dumps({"n":n,"mode":mode,**{k:v for k,v in row.items() if k!="angular_radii"}}),flush=True)
    out={"n":n,"mode":mode,"rows":rows,"elapsed_seconds":time.monotonic()-t0}
    if mode=="sedov":
        out["exponent"]=float(np.polyfit(np.log(ts),np.log([x["radius"] for x in rows]),1)[0])
        out["radius_rms_error"]=float(np.sqrt(np.mean(np.array([x["relative_error"] for x in rows])**2)))
    return out

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--suite",choices=["sedov","atmosphere"],required=True);a=p.parse_args()
    out={"uniform_rhs_max":uniform(),"runs":[]}
    for n in (80,160):
        out["runs"].append(run(n,a.suite));Path(a.output).write_text(json.dumps(out,indent=2))
    x,y=out["runs"]
    if a.suite=="sedov":
        out["pass"]=bool(all(abs(d["exponent"]-.4)<.035 and all(abs(v["relative_error"])<.08 and v["angular_rms"]<.05 for v in d["rows"]) for d in (x,y)) and y["radius_rms_error"]<=x["radius_rms_error"])
    else:out["pass"]=bool(x["rows"][-1]["Mach_rms"]<.05 and y["rows"][-1]["Mach_rms"]<.05 and y["rows"][-1]["Mach_rms"]<=x["rows"][-1]["Mach_rms"])
    Path(a.output).write_text(json.dumps(out,indent=2));print("GATE",out["pass"],flush=True)
if __name__=="__main__":main()
