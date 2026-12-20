"""Matched radial growing modes; independent extended-grid Galerkin control."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq
from scipy.special import expit,wrightomega
from coupled_branch import integrate
from radial_stability import profiles
from scalarization_onset import spectrum

def coeff(x,s,a,b):
    y=s.sol(x);y[3]-=s.y[3,-1]
    K,P,S,T,res=profiles(x,y,a,b);r=2/x;f=1-x
    return np.array([K*f/r**2,P/(r**2*f),-P/r**3-S/r**2,P*f/r**4+2*S*f/r**3-T*f/r**2])

class Operator:
    def __init__(self,a,b,e,scale,refined):
        self.a=a;self.b=b
        self.s,_=integrate(a,b,e,1e-7,2e-12)
        self.qh=2e-6 if refined else 1e-5
        self.R=max(400.,scale*(80 if refined else 40))
        self.tlo=np.log((2/self.R)/(1-2/self.R))
        self.thi=np.log((1-self.qh)/self.qh)
        step=.006 if refined else .012
        t=np.linspace(self.tlo,self.thi,int(np.ceil((self.thi-self.tlo)/step))+1)
        vals=coeff(expit(t),self.s,a,b).T
        assert min(vals[:,0])>0 and min(vals[:,1])>0
        self.spl=CubicSpline(t,vals,axis=0)
        q=np.geomspace(2e-6 if refined else 5e-6,1e-4 if refined else 2e-4,25)
        self.poly=np.polynomial.polynomial.polyfit(q,coeff(1-q,self.s,a,b).T,2)
        self.poly[0,3]=0. # V vanishes at horizon for regular solution
        assert min(self.poly[0,:2])>0
    def match(self,g):
        W,P,C,V=self.poly[0];W1,P1,C1,V1=self.poly[1]
        L=g*np.sqrt(P*W)
        hp=(V1+g*g*W1+2*L*C1/P+L*L*P1/P**2)/(.5+2*L/P)
        hl=C+L+hp*self.qh
        R=min(self.R,max(400.,40/max(g,1e-30)))
        edge_r=np.log((2/R)/(1-2/R))
        wr,pr,cr,vr=self.spl(edge_r)
        hr=cr-g*np.sqrt(pr*wr)
        # Projective phase avoids poles of the flux log-derivative.
        def rhs(t,y):
            w,p,c,v=self.spl(t)
            co=np.cos(y[0]);si=np.sin(y[0])
            return [-2/expit(t)*((v+g*g*w)*co*co-(si-c*co)**2/p)]
        H=[]
        for edge,h in [(self.thi,hl),(edge_r,hr)]:
            s=solve_ivp(rhs,(edge,0),[np.arctan(h)],method='DOP853',rtol=2e-10,atol=2e-13)
            if not s.success: raise RuntimeError('phase integration failure')
            H.append(s.y[0,-1])
        return np.sin(H[0]-H[1])
    def root(self,gscale):
        lo=gscale*.5 if gscale>.01 else gscale*.015;hi=gscale*2
        l=self.match(lo);h=self.match(hi)
        if l*h>0:raise RuntimeError(f'no bracket {lo} {hi} {l} {h}')
        g=brentq(self.match,lo,hi,xtol=1e-12)
        res=abs(self.match(g));assert res<1e-8
        return g,res
    def coefficients_z(self,z):
        w=wrightomega(z/2-1);q=w/(1+w);x=1/(1+w)
        near=q<self.qh
        out=np.empty((4,len(z)))
        out[:,near]=np.polynomial.polynomial.polyval(q[near],self.poly)
        out[:,~near]=coeff(x[~near],self.s,self.a,self.b)
        assert min(out[0])>0 and min(out[1])>0
        return out
    def fem(self,g,step):
        # central section fine, tails logarithmic (spacing bounded in decay lengths).
        L=max(400.,14/g)
        def tail(start,end,ratio):
            points=[start]
            while points[-1]<end:
                t=points[-1]
                points.append(min(end,t+max(step,min(.03/g,ratio*t))))
            return np.array(points)
        z=np.r_[-tail(30,L,.04)[::-1][:-1],np.linspace(-30,100,round(130/step)+1),tail(100,L,.04)[1:]]
        h=np.diff(z);n=len(h);t,w=np.polynomial.legendre.leggauss(4);t=(1+t)/2;w=w/2
        pts=z[:-1,None]+h[:,None]*t;W,P,C,V=self.coefficients_z(pts.ravel()).reshape(4,n,4)
        B=np.array([1-t,t])
        D=np.array([-1.,1.])[None,:]/h[:,None]
        em=h[:,None,None]*np.einsum('eg,g,ig,jg->eij',W,w,B,B)
        ek=h[:,None,None]*(np.einsum('eg,g,ei,ej->eij',P,w,D,D)+np.einsum('eg,g,ig,ej->eij',C,w,B,D)+np.einsum('eg,g,ei,jg->eij',C,w,D,B)+np.einsum('eg,g,ig,jg->eij',V,w,B,B))
        diag=ek[:-1,1,1]+ek[1:,0,0];off=ek[1:-1,0,1]
        mass=em[:-1,1,:].sum(axis=1)+em[1:,0,:].sum(axis=1)
        diag=diag/mass;off=off/np.sqrt(mass[:-1]*mass[1:])
        ev=eigh_tridiagonal(diag,off,select='i',select_range=(0,0),eigvals_only=True,tol=1e-15)[0]
        return float(ev),int(len(z)),float(L)

def run(bg,nodes):
    data=json.loads(Path(bg).read_text());nod=json.loads(Path(nodes).read_text())
    ac=data['alpha_critical']
    op=Operator(2*ac,1.,0.,10,True)
    ref=np.sqrt(-spectrum(2*ac,-180,300,.05));gc,res=op.root(ref)
    assert abs(gc/ref-1)<.005
    print('control gamma',gc,'FD',ref,'res',res,flush=True)
    rows=[];scans=[]
    for r,q in zip(data['branches'],nod['branches']):
        a,b,e=[r[k] for k in ('alpha_horizon_units','beta','epsilon')]
        if b!=.25:
            op=Operator(a,b,e,5000,True)
            vals=[]
            for g in (0.00001,.0001,.001,.01,.05,.1,.2):
                R=op.match(g);vals.append([g,R])
            scans.append({'beta':b,'epsilon':e,'match_samples':vals})
            print('beta1 scan',e,vals,flush=True)
            continue
        rn=q['nodes_r'][0];scale=1/rn
        o0=Operator(a,b,e,rn,False);o1=Operator(a,b,e,rn,True)
        g0,r0=o0.root(scale);g,r1=o1.root(scale)
        err=abs(g/g0-1);assert err<.02
        print('shoot beta',b,'e',e,'gamma',g,'refinement',err,'res',r1,flush=True)
        ev0,n0,L0=o1.fem(g,.025);ev,n,L=o1.fem(g,.0125)
        assert ev<0 and ev0<0
        gf=np.sqrt(-ev);ef=abs(gf/g-1);assert ef<.05,(e,g,gf,ef)
        M=r['ADM_mass']
        row={'beta':b,'epsilon':e,'gamma':g,'gamma_M_ADM':g*M,'e_fold_time_over_M_ADM':1/(g*M),
             'omega2':-g*g,'match_residual':r1,'refinement_relative':err,
             'FEM_omega2':[ev0,ev],'FEM_nodes':[n0,n],'FEM_extent':L,'FEM_gamma_relative_error':ef}
        print('mode',row,flush=True);rows.append(row)
    return {'checks_pass':True,'scope':'radial negative modes on static spherical backgrounds only','control':{'gamma':gc,'FD_gamma':ref,'match_residual':res},'modes':rows,'beta1_scan':scans}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--nodes',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.background,a.nodes),indent=2,allow_nan=False)+'\n')
