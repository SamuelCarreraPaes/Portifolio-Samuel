"""D5: matched bar/control shear experiments, local restartable checkpoints."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import polar_hydro as P
import polar_viscosity as V
from polar_convergence import PERIOD
WINDOWS=((15,25),(40,50))
EDGES=(.04,.06,.10,.14,.20,.30,.50,1.,2.)
def source_hash():
    h=hashlib.sha256()
    for f in (__file__,P.__file__,V.__file__):h.update(Path(f).read_bytes())
    return h.hexdigest()

def run(a):
    n,p=a.nr,a.nphi
    r,rf,phi,vol=P.grid(n,p,.04,2.);R=r[:,None];c=.08
    ids=[int(np.argmin(abs(rf-x))) for x in EDGES]
    assert all(abs(rf[i]-x)<1e-12 for i,x in zip(ids,EDGES))
    cut=ids[5];sidx=ids[1];assert np.count_nonzero(r<.06)==sidx
    s=np.exp(-(R/1.6)**8)+1e-3;dln=-8*(R/1.6)**8*np.exp(-(R/1.6)**8)/s
    v=np.sqrt(np.maximum(R**2/(R**2+.05**2)+c*c*dln,0))
    U=np.zeros((3,n,p));U[0]=s;U[2]=s*R*v
    end=int(round(10*a.periods));assert end in (25,50) and a.alpha>=0
    cfg={"nr":n,"nphi":p,"am":a.am,"alpha":a.alpha,"cfl":.35,
         "source_sha256":source_hash(),"sink_face":float(rf[sidx]),"cut_face":float(rf[cut]),"sink_cells":sidx,"cut_cells":cut}
    checkpoint=Path(a.checkpoint);out=Path(a.output);t0=time.monotonic()
    steps=0;k=0;elapsed=0.;minrho=float(np.min(U[0]));hist=[];records={};B=np.zeros(10);init=np.zeros(2)
    if a.resume:
        with np.load(checkpoint,allow_pickle=False) as z:
            assert cfg==json.loads(str(z["config"]))
            U=z["U"];init=z["init"];B=z["B"];steps=int(z["steps"]);k=int(z["k"]);elapsed=float(z["elapsed"]);minrho=float(z["minrho"])
            hist=json.loads(str(z["hist"]));records=json.loads(str(z["records"]))
        assert k<=end
    elif checkpoint.exists():raise FileExistsError("choose new checkpoint or --resume")
    checkpoint.parent.mkdir(parents=True,exist_ok=True)
    def snapshot():
        Ms=[];Js=[]
        for i,j in zip(ids,ids[1:]):
            Ms.append(float(np.sum(U[0,i:j]*vol[i:j,None])));Js.append(float(np.sum(U[2,i:j]*vol[i:j,None])))
        return {"periods":k/10,"mass":Ms,"J":Js}
    if not hist:hist.append(snapshot())
    def window_row(start,stop):
        d=P.totals(U,vol,cut)-init
        me=(d[0]+B[0]+B[2]+B[5]-B[7])/init[0]
        je=(d[1]+B[1]+B[3]+B[6]+B[8]-B[4])/init[1]
        assert abs(me)<1e-9 and abs(je)<1e-9 and B[2]>=-1e-12 and B[9]>=-1e-12
        return {"complete":k==stop,"window_start":start/10,"window_end":k/10,"window_time":(k-start)*PERIOD/10,
            "initial_mass":float(init[0]),"initial_J":float(init[1]),"delta_M":float(d[0]),"delta_J":float(d[1]),
            "outer_M":float(B[0]),"outer_J":float(B[1]),"inner_M":float(B[2]),"inner_J":float(B[3]),
            "gravity_torque":float(B[4]),"sink_M":float(B[5]),"sink_J":float(B[6]),"floor_M":float(B[7]),
            "viscous_J":float(B[8]),"dissipation_global":float(B[9]),"mass_closure_rel":float(me),"J_closure_rel":float(je)}
    def save():
        duration=elapsed+time.monotonic()-t0
        tmp=checkpoint.with_suffix(".tmp.npz")
        np.savez(tmp,U=U,init=init,B=B,steps=steps,k=k,elapsed=duration,minrho=minrho,config=json.dumps(cfg),hist=json.dumps(hist),records=json.dumps(records))
        tmp.replace(checkpoint)
        res={**cfg,"complete":k==end,"target_periods":end/10,"periods_reached":k/10,"steps":steps,"elapsed_seconds":duration,
             "min_density_chunk_ends":minrho,"radial_edges":EDGES,"history":hist,"windows":records}
        for start,stop in WINDOWS:
            if start<k<stop:res["partial_window"]=window_row(start,stop)
        tmpout=out.with_suffix(".tmp.json");tmpout.write_text(json.dumps(res,indent=2));tmpout.replace(out)
        return res
    if k==end:res=save()
    while k<end:
        for start,stop in WINDOWS:
            if k==start:init=P.totals(U,vol,cut);B[:]=0.
        U,b,ns=V.evolve(U,r,rf,phi,vol,c,1e-6,a.am,1,False,cut,k*PERIOD/10,(k+1)*PERIOD/10,.35,a.alpha)
        steps+=ns;k+=1
        assert np.isfinite(U).all() and np.min(U[0])>0
        minrho=min(minrho,float(np.min(U[0])))
        for start,stop in WINDOWS:
            if start<k<=stop:
                B+=b
                if k==stop:records[f"{start/10:g}-{stop/10:g}"]=window_row(start,stop)
        if k%5==0:hist.append(snapshot())
        res=save()
        if k%5==0:print(f"{n}x{p} am={a.am} alpha={a.alpha} {k/10:.1f}/{end/10} periods {res['elapsed_seconds']:.1f}s",flush=True)
        if a.max_seconds and time.monotonic()-t0>=a.max_seconds:break
    print(json.dumps({x:y for x,y in res.items() if x!="history"}),flush=True)
def main():
    p=argparse.ArgumentParser();p.add_argument("--nr",type=int,required=True);p.add_argument("--nphi",type=int,required=True)
    p.add_argument("--am",type=float,required=True);p.add_argument("--alpha",type=float,required=True);p.add_argument("--periods",type=float,default=5.)
    p.add_argument("--output",required=True);p.add_argument("--checkpoint",required=True);p.add_argument("--max-seconds",type=float,default=240.)
    p.add_argument("--resume",action="store_true");run(p.parse_args())
if __name__=="__main__":main()
