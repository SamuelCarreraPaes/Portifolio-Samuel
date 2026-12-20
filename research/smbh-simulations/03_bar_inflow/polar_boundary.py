"""D4b independent sensitivity experiment; original D4 driver unchanged."""
import argparse,json,time
from pathlib import Path
import numpy as np
import polar_hydro as P
from polar_convergence import PERIOD

def run(am):
    n,p=99,64
    r,rf,phi,vol=P.grid(n,p,.02,2.);R=r[:,None];c=.08
    cut=int(np.argmin(abs(rf-.30)));sidx=int(np.argmin(abs(rf-.06)))
    assert abs(rf[cut]-.30)<1e-12 and abs(rf[sidx]-.06)<1e-12
    assert np.count_nonzero(r<.06)==sidx==2
    s=np.exp(-(R/1.6)**8)+1e-3
    dln=-8*(R/1.6)**8*np.exp(-(R/1.6)**8)/s
    v=np.sqrt(np.maximum(R**2/(R**2+.05**2)+c*c*dln,0))
    U=np.zeros((3,n,p));U[0]=s;U[2]=s*R*v
    t=time.monotonic(); B=np.zeros(8); steps=0
    for k in range(25):
        if k==15: init=P.totals(U,vol,cut)
        U,b,ns=P.evolve(U,r,rf,phi,vol,c,1e-6,am,1,False,cut,k*PERIOD/10,(k+1)*PERIOD/10,.35,True,True)
        steps+=ns
        if k>=15: B+=b
        assert np.isfinite(U).all() and np.min(U[0])>0
        if k%5==4: print(f"99x64 am={am} {(k+1)/10:.1f} periods {time.monotonic()-t:.1f}s",flush=True)
    d=P.totals(U,vol,cut)-init
    me=(d[0]+B[0]+B[2]+B[5]-B[7])/init[0]; je=(d[1]+B[1]+B[3]+B[6]-B[4])/init[1]
    assert abs(me)<1e-9 and abs(je)<1e-9 and B[2]>=-1e-12
    out={"nr":n,"nphi":p,"rmin":.02,"am":am,"cfl":.35,"complete":True,"periods_reached":2.5,
         "steps":steps,"elapsed_seconds":time.monotonic()-t,"window_time":PERIOD,"sink_face":float(rf[sidx]),"cut_face":float(rf[cut]),
         "sink_cells":sidx,"cut_cells":cut,"initial_mass":float(init[0]),"initial_J":float(init[1]),
         "delta_M":float(d[0]),"delta_J":float(d[1]),"outer_M":float(B[0]),"outer_J":float(B[1]),"inner_M":float(B[2]),"inner_J":float(B[3]),
         "gravity_torque":float(B[4]),"sink_M":float(B[5]),"sink_J":float(B[6]),"floor_M":float(B[7]),"mass_closure_rel":float(me),"J_closure_rel":float(je),
         "min_density_final":float(np.min(U[0]))}
    print(json.dumps(out),flush=True); return out
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--am",type=float,required=True);p.add_argument("--output",required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.am),indent=2))
