"""Compare deterministic outputs before/after scalar reconstruction."""
import hashlib,json,time,argparse
from pathlib import Path
import numpy as np
import polar_hydro as P

def digest(*arrays):
    h=hashlib.sha256()
    for a in arrays: h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()
def fixture(n,p):
    r,rf,phi,vol=P.grid(n,p,.04,2.)
    R=r[:,None]; X=phi[None,:]
    s=np.exp(-(R/1.6)**8)+.1+.03*np.cos(3*X)*np.exp(-R)
    u=.02*np.sin(2*X)*np.exp(-R)
    v=np.sqrt(R**2/(R**2+.05**2))*(1+.02*np.cos(X))
    U=np.array([s,s*u,s*R*v])
    return U,r,rf,phi,vol
def main():
    p=argparse.ArgumentParser();p.add_argument("--output",required=True);p.add_argument("--compare");args=p.parse_args()
    items=[]
    for n,p in ((24,32),(64,96)):
        U,r,rf,phi,vol=fixture(n,p); dr=rf[1]-rf[0];dp=2*np.pi/p;cut=n//4
        for mode,reflect,contact,diode in ((0,True,False,False),(0,True,True,False),(1,False,False,False),(1,False,True,True)):
            z,b=P.rhs(U,r,rf,phi,dr,dp,.08,1e-6,.2,.04,mode,reflect,cut,contact,diode)
            w,c,k=P.evolve(U.copy(),r,rf,phi,vol,.08,1e-6,.04,mode,reflect,cut,0.,.05,.35,contact,diode)
            items.append({"n":n,"p":p,"mode":mode,"reflect":reflect,"contact":contact,"diode":diode,
                          "digest":digest(z,b,w,c),"steps":k})
    U,r,rf,phi,vol=fixture(196,128);dr=rf[1]-rf[0];dp=2*np.pi/len(phi)
    P.rhs(U,r,rf,phi,dr,dp,.08,1e-6,.2,.04,1,False,26,True,True)
    times=[]
    for _ in range(3):
        t=time.perf_counter()
        for _ in range(100): P.rhs(U,r,rf,phi,dr,dp,.08,1e-6,.2,.04,1,False,26,True,True)
        times.append(time.perf_counter()-t)
    out={"cases":items,"rhs_100_seconds":times,"median_seconds":float(np.median(times))}
    if args.compare:
        base=json.loads(Path(args.compare).read_text());out["bitwise_equal"]=base["cases"]==items
        out["speedup"]=base["median_seconds"]/out["median_seconds"];assert out["bitwise_equal"],out
    Path(args.output).write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
if __name__=="__main__":main()
