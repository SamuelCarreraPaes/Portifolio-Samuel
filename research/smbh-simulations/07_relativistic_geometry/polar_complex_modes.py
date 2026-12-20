"""G7c3: complex growing-mode matching on a bounded right-half-plane rectangle.

Finite-cutoff approximation, not a global stability proof or damped QNMs.
Analytic spectral projectors and fixed seeds preserve phase for winding tests.
"""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.linalg import schur,solve_sylvester,expm
from scipy.integrate import solve_ivp
from concurrent.futures import ProcessPoolExecutor
from scipy.optimize import root
from polar_bound_modes import Profile,T,H,wedge,check_lift,scalar_reference
from polar_box_spectrum import scaled_matrix,radius

SEED=[0,2]
def encode(z):return [float(z.real),float(z.imag)]

def projector(M,positive):
    # Orthogonal Schur projector alone is NOT analytic. The Sylvester
    # correction gives the oblique spectral projector onto the chosen space.
    R,Q,k=schur(M,output='complex',sort=lambda z:z.real>0 if positive else z.real<0)
    assert k==2,(k,np.diag(R))
    A,B,D=R[:2,:2],R[:2,2:],R[2:,2:]
    X=solve_sylvester(A,-D,B)
    P=Q[:,:2]@(Q[:,:2].conj().T+X@Q[:,2:].conj().T)
    err=max(np.linalg.norm(P@P-P),np.linalg.norm(M@P-P@M))/(1+np.linalg.norm(P)**2+np.linalg.norm(M)*np.linalg.norm(P))
    assert err<1e-10,err
    basis=P[:,SEED];u=wedge(basis);norm=np.linalg.norm(u)
    seed_margin=norm/np.prod(np.linalg.norm(basis,axis=0))
    assert norm>1e-8 and seed_margin>1e-4,(norm,seed_margin)
    # Keep fixed-seed determinant phase, no arbitrary Schur gauge.
    return basis,np.trace(A),float(min(abs(np.diag(R).real))),float(seed_margin),float(norm),float(err)

class ComplexProfile(Profile):
    def __init__(self,a,b,e,l,refined=False):
        super().__init__(a,b,e,l,refined)
        self.R=180. if refined else 100.
        self.complex_affine_error=0.
        for z in [-10.,-4.3,.7,9.1,37.5,97.5]:
            for s in [.025+.4j,.4+.2j,.95+.55j]:
                self.o.s=s;r=radius(z)
                M,*_=scaled_matrix(self.o,r,.005 if r<2.08 else .0001)
                self.complex_affine_error=max(self.complex_affine_error,float(np.max(abs(M-self.matrix(z,s)))/(1+np.max(abs(M)))))
        assert self.complex_affine_error<3e-5,self.complex_affine_error
        self.diag.update({'complex_affine_error':self.complex_affine_error,'fixed_outer_z':self.R})

    def endpoints(self,s):
        A,B=self.polyval(0.)
        return [(self.zlo,*projector(A+s*s*B,True)),(self.R,*projector(self.matrix(self.R,s),False))]

    def match_complex(self,s,match_z=3.,qr=False):
        vals=[];di=[]
        for edge,basis,mu,gap,margin,norm,err in self.endpoints(s):
            u=wedge(basis);u=u/np.linalg.norm(u)
            if not qr:
                def rhs(z,y):
                    C=(T@self.matrix(z,s).ravel()).reshape(6,6)
                    g=C@y-mu*y
                    # Positive-real normalization preserves complex phase.
                    return g-y*np.vdot(y,g).real/np.vdot(y,y).real
                sol=solve_ivp(rhs,(edge,match_z),u,method='DOP853',
                              rtol=2e-9 if self.refined else 2e-8,
                              atol=2e-11 if self.refined else 2e-10,max_step=6.)
                assert sol.success
                y=sol.y[:,-1]
                assert abs(np.linalg.norm(y)-1)<1e-5 and abs(y@H@y)<1e-6
                y=y/np.linalg.norm(y)
            else:
                Q,R=np.linalg.qr(basis)
                phase=np.linalg.det(R);phase/=abs(phase)
                z=edge
                while abs(z-match_z)>1e-11:
                    h=np.sign(match_z-z)*min(abs(z-match_z),.22 if z<30 else min(1.,.015*z))
                    M1=self.matrix(z+h*(.5-np.sqrt(3)/6),s)
                    M2=self.matrix(z+h*(.5+np.sqrt(3)/6),s)
                    omega=h/2*(M1+M2)-np.sqrt(3)*h*h/12*(M1@M2-M2@M1)
                    Q,R=np.linalg.qr(expm(omega)@Q)
                    d=np.linalg.det(R);phase*=d/abs(d)*np.exp(-1j*mu.imag*h)
                    z+=h
                y=wedge(Q)*phase
            vals.append(y)
            di.append([gap,margin,norm,err])
        return vals[0]@H@vals[1],di

def rectangle(lo=.025,hi=1.,height=.6,n=24):
    v=np.array([lo-1j*height,hi-1j*height,hi+1j*height,lo+1j*height])
    return np.concatenate([np.linspace(v[i],v[(i+1)%4],n+1)[:-1] for i in range(4)])

def winding(s,values):
    ratios=np.roll(values,-1)/values
    angles=np.angle(ratios)
    return {'points':len(s),'winding_raw':float(sum(angles)/(2*np.pi)),'winding':int(round(sum(angles)/(2*np.pi))),
            'min_abs_det':float(min(abs(values))),'max_phase_step':float(max(abs(angles)))}

def contour(p,n=64):
    # Mirror symmetry: solve upper half only; verify numerically below.
    ss=rectangle(n=n);cache={};diag=[]
    def val(s):
        z=complex(round(s.real,13),round(abs(s.imag),13))
        if z not in cache:
            v,d=p.match_complex(z);cache[z]=v;diag.extend(d)
        return cache[z] if s.imag>=0 else cache[z].conjugate()
    def sample(ss):
        yy=np.array([val(s) for s in ss])
        return winding(ss,yy),yy
    initial,_=sample(ss)
    # Mandatory factor-two refinement followed by local bisection.
    ss=rectangle(n=2*n)
    middle,yy=sample(ss)
    for depth in range(12):
        y1=np.roll(yy,-1)
        delta=np.abs(np.angle(y1/yy))
        # Also bisect when magnitude varies sharply across a segment.
        ratio=np.maximum(abs(yy)/abs(y1),abs(y1)/abs(yy))
        mark=(delta>.65)|(ratio>1.6)
        if not mark.any():break
        zz=[]
        for i,s in enumerate(ss):
            zz.append(s)
            if mark[i]:zz.append((s+ss[(i+1)%len(ss)])/2)
        ss=np.array(zz)
        _,yy=sample(ss)
    else:raise RuntimeError("phase refinement failed")
    out=winding(ss,yy)
    out.update({'initial_uniform':initial,'doubled_uniform':middle,
                'direct_evaluations':len(cache),'min_endpoint_gap':min(x[0] for x in diag),
                'min_seed_angle':min(x[1] for x in diag),'min_seed_wedge_norm':min(x[2] for x in diag),
                'max_projector_error':max(x[3] for x in diag),'curve':[{'s':encode(s),'det':encode(v)} for s,v in zip(ss,yy)]})
    return out

class Manufactured(ComplexProfile):
    """Two Pöschl-Teller channels shifted by +/- i*omega; not physical EsGB."""
    k=.4;omega=.23;zlo=-30.;R=30.;refined=True
    def matrix(self,z,s):
        V=-2*self.k**2/np.cosh(self.k*z)**2
        M=np.zeros((4,4),complex)
        for i,w in [(0,self.omega),(2,-self.omega)]:
            M[i,i+1]=1.;M[i+1,i]=(s-1j*w)**2+V
        return M
    def __init__(self):pass
    def endpoints(self,s):
        return [(edge,*projector(self.matrix(edge,s),positive)) for edge,positive in [(self.zlo,True),(self.R,False)]]

def manufactured_control():
    p=Manufactured()
    c=contour(p,64)
    assert c['winding']==2 and c['doubled_uniform']['winding']==2 and c['max_phase_step']<.66
    roots=[]
    for expect in [.4+.23j,.4-.23j]:
        def fun(v):
            y,_=p.match_complex(complex(*v));return [y.real,y.imag]
        ans=root(fun,[expect.real+.005,expect.imag-.005],tol=1e-10)
        found=complex(*ans.x);res=abs(p.match_complex(found)[0])
        assert ans.success and abs(found-expect)<1e-6 and res<1e-7
        roots.append({'expected':encode(expect),'found':encode(found),'residual':float(res)})
    print('manufactured oscillatory control',c['winding'],roots,flush=True)
    return {'model':'two shifted Pöschl-Teller channels, exact growing pair .4±.23i','roots':roots,'contour':c}

def check_interior(p):
    # Sampling only: no interval certificate for projector rank/analyticity.
    ds=[]
    for x in np.linspace(.025,1,15):
        for y in np.linspace(0,.6,15):
            ds.extend([r[3:] for r in p.endpoints(x+1j*y)])
    return {'points':225,'min_endpoint_gap':min(x[0] for x in ds),
            'min_seed_angle':min(x[1] for x in ds),'min_seed_wedge_norm':min(x[2] for x in ds),
            'max_projector_error':max(x[3] for x in ds)}

def run_case(a,b,e,control=False):
    results=[]
    for fine in [False,True]:
        p=ComplexProfile(a,b,e,2,fine)
        c=contour(p,64 if not fine else 96)
        interior=check_interior(p)
        check=[]
        for s in [.025+.3j,.4+.2j,.9+.55j]:
            u,_=p.match_complex(s);v,_=p.match_complex(s.conjugate())
            q,_=p.match_complex(s,qr=True)
            check.append({'s':encode(s),'conjugation_error':float(abs(u-v.conjugate())),'qr_error':float(abs(u-q))})
        c['interior']=interior
        c['crosschecks']=check;c['profile']=p.diag
        print('case',a,b,e,'fine',fine,{k:v for k,v in c.items() if k not in ('curve','crosschecks','profile')},'checks',check,flush=True)
        assert c['max_phase_step']<.66 and c['min_abs_det']>1e-4
        assert c['doubled_uniform']['winding']==c['winding'],c['doubled_uniform']
        assert max(x['conjugation_error'] for x in check)<1e-9
        assert max(x['qr_error'] for x in check)<3e-4
        results.append(c)
    assert results[0]['winding']==results[1]['winding']
    return results

def case_job(item):
    a,b,e=item
    return a,b,e,run_case(a,b,e)

def run(data,workers=1):
    check_lift()
    # Algebraic test of winding code, including a genuinely oscillatory pair.
    s=rectangle(n=48)
    z=np.array([(q-(.4+.2j))*(q-(.4-.2j)) for q in s])
    assert winding(s,z)['winding']==2
    manufactured=manufactured_control()
    controls=[];cases=[]
    for a in [data['alpha_critical'],20.]:
        ref=scalar_reference(a,2)
        rr=run_case(a,1.,0.,True)
        assert all(r['winding']==len(ref) for r in rr)
        controls.append({'alpha':a,'scalar_reference_rates':ref,'runs':rr})
    items=[tuple(c[k] for k in ('alpha_horizon_units','beta','epsilon')) for c in data['branches']]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for a,b,e,rr in pool.map(case_job,items):
            cases.append({'alpha':a,'beta':b,'epsilon':e,'runs':rr})
    return {'checks_pass':True,'scope':'l=2 finite-cutoff spectral-projector matching; rectangle Re(s)=[.025,1], Im(s)=[-.6,.6]; sampled winding, not rigorous root enclosure','manufactured_control':manufactured,'controls':controls,'cases':cases}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);p.add_argument('--workers',type=int,default=1);args=p.parse_args()
    Path(args.output).write_text(json.dumps(run(json.loads(Path(args.background).read_text()),args.workers),indent=2,allow_nan=False)+'\n')
