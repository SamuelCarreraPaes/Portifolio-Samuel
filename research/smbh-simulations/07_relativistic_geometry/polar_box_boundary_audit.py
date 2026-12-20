"""Post-experiment boundary sensitivity diagnostic; no full-domain claims."""
import argparse,json
from pathlib import Path
from polar_box_spectrum import Reduced,discrete,grid
def run(d):
    rows=[]
    for b,e in [(1.,.02),(1.,.3),(.25,.08)]:
        c=next(x for x in d['branches'] if x['beta']==b and x['epsilon']==e)
        a=c['alpha_horizon_units'];o=Reduced(a,b,e,2,.1);z=grid(-16,60,.6)
        base=discrete(o,z,adapt_boundary=False,diagnostic=True)
        alt=discrete(o,z,adapt_boundary=True,diagnostic=True)
        row={'beta':b,'epsilon':e,'standard':base,'alternative':alt}
        print(b,e,'standard',base['outside_band_positive_roots'],
              'alternative',alt['outside_band_positive_roots'],
              'leading in-band',base['top_eigenvalues'][0],alt['top_eigenvalues'][0],flush=True)
        rows.append(row)
    return {'scope':'post hoc comparison of distinct finite-box boundary conditions, not a full-domain stability test','cases':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(json.loads(Path(a.background).read_text())),indent=2,allow_nan=False)+'\n')
