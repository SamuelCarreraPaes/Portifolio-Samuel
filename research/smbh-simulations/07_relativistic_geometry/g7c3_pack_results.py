"""Generate readable summary and lossless per-group gzip archives from G7c3 output."""
import argparse
import gzip
import json
from pathlib import Path

def without_curves(obj):
    if isinstance(obj,dict):return {k:without_curves(v) for k,v in obj.items() if k!='curve'}
    if isinstance(obj,list):return [without_curves(v) for v in obj]
    return obj

def pack(path):
    path=Path(path)
    data=json.loads(path.read_text())
    groups={'controls':{'manufactured_control':data['manufactured_control'],'controls':data['controls']}}
    for i in range(0,len(data['cases']),3):
        groups[f'cases_{i+1:02d}_{min(i+3,len(data["cases"])):02d}']={'cases':data['cases'][i:i+3]}
    archives=[]
    for name,v in groups.items():
        out=path.with_name(f'{path.stem}_{name}.json.gz')
        out.write_bytes(gzip.compress(json.dumps(v,separators=(',',':'),allow_nan=False).encode(),mtime=0))
        assert json.loads(gzip.decompress(out.read_bytes()))==v
        archives.append(out.name)
    summary=without_curves(data)
    summary['lossless_archives']=archives
    out=path.with_name(f'{path.stem}_summary.json')
    out.write_text(json.dumps(summary,indent=2,allow_nan=False)+'\n')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('path');args=p.parse_args();print(pack(args.path))
