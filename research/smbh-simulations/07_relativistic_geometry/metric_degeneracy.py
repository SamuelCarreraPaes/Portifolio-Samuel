"""Known-family spherical metric shape/observable degeneracy reference."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq

BC0=3*np.sqrt(3)

def outer(coeff):
    roots=np.roots(coeff)
    real=[float(x.real) for x in roots if abs(x.imag)<1e-9 and x.real>0]
    return max(real)

def shape(p,q):
    def f(r):return 1-2/r+p/r**2+q/r**3
    def fp(r):return 2/r**2-2*p/r**3-3*q/r**4
    def fpp(r):return -4/r**3+6*p/r**4+12*q/r**5
    h=outer([1,-2,p,q])
    ph=outer([2,-6,4*p,5*q])
    assert fp(h)>0 and ph>h and np.min(f(np.geomspace(h+1e-6,1000,2000)))>0
    h2=brentq(f,h-.001,h+.001,xtol=1e-13)
    ph2=brentq(lambda r:r*fp(r)-2*f(r),ph-.001,ph+.001,xtol=1e-13)
    assert max(abs(h-h2),abs(ph-ph2))<1e-9
    if q==0 and p>=0:
        assert abs(h-(1+np.sqrt(1-p)))<1e-9 and abs(ph-(3+np.sqrt(9-8*p))/2)<1e-9
    b=ph/np.sqrt(f(ph))
    instability=(2*f(ph)-ph**2*fpp(ph))/2
    assert instability>0
    gamma=np.sqrt(instability)
    omega_ph=1/b
    def isco_eq(r):return r*f(r)*fpp(r)+3*f(r)*fp(r)-2*r*fp(r)**2
    rs=np.geomspace(ph+1e-5,1000,2000)
    brackets=[(a,b) for a,b in zip(rs[:-1],rs[1:]) if isco_eq(a)*isco_eq(b)<0]
    ri=max(brentq(isco_eq,a,b,xtol=1e-13) for a,b in brackets)
    assert 2*f(ri)-ri*fp(ri)>0 and fp(ri)>0 and isco_eq(ri+1e-3)>0 and isco_eq(ri-1e-3)<0
    def L2(r):return r**3*fp(r)/(2*f(r)-r*fp(r))
    dr=1e-4*ri
    deriv=abs((L2(ri+dr)-L2(ri-dr))/(2*dr))/max(1,L2(ri))
    assert deriv<1e-6
    omega=np.sqrt(fp(ri)/(2*ri))
    scale=BC0/b
    return {'p2':p,'p3':q,'horizon':h,'photon_r':ph,'b_c':float(b),'coordinate_period':float(2*np.pi*b),
            'lambda_time':float(gamma*omega_ph),'gamma_dimensionless':float(gamma),'isco_r':ri,'isco_omega':float(omega),
            'isco_omega_times_b':float(omega*b),'isco_L2_fd_scaled':float(deriv),
            'mass_scale_shadow_matched':float(scale),'matched_b':float(b*scale),'matched_period':float(2*np.pi*b*scale)}

def observ(v):
    m,p,q=v;s=shape(p,q)
    return np.log([np.exp(m)*s['b_c'],np.exp(m)*s['coordinate_period'],s['gamma_dimensionless'],s['isco_omega_times_b']])
def jac(h):
    v=np.zeros(3);J=np.zeros((4,3))
    for i in range(3):
        e=np.zeros(3);e[i]=h;J[:,i]=(observ(v+e)-observ(v-e))/(2*h)
    return J

def run():
    zero=shape(0.,0.)
    expected={'horizon':2,'photon_r':3,'b_c':BC0,'gamma_dimensionless':1,'isco_r':6,'isco_omega_times_b':1/(2*np.sqrt(2))}
    assert max(abs(zero[k]-v) for k,v in expected.items())<1e-9
    grid=[shape(p,q) for p in (0.,.2,.5) for q in (-.2,0.,.2)]
    for r in grid:
        assert abs(r['matched_b']/BC0-1)<1e-12 and abs(r['matched_period']/(2*np.pi*BC0)-1)<1e-12
        print('p2',r['p2'],'p3',r['p3'],'b',r['b_c'],'Mmatch',r['mass_scale_shadow_matched'],'gamma',r['gamma_dimensionless'],'isco_bOmega',r['isco_omega_times_b'],flush=True)
    c=jac(1e-4);j=jac(5e-5);err=float(np.max(abs(c-j)));assert err<1e-5
    assert max(abs(j[0]-j[1]))<1e-8
    subsets={'shadow_and_period':j[:2],'all_observables':j,'independent_rows':j[[0,2,3]]}
    ident={}
    for k,v in subsets.items():
        sv=np.linalg.svd(v,compute_uv=False);rank=int(sum(sv>1e-7*sv[0]))
        ident[k]={'singular_values':sv.tolist(),'rank':rank,
                  'condition_nonzero':float(sv[0]/sv[rank-1])}
    gates={'shadow_period_rank1':ident['shadow_and_period']['rank']==1,'full_rank3':ident['all_observables']['rank']==3}
    print('jacobian',j.tolist(),'identifiability',ident,'gates',gates,flush=True)
    return {'units':'G=c=M=1 for shape; mass scaling for absolute observables',
            'numerical_checks_pass':True,'identifiability_gates':gates,'grid':grid,
            'jacobian':j.tolist(),'jacobian_refinement_max_abs':err,'identifiability':ident}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
