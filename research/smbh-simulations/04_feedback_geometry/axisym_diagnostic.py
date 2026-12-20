"""Isolation test for E2 failure: remove static gravity, not a science run."""
import json,sys,time
from pathlib import Path
import numpy as np
import axisym_feedback as F
A=F.A
def main():
    output=Path(sys.argv[1]);n=80
    r,rf,z,zf,phi,pr,pz,gr,gz,vol=A.grid(n,n,1.,False)
    S=np.hypot(r[:,None],z[None,:]);rho=(1+S*S/.1**2)**-1
    U=A.initial(rho,.5*rho,phi);init=A.totals(U,vol);src,M,E,Ep,V=F.source("iso_kinetic",r,z,phi,vol)
    t0=time.monotonic()
    try:
        U,b,ns,nr,nf=A.evolve(U,r,rf,z,zf,phi,pr,pz,gr,gz,F.G,False,0.,F.TON,.3,src,F.TON)
        U,c,nt,ntr,nft=A.evolve(U,r,rf,z,zf,phi,pr,pz,gr,gz,F.G,False,F.TON,F.TEND,.3,src,F.TON)
        closure=(A.totals(U,vol)-init+b+c-np.array([M,E]))/np.maximum(abs(init),E)
        q=A.primitive(U,phi,F.G);assert max(abs(closure))<1e-9
        out={"gravity":False,"mode":"iso_kinetic","n":n,"complete":True,"steps":ns+nt,"fallback_steps":nf+nft,
             "rejected_steps":nr+ntr,"closure":closure.tolist(),"min_pressure":float(q[3].min()),"elapsed":time.monotonic()-t0}
    except ValueError as e:out={"gravity":False,"mode":"iso_kinetic","n":n,"complete":False,"error":str(e),"elapsed":time.monotonic()-t0}
    output.write_text(json.dumps(out,indent=2));print(json.dumps(out),flush=True)
if __name__=="__main__":main()
