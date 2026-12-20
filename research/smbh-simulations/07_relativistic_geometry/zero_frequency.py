"""Regular radial Jacobi field at fixed physical couplings and constrained mass."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from coupled_branch import horizon,integrate
from radial_stability import local,profiles

def perturb(a,b,e,h):
    vh,zh,mh,dh,disc=horizon(a,b,e)
    Nxh=-1-mh;Nr=-Nxh/2;k=a*e-b*e**3
    D=4-2*k*vh;Bh=4*Nr*k/D
    ds=Bh/(Nxh-Bh*vh)
    sol=[]
    for sign in [1,-1]:
        sc=1+sign*h*ds
        z,_=integrate(a/sc**2,b/sc**2,e+sign*h,1e-7,2e-12)
        sol.append((sc,z))
    def value(x):
        arr=[]
        for sc,z in sol:
            y=z.sol(sc*x)
            arr.append(np.array([1-x*sc*y[0],y[1],-x*x*sc*y[2]/2]))
        return (arr[0]-arr[1])/(2*h)
    return value,1+vh*ds

def analyse(a,b,e,h):
    f,fh=perturb(a,b,e,h)
    s,_=integrate(a,b,e,1e-7,2e-12)
    x=np.r_[0,np.geomspace(1e-9,.1,600),np.linspace(.1,.999,800)]
    vals=f(x);y=s.sol(x[1:]);y[3]-=s.y[3,-1]
    A,Ap,B,*_=local(x[1:],y,a,b)
    err=float(max(abs(vals[0,1:]-A*vals[2,1:]-B*vals[1,1:])))
    assert err<1e-7 and fh>0 and vals[1,-1]>0
    nodes=[]
    for i in np.where(vals[1,1:]*vals[1,:-1]<0)[0]:
        root=brentq(lambda t:f(t)[1],x[i],x[i+1],xtol=1e-13)
        nodes.append(float(2/root))
    def flux(x):
        y=s.sol(x);y[3]-=s.y[3,-1];K,P,S,T,res=profiles(x,y,a,b)
        n,u,ur=f(x)
        return P*ur-S*u,S*ur+T*u
    t=np.linspace(.035,.96,150);dx=2e-4
    E=-t*t/2*(flux(t-2*dx)[0]-8*flux(t-dx)[0]+8*flux(t+dx)[0]-flux(t+2*dx)[0])/(12*dx)+flux(t)[1]
    re=float(max(abs(E)));assert re<1e-5,(b,e,h,re)
    return {'f_infinity':float(vals[1,0]),'f_horizon':float(fh),'nodes_r':nodes,
            'constraint_residual':err,'static_master_residual':re,'sample_min':float(min(vals[1]))}

def run(src):
    d=json.loads(Path(src).read_text());rows=[]
    for r in d['branches']:
        a,b,e=[r[k] for k in ('alpha_horizon_units','beta','epsilon')]
        q=analyse(a,b,e,1e-5);v=analyse(a,b,e,5e-6)
        er=abs(q['f_infinity']-v['f_infinity'])
        assert er<1e-7 and len(q['nodes_r'])==len(v['nodes_r'])
        nr=max([abs(x/y-1) for x,y in zip(q['nodes_r'],v['nodes_r'])],default=0.)
        assert nr<.005
        print('beta',b,'epsilon',e,'f_inf',v['f_infinity'],'nodes r',v['nodes_r'],
              'refinement',er,'root discrepancy',nr,'constraint',v['constraint_residual'],'E-L',v['static_master_residual'],flush=True)
        rows.append({'beta':b,'epsilon':e,**v,'refinement_f_infinity':er,'relative_node_refinement':nr})
    return {'checks_pass':True,'scope':'numerical radial zero-energy nodal diagnostic; no full stability claim','branches':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.background),indent=2,allow_nan=False)+'\n')
