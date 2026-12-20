"""Finite-box frequency pencil built from the coupled polar reduced equations.
Not outgoing QNMs. Boundary conditions Zproxy=scalar=0.
"""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.special import wrightomega
from scipy.linalg import eig,eigh_tridiagonal
from polar_finite_operator import Reduced,scaled_matrix,gr_control

def radius(z):return 2*(1+wrightomega(z/2-1))
def potential(z,l,a):
    r=radius(z);f=1-2/r
    return f*(l*(l+1)/r**2+2/r**3-48*a/r**6)
def grid(lo,hi,step):
    # 0.5 near potential peak, coarser in tails; refine all segments.
    return np.unique(np.r_[np.linspace(lo,-7,round((-7-lo)/step/2)+1),
                        np.linspace(-7,18,round(25/step)+1),
                        np.linspace(18,hi,round((hi-18)/step/4)+1)])
def mat_coeff(o,r,verbose=False):
    ds=.005 if r<2.08 else .0001
    o.s=.1;M0,e0,c0,b0,_=scaled_matrix(o,r,ds)
    o.s=.2;M1,e1,c1,b1,_=scaled_matrix(o,r,ds)
    B=(M1-M0)/(.04-.01);A=M0-.01*B
    # Real-s reduction rescaling is experimentally affine in s².
    # Check at a third s independently at selected nodes.
    return A,B,max(e0,e1),max(c0,c1),max(b0,b1)
def discrete(o,z,check=True,adapt_boundary=False,diagnostic=False):
    N=len(z);n=4*N;A=np.zeros((n,n));B=np.zeros((n,n))
    err=cond=affine=bg=0.
    step=np.diff(z);rs=radius((z[1:]+z[:-1])/2)
    for i,(r,h) in enumerate(zip(rs,step)):
        a,b,er,co,br=mat_coeff(o,r)
        err=max(err,er);cond=max(cond,co);bg=max(bg,br)
        rows=slice(4*i,4*i+4);u=slice(4*i,4*i+4);v=slice(4*i+4,4*i+8)
        A[rows,u]=-np.eye(4)-h*a/2;A[rows,v]=np.eye(4)-h*a/2
        B[rows,u]=B[rows,v]=h*b/2
        if check and i%max(1,(N-1)//6)==0:
            for freq in [.13+.31j,.8]:
                o.s=freq;M,er,*_=scaled_matrix(o,r,.005 if r<2.08 else .0001)
                affine=max(affine,float(np.max(abs(M-a-o.s**2*b))/(1+np.max(abs(M)))))
    A[-4,0]=1;A[-3,2]=1;A[-2,-4]=1;A[-1,-2]=1
    if adapt_boundary:
        # Exploratory alternative boundary field: left annihilator of B.
        # This changes the finite-box problem, not the physical exterior.
        for j,zz,offset in [(-4,z[0],0),(-2,z[-1],n-4)]:
            _,bm,*_=mat_coeff(o,radius(zz))
            q=np.linalg.lstsq(bm[[1,3],:].T,-bm[0,:],rcond=None)[0]
            assert np.max(abs(bm[0,:]+q@bm[[1,3],:]))<1e-7
            A[j,offset+1]=q[0];A[j,offset+3]=q[1]
    # Use homogeneous eigenvalues to exclude infinite constraint roots.
    ev,vec=eig(A,B,homogeneous_eigvals=True)
    aa,bb=ev
    valid=abs(bb)>1e-9*(abs(aa)+abs(bb))
    vals=aa[valid]/bb[valid];vec=vec[:,valid]
    order=np.argsort(vals.real)[::-1]
    vals=vals[order];vec=vec[:,order]
    # Band chosen before full run. Very large numerical roots of a singular
    # approximate pencil cannot be interpreted as instabilities. Preserve
    # them in diagnostic counts; do not delete them silently.
    outside=vals[abs(vals)>1.]
    band=abs(vals)<=1.
    vals=vals[band];vec=vec[:,band]
    assert len(vals)>0
    finite=[]
    for j in range(min(12,len(vals))):
        v=vec[:,j];s2=vals[j]
        residual=np.linalg.norm(A@v-s2*(B@v))/(np.linalg.norm(A@v)+abs(s2)*np.linalg.norm(B@v)+1e-30)
        finite.append({'s2_real':float(s2.real),'s2_imag':float(s2.imag),'relative_residual':float(residual)})
    return {'nodes':N,'box':[float(z[0]),float(z[-1])],'band_eigenvalues':len(vals),'outside_band_count':int(len(outside)),
            'outside_band_positive_count':int(np.sum(outside.real>1e-7)),
            **({'outside_band_positive_roots':[[float(v.real),float(v.imag)] for v in outside if v.real>1e-7]} if diagnostic else {}),
            'outside_band_max_abs':float(max(abs(outside),default=0.)),
            'max_reduced_residual':err,'max_background_residual':bg,'max_algebra_condition':cond,
            'max_affine_error':affine,'top_eigenvalues':finite,
            'positive_real_count':int(np.sum((vals.real>1e-7)&(abs(vals.imag)<1e-7))),
            'positive_real_part_count':int(np.sum(vals.real>1e-7)),
            'complex_count':int(np.sum(abs(vals.imag)>1e-7)),
            'largest_abs_imag':float(max(abs(vals.imag)))}
def scalar_reference(a,l,lo,hi,dx=.025):
    n=round((hi-lo)/dx);h=(hi-lo)/n;z=np.linspace(lo,hi,n+1)[1:-1]
    V=potential(z,l,a)
    return float(-eigh_tridiagonal(2/h**2+V,np.full(n-2,-1/h**2),select='i',select_range=(0,0),eigvals_only=True)[0])


def run(data):
    ac=data['alpha_critical'];ctrl=[];rows=[]
    for a in [ac,20.]:
        o=Reduced(a,1,0,2,.1)
        z=grid(-16,60,.4)
        c=discrete(o,z)
        ref=scalar_reference(a,2,z[0],z[-1])
        # For stable control the leading scalar root is second (leading tensor).
        near=min(c['top_eigenvalues'],key=lambda v:abs(v['s2_real']-ref))
        c['scalar_reference_s2']=ref;c['scalar_reference_error']=abs(near['s2_real']-ref)
        assert c['scalar_reference_error']<.003
        assert c['positive_real_count']==(0 if a==ac else 2)
        assert c['max_affine_error']<2e-6
        ctrl.append({'alpha':a,'result':c});print('spectral control',a,ref,c['top_eigenvalues'][:2],flush=True)
    for c in data['branches']:
        a,b,e=[c[k] for k in ('alpha_horizon_units','beta','epsilon')]
        runs=[]
        for lo,hi,step in [(-16,60,.8),(-18,100,.4)]:
            o=Reduced(a,b,e,2,.1)
            r=discrete(o,grid(lo,hi,step))
            assert r['max_affine_error']<2e-6,(a,b,e,r)
            assert r['max_reduced_residual']<1e-7 and r['max_background_residual']<1e-8
            assert max(v['relative_residual'] for v in r['top_eigenvalues'])<1e-7
            runs.append(r)
        rows.append({'beta':b,'epsilon':e,'spectra':runs})
        print('box case',b,e,[(r['nodes'],r['top_eigenvalues'][0],r['positive_real_count'],r['complex_count'],r['outside_band_positive_count'],r['max_affine_error']) for r in runs],flush=True)
    return {'checks_pass':True,'scope':'approximate finite-box l=2 pencil |s^2|<=1, Dirichlet Zproxy and r*phi, not outgoing or bound full-domain modes','controls':ctrl,'cases':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);args=p.parse_args()
    Path(args.output).write_text(json.dumps(run(json.loads(Path(args.background).read_text())),indent=2,allow_nan=False)+'\n')
