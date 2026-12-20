"""G7c2: real growing-mode matching with asymptotic decaying subspaces.

Uses the finite-l reduced G7c1 operator. Samples real positive s only,
time convention exp(s*t). No QNM or full-spectrum proof.
"""
import argparse,json
from pathlib import Path
import itertools
import numpy as np
from scipy.linalg import schur,eigh_tridiagonal,expm
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from coupled_branch import horizon
from polar_box_spectrum import Reduced,mat_coeff,radius,potential,scaled_matrix

pairs=list(itertools.combinations(range(4),2))
# Lift 4x4 matrix to induced action on the 6 coordinates of a two-form.
T=np.zeros((6,6,4,4))
for p,(i,j) in enumerate(pairs):
    for q,(k,l) in enumerate(pairs):
        for m in range(4):
            for n in range(4):
                T[p,q,m,n]=((int(j==l)*int(i==m)*int(k==n)-int(j==k)*int(i==m)*int(l==n))+
                            (int(i==k)*int(j==m)*int(l==n)-int(i==l)*int(j==m)*int(k==n)))
T=T.reshape(36,16)
# wedge(u,v) = det of concatenated oriented bases when u,v are simple.
H=np.zeros((6,6))
for i,(a,b) in enumerate(pairs):
    for j,(c,d) in enumerate(pairs):
        if len({a,b,c,d})==4:
            p=[a,b,c,d];H[i,j]=(-1)**sum(p[x]>p[y] for x in range(4) for y in range(x+1,4))

def wedge(Q):
    return np.array([Q[i,0]*Q[j,1]-Q[i,1]*Q[j,0] for i,j in pairs])

def oriented_subspace(M,positive):
    R,Q,k=schur(M,output='real',sort=lambda x: (x.real>0) if positive else (x.real<0))
    assert k==2,(k,np.linalg.eigvals(M))
    Q=Q[:,:2]
    sign=np.linalg.det(Q[[0,2]])
    assert abs(sign)>1e-8,(sign,M)
    return wedge(Q)*np.sign(sign)

def z_of_q(q):
    r=2/(1-q);return r+2*np.log(r/2-1)

def q_of_z(z):
    return 1-2/radius(z)

class Profile:
    def __init__(self,a,b,e,l,refined=False):
        o=Reduced(a,b,e,l,.1);self.o=o
        self.refined=refined
        # The exact static horizon tortoise ratio. The radial polar
        # characteristic speeds approach one relative to the metric.
        self.hfactor=np.exp(o.dinf)/(1+horizon(a,b,e)[2])
        self.qswitch=.0015
        qscale=.006 if refined else .008
        q=np.geomspace(.0004 if refined else .0006,qscale,18 if refined else 14)
        val=np.array([mat_coeff(o,2/(1-x))[:2] for x in q])
        self.poly=np.polynomial.polynomial.polyfit(q/qscale,val.reshape(len(q),-1),4 if refined else 3)
        self.qscale=qscale
        self.qstart=1e-7 if refined else 2e-6
        self.zlo=z_of_q(self.qstart)
        self.zhi=800. if refined else 400.
        self.zswitch=z_of_q(self.qswitch)
        central=np.linspace(self.zswitch,25,round((25-self.zswitch)/(.22 if refined else .4))+1)
        tail=np.geomspace(25,self.zhi,65 if refined else 42)[1:]
        zz=np.r_[central,tail]
        vals=np.array([mat_coeff(o,radius(z))[:2] for z in zz])
        self.spline=CubicSpline(zz,vals.reshape(len(zz),-1),axis=0)
        # At the join, compare fitted and direct matrices. At selected
        # interior points compare with independently evaluated original operator.
        join=self.polyval(self.qswitch);direct=vals[0]
        self.join_error=float(np.max(abs(join-direct))/(1+np.max(abs(direct))))
        self.affine_error=0.
        for z in [-10.,-4.3,.7,9.1,37.5,137.5]:
            r=radius(z)
            for s in [.01,.35,1.]:
                o.s=s;M,_,_,_,_=scaled_matrix(o,r,.005 if r<2.08 else .0001)
                est=self.matrix(z,s)
                self.affine_error=max(self.affine_error,float(np.max(abs(est-M))/(1+np.max(abs(M)))))
        self.horizon_eigen_error=0.
        m0=self.polyval(0.)
        for s in [.01,.03,.1,1.]:
            lam=np.linalg.eigvals(m0[0]+s*s*m0[1])
            expect=np.array([-1.,-1.,1.,1.])*s*self.hfactor
            self.horizon_eigen_error=max(self.horizon_eigen_error,float(np.max(abs(lam[np.argsort(lam.real)]-expect))/(s*self.hfactor)))
        assert self.join_error<2e-5 and self.affine_error<3e-5,(self.join_error,self.affine_error)
        assert self.horizon_eigen_error<.02,self.horizon_eigen_error
        # Build compound matrix interpolant algebraically on evaluation.
        self.diag={'join_error':self.join_error,'affine_interpolation_error':self.affine_error,
                   'horizon_exponent_relative_error':self.horizon_eigen_error,'horizon_tortoise_ratio':self.hfactor,
                   'q_start':self.qstart,'z_start':self.zlo,'z_outer_max':self.zhi}
    def polyval(self,q):
        return np.polynomial.polynomial.polyval(q/self.qscale,self.poly).reshape(2,4,4)
    def coeff(self,z):
        if z<self.zswitch:return self.polyval(q_of_z(z))
        return self.spline(z).reshape(2,4,4)
    def matrix(self,z,s):
        A,B=self.coeff(z);return A+s*s*B
    def match(self,s,match_z=3.):
        # Starting with the horizon limiting growing-in-z subspace, which
        # is ingoing/decays at the horizon for s>0. The infinity endpoint
        # uses negative-real local eigenspace, a finite-radius approximation.
        A,B=self.polyval(0.);u=oriented_subspace(A+s*s*B,True)
        R=min(self.zhi,max(140.,(8. if self.refined else 4.)/s))
        v=oriented_subspace(self.matrix(R,s),False)
        def rhs(z,y):
            C=(T@self.matrix(z,s).ravel()).reshape(6,6)
            g=C@y
            # normalization preserves orientation and suppresses overflow.
            return g-y*np.dot(y,g)/np.dot(y,y)
        sols=[]
        for edge,y in [(self.zlo,u),(R,v)]:
            w=solve_ivp(rhs,(edge,match_z),y,method='DOP853',rtol=2e-9 if self.refined else 2e-8,atol=2e-11 if self.refined else 2e-10,max_step=6.)
            assert w.success
            z=w.y[:,-1];norm=np.linalg.norm(z)
            assert abs(norm-1)<1e-5
            # Plucker relation for simple two-form in 4d.
            assert abs(z@H@z)<1e-6
            sols.append(z/norm)
        return float(sols[0]@H@sols[1])

    def match_qr(self,s,match_z=3.,step=.3):
        """Independent propagation of two columns using Magnus and QR."""
        A,B=self.polyval(0.)
        R=min(self.zhi,max(140.,(8. if self.refined else 4.)/s))
        bases=[]
        for edge,M,positive in [(self.zlo,A+s*s*B,True),(R,self.matrix(R,s),False)]:
            _,Q,k=schur(M,output='real',sort=lambda x:(x.real>0) if positive else (x.real<0))
            assert k==2
            Q=Q[:,:2]
            if np.linalg.det(Q[[0,2]])<0:Q[:,0]*=-1
            z=edge
            while abs(z-match_z)>1e-11:
                width=min(abs(z-match_z),step if z<30 else max(step,min(2.,z*.02)))
                h=np.sign(match_z-z)*width
                M1=self.matrix(z+h*(.5-np.sqrt(3)/6),s)
                M2=self.matrix(z+h*(.5+np.sqrt(3)/6),s)
                omega=h/2*(M1+M2)-np.sqrt(3)*h*h/12*(M1@M2-M2@M1)
                Q,Rq=np.linalg.qr(expm(omega)@Q)
                Q=Q*np.where(np.diag(Rq)>=0,1.,-1.)
                z+=h
            bases.append(Q)
        return float(np.linalg.det(np.c_[bases[0],bases[1]]))

def check_lift():
    rng=np.random.default_rng(123)
    for _ in range(10):
        M=rng.normal(size=(4,4));Q=rng.normal(size=(4,2));D=M@Q
        expect=wedge(np.c_[D[:,0],Q[:,1]])+wedge(np.c_[Q[:,0],D[:,1]])
        assert np.max(abs((T@M.ravel()).reshape(6,6)@wedge(Q)-expect))<1e-12
        S=rng.normal(size=(4,2))
        assert abs(wedge(Q)@H@wedge(S)-np.linalg.det(np.c_[Q,S]))<1e-12

def scalar_reference(a,l):
    z=np.linspace(-100,200,12001);h=z[1]-z[0]
    v=potential(z[1:-1],l,a)
    ev=eigh_tridiagonal(2/h**2+v,np.full(len(v)-1,-1/h**2),select='i',select_range=(0,3),eigvals_only=True)
    return sorted(np.sqrt(-ev[ev<0]).tolist())

def scan(p,ss):
    yy=[p.match(s) for s in ss]
    roots=[]
    for a,b,u,v in zip(ss[:-1],ss[1:],yy[:-1],yy[1:]):
        if u*v<0:
            r=brentq(p.match,a,b,xtol=1e-10)
            roots.append({'s':r,'residual':abs(p.match(r))})
    return {'samples':len(ss),'min_abs_matching':min(abs(x) for x in yy),
            'matches':[{'s':float(s),'det':float(y)} for s,y in zip(ss,yy)],'roots':roots}


def run(d):
    check_lift()
    ac=d['alpha_critical']
    # Same scan abscissae on both numerical profiles.
    ss=np.unique(np.r_[np.geomspace(.01,1,33),.34,.39,.64,.72])
    controls=[];rows=[]
    for a in [ac,20.]:
        ref=scalar_reference(a,2)
        allruns=[]
        for fine in [False,True]:
            p=Profile(a,1.,0.,2,fine)
            res=scan(p,ss)
            qr=[]
            for s in [.015,.1,.4,.8]+[r['s'] for r in res['roots']]:
                u=p.match(s);v=p.match_qr(s)
                qr.append({'s':s,'wedge':u,'qr':v,'difference':abs(u-v)})
            maxqr=max(r['difference'] for r in qr)
            assert maxqr<3e-4,maxqr
            assert len(res['roots'])==len(ref),(res['roots'],ref)
            assert max([abs(x['s']-r) for x,r in zip(res['roots'],ref)] or [0])<4e-5
            assert max([x['residual'] for x in res['roots']] or [0])<2e-5
            print('control',a,fine,p.diag,'roots',res['roots'],'ref',ref,'QR max',maxqr,flush=True)
            allruns.append({'profile':p.diag,'scan':res,'qr':qr})
        diff=max(abs(x['det']-y['det']) for x,y in zip(allruns[0]['scan']['matches'],allruns[1]['scan']['matches']))
        # Near a root, wall-refinement changes determinant most strongly.
        assert diff<.005,diff
        controls.append({'alpha':a,'reference_rates':ref,'runs':allruns,'max_det_refinement_abs':diff})
    for c in d['branches']:
        a,b,e=[c[k] for k in ('alpha_horizon_units','beta','epsilon')]
        allruns=[]
        for fine in [False,True]:
            p=Profile(a,b,e,2,fine);res=scan(p,ss)
            qr=[]
            if (b,e) in [(1.,.02),(1.,.3),(.25,.08)] and fine:
                for s in [.015,.1,.4,.8]:
                    u=p.match(s);v=p.match_qr(s)
                    qr.append({'s':s,'wedge':u,'qr':v,'difference':abs(u-v)})
                assert max(r['difference'] for r in qr)<3e-4
            print('hair',b,e,fine,p.diag,'roots',res['roots'],'minabs',res['min_abs_matching'],flush=True)
            allruns.append({'profile':p.diag,'scan':res,'qr':qr})
        diff=max(abs(x['det']-y['det']) for x,y in zip(allruns[0]['scan']['matches'],allruns[1]['scan']['matches']))
        assert diff<.005,diff
        rows.append({'beta':b,'epsilon':e,'runs':allruns,'max_det_refinement_abs':diff})
    return {'checks_pass':True,'scope':'sampled real s in [0.01,1], l=2, matched horizon and infinity decaying subspaces with finite cutoffs; not proof of global mode stability or complex QNM calculation','controls':controls,'cases':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    Path(args.output).write_text(json.dumps(run(json.loads(Path(args.background).read_text())),indent=2,allow_nan=False)+'\n')
