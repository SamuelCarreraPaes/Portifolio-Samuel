"""Derive final-state annular summaries from local D4 checkpoints (not time averages)."""
from pathlib import Path
import argparse,json
import numpy as np
import polar_hydro as P
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);a=p.parse_args()
    ans={"note":"Final snapshots at 2.5 periods, not late-time averages.","profiles":[]}
    for n,ph in ((98,64),(196,128)):
        r,rf,phi,vol=P.grid(n,ph,.04,2.)
        edges=[.04,.06,.10,.14,.20,.30,.50,1.,2.]
        ids=[int(np.argmin(abs(rf-rad))) for rad in edges]
        assert all(abs(rf[k]-x)<1e-12 for k,x in zip(ids,edges))
        for mode in ("control","bar"):
            with np.load(f"data/d4_{n}_{mode}.npz",allow_pickle=False) as z:
                assert int(z["k"])==25
                U=z["U"]
                cfg=json.loads(str(z["config"]))
            assert cfg["nr"]==n and cfg["nphi"]==ph
            q=P.primitive(U,r,1e-6); row={"nr":n,"nphi":ph,"mode":mode,"bins":[]}
            for i,j in zip(ids,ids[1:]):
                V=vol[i:j,None];M=np.sum(U[0,i:j]*V);J=np.sum(U[2,i:j]*V)
                row["bins"].append({"r_inner":float(rf[i]),"r_outer":float(rf[j]),"mass":float(M),"J":float(J),
                    "specific_j":float(J/M),"mean_density":float(M/(ph*V.sum())),
                    "mass_weighted_radial_velocity":float(np.sum(U[1,i:j]*V)/M)})
            ans["profiles"].append(row)
    Path(a.output).write_text(json.dumps(ans,indent=2))
if __name__=="__main__":main()
