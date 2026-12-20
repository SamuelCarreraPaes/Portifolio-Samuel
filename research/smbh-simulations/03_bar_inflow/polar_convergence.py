"""D4: aligned grids, long runs, paired controls and restartable checkpoints."""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import polar_hydro as P
PERIOD=2*np.pi*1.2
def source_hash():
    h=hashlib.sha256()
    for f in (__file__,P.__file__): h.update(Path(f).read_bytes())
    return h.hexdigest()
def run(args):
    n,p=args.nr,args.nphi
    r,rf,phi,vol=P.grid(n,p,.04,2.)
    cut=int(np.argmin(abs(rf-.30)));sidx=int(np.argmin(abs(rf-.06)))
    assert abs(rf[cut]-.30)<1e-12 and abs(rf[sidx]-.06)<1e-12
    assert np.count_nonzero(r<.06)==sidx
    c=.08; R=r[:,None]
    s=np.exp(-(R/1.6)**8)+1e-3
    dln=-8*(R/1.6)**8*np.exp(-(R/1.6)**8)/s
    v=np.sqrt(np.maximum(R**2/(R**2+.05**2)+c*c*dln,0))
    U=np.zeros((3,n,p));U[0]=s;U[2]=s*R*v
    cfg={"nr":n,"nphi":p,"am":args.am,"cfl":args.cfl,"source_sha256":source_hash(),
         "sink_face":float(rf[sidx]),"cut_face":float(rf[cut]),"sink_cells":sidx,"cut_cells":cut}
    U0=P.totals(U,vol,cut); init=np.zeros(2); B=np.zeros(8); steps=0; k=0; elapsed=0.; minrho=float(np.min(U[0])); hist=[]
    checkpoint=Path(args.checkpoint); out=Path(args.output)
    t0=time.monotonic()
    if args.resume:
        with np.load(checkpoint,allow_pickle=False) as z:
            cfg_old=json.loads(str(z["config"]));assert cfg_old==cfg,(cfg_old,cfg)
            U=z["U"]; init=z["init"];B=z["B"];steps=int(z["steps"]);k=int(z["k"]);elapsed=float(z["elapsed"]);minrho=float(z["minrho"]);hist=json.loads(str(z["hist"]))
        print("Resuming at",k/10,flush=True)
    elif checkpoint.exists():
        raise FileExistsError("existing checkpoint: pass --resume or choose a new path")
    checkpoint.parent.mkdir(parents=True,exist_ok=True)
    def save():
        duration=elapsed+time.monotonic()-t0
        # Atomic checkpoint and result replacement, including after partial run.
        tmp=checkpoint.with_suffix(".tmp.npz")
        np.savez(tmp,U=U,init=init,B=B,steps=steps,k=k,elapsed=duration,minrho=minrho,config=json.dumps(cfg),hist=json.dumps(hist))
        tmp.replace(checkpoint)
        res={**cfg,"complete":k==25,"periods_reached":k/10,"steps":steps,"elapsed_seconds":duration,
             "min_density_at_chunk_ends":minrho,"hist":hist}
        if k>=15:
            d=P.totals(U,vol,cut)-init
            me=(d[0]+B[0]+B[2]+B[5]-B[7])/init[0];je=(d[1]+B[1]+B[3]+B[6]-B[4])/init[1]
            assert abs(me)<1e-9 and abs(je)<1e-9
            res.update({"window_periods":(k-15)/10,"window_time":(k-15)*PERIOD/10,"initial_mass":float(init[0]),
                        "initial_J":float(init[1]),"delta_M":float(d[0]),"delta_J":float(d[1]),"outer_M":float(B[0]),"outer_J":float(B[1]),
                        "inner_M":float(B[2]),"inner_J":float(B[3]),"gravity_torque":float(B[4]),"sink_M":float(B[5]),"sink_J":float(B[6]),
                        "floor_M":float(B[7]),"mass_closure_rel":float(me),"J_closure_rel":float(je)})
        tmpout=out.with_suffix(".tmp.json");tmpout.write_text(json.dumps(res,indent=2));tmpout.replace(out)
        return res
    if k==25: res=save()
    while k<25:
        if k==15: init=P.totals(U,vol,cut);B[:]=0.
        U,b,ns=P.evolve(U,r,rf,phi,vol,c,1e-6,args.am,1,False,cut,k*PERIOD/10,(k+1)*PERIOD/10,args.cfl,True,True)
        steps+=ns; k+=1
        if k>15: B+=b
        elif k==15: init=P.totals(U,vol,cut)
        assert np.isfinite(U).all() and np.min(U[0])>0
        minrho=min(minrho,float(np.min(U[0])))
        hist.append({"periods":k/10,"steps":steps,"elapsed":elapsed+time.monotonic()-t0})
        res=save(); print(f"{n}x{p} am={args.am} {k/10:.1f}/2.5 periods, {res['elapsed_seconds']:.1f}s",flush=True)
        if args.max_seconds and time.monotonic()-t0>=args.max_seconds: break
    print(json.dumps({k:v for k,v in res.items() if k!="hist"}),flush=True)

def main():
    p=argparse.ArgumentParser();p.add_argument("--nr",type=int,required=True);p.add_argument("--nphi",type=int,required=True)
    p.add_argument("--am",type=float,required=True);p.add_argument("--cfl",type=float,default=.35);p.add_argument("--output",required=True)
    p.add_argument("--checkpoint",required=True);p.add_argument("--max-seconds",type=float,default=240.);p.add_argument("--resume",action="store_true")
    run(p.parse_args())
if __name__=="__main__":main()
