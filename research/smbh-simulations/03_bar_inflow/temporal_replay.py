"""D6: exact interval ledgers for D5 trajectories; no dynamics change."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import polar_hydro as P
import polar_viscosity as V
from polar_convergence import PERIOD

def run(a):
    r,rf,phi,vol=P.grid(a.nr,a.nphi,.04,2.);R=r[:,None];c=.08
    cut=int(np.argmin(abs(rf-.30)));assert abs(rf[cut]-.30)<1e-12
    s=np.exp(-(R/1.6)**8)+1e-3;dln=-8*(R/1.6)**8*np.exp(-(R/1.6)**8)/s
    v=np.sqrt(np.maximum(R**2/(R**2+.05**2)+c*c*dln,0))
    U=np.zeros((3,a.nr,a.nphi));U[0]=s;U[2]=s*R*v
    rows=[];steps=0;t0=time.monotonic();out=Path(a.output)
    result={"nr":a.nr,"nphi":a.nphi,"alpha":a.alpha,"am":a.am,"dt_periods":.1,
            "source_sha256":hashlib.sha256(Path(V.__file__).read_bytes()+Path(P.__file__).read_bytes()).hexdigest(),"rows":rows}
    fields=("outer_M","outer_J","inner_M","inner_J","gravity_torque","sink_M","sink_J","floor_M","viscous_J","dissipation_global")
    for k in range(50):
        init=P.totals(U,vol,cut)
        U,b,ns=V.evolve(U,r,rf,phi,vol,c,1e-6,a.am,1,False,cut,k*PERIOD/10,(k+1)*PERIOD/10,.35,a.alpha)
        end=P.totals(U,vol,cut);d=end-init;steps+=ns
        me=(d[0]+b[0]+b[2]+b[5]-b[7])/init[0]
        je=(d[1]+b[1]+b[3]+b[6]+b[8]-b[4])/init[1]
        assert abs(me)<1e-9 and abs(je)<1e-9 and b[2]>=-1e-12 and b[9]>=-1e-12 and np.isfinite(U).all()
        rows.append(dict(t0_periods=k/10,t1_periods=(k+1)/10,steps=ns,initial_mass=float(init[0]),initial_J=float(init[1]),delta_M=float(d[0]),delta_J=float(d[1]),mass_closure_rel=float(me),J_closure_rel=float(je),**{key:float(val) for key,val in zip(fields,b)}))
        result.update(complete=k==49,periods_reached=(k+1)/10,elapsed_seconds=time.monotonic()-t0,steps=steps)
        if k%5==4:print(f"{a.nr} alpha={a.alpha} am={a.am} {(k+1)/10}/5 periods {result['elapsed_seconds']:.1f}s",flush=True)
        tmp=out.with_suffix(".tmp.json");tmp.write_text(json.dumps(result,indent=2));tmp.replace(out)
        if a.max_seconds and time.monotonic()-t0>=a.max_seconds:break
    baseline=json.loads(Path(a.baseline).read_text());reg={}
    for key,lo,hi in (("1.5-2.5",15,25),("4-5",40,50)):
        if len(rows)<hi:continue
        x=baseline["windows"][key];rws=rows[lo:hi]
        errs={f:abs(sum(r[f] for r in rws)-x[f]) for f in fields}
        errs["initial_mass"]=abs(rws[0]["initial_mass"]-x["initial_mass"])
        errs["initial_J"]=abs(rws[0]["initial_J"]-x["initial_J"])
        errs["delta_M"]=abs(sum(r["delta_M"] for r in rws)-x["delta_M"])
        errs["delta_J"]=abs(sum(r["delta_J"] for r in rws)-x["delta_J"])
        reg[key]={"max_absolute_difference":max(errs.values()),"pass":max(errs.values())<1e-12}
        assert reg[key]["pass"],errs
    if result["complete"]:
        with np.load(a.d5_checkpoint,allow_pickle=False) as z:
            reg["final_state_bitwise"]=bool(np.array_equal(z["U"],U))
        assert reg["final_state_bitwise"]
    result["regression"]=reg;out.write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!="rows"}),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument("--nr",type=int,required=True);p.add_argument("--nphi",type=int,required=True)
    p.add_argument("--alpha",type=float,required=True);p.add_argument("--am",type=float,required=True)
    p.add_argument("--baseline",required=True);p.add_argument("--d5-checkpoint",required=True);p.add_argument("--output",required=True);p.add_argument("--max-seconds",type=float,default=300.)
    run(p.parse_args())
if __name__=="__main__":main()
