"""Fixed-background null-ray optical Jacobi map from angular finite differences."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp

def metric(x,m,a):
    r,th=x[1],x[2]
    s=np.sin(th)**2
    S=r*r+a*a*np.cos(th)**2
    delta=r*r-2*m*r+a*a
    g=np.zeros((4,4),dtype=np.result_type(x,1.))
    g[0,0]=-(1-2*m*r/S);g[0,3]=g[3,0]=-2*m*a*r*s/S
    g[1,1]=S/delta;g[2,2]=S
    g[3,3]=(r*r+a*a+2*m*a*a*r*s/S)*s
    return g

def conn(x,m,a):
    g=metric(x,m,a); gi=np.linalg.inv(g)
    d=np.zeros((4,4,4))
    for j in (1,2):
        y=x.astype(complex);y[j]+=1e-24j
        d[j]=np.imag(metric(y,m,a))/1e-24
    # Gamma^i_jk=.5 g^il (d_j g_lk+d_k g_lj-d_l g_jk)
    C=.5*np.einsum('il,ljk->ijk',gi,d.transpose(1,0,2)+d.transpose(1,2,0)-d)
    return C

def initial(m,a,sign,radial,rot=0.):
    x=np.array([0.,12.,np.pi/3,0.])
    g=metric(x,m,a);gi=np.linalg.inv(g)
    alpha=1/np.sqrt(-gi[0,0]);omega=-g[0,3]/g[3,3]
    u=np.array([1.,0,0,omega])/alpha
    spatial=np.zeros((4,3))
    for j in range(3):spatial[j+1,j]=1/np.sqrt(g[j+1,j+1])
    n=np.array([-1.,0.,0.]) if radial else np.array([-np.sqrt(1-.55**2),.20,sign*np.sqrt(.55**2-.20**2)])
    e1=np.cross(n,np.array([0.,0.,1.]));e1/=np.linalg.norm(e1)
    e2=np.cross(n,e1)
    O=np.array([[np.cos(rot),-np.sin(rot)],[np.sin(rot),np.cos(rot)]])
    screen=spatial@np.stack([e1,e2],axis=1)@O
    kn=spatial@n
    return x,u,kn,screen

def trace(x,k,m,a,rtol,grid,screen=None):
    def rhs(_,y):
        q=y[:4];v=y[4:8];C=conn(q,m,a)
        res=[v,-np.einsum('ijk,j,k->i',C,v,v)]
        if screen is not None:
            B=y[8:].reshape(4,2)
            res.append((-np.einsum('ijk,j,ka->ia',C,v,B)).ravel())
        return np.concatenate(res)
    y=np.r_[x,k] if screen is None else np.r_[x,k,screen.ravel()]
    rplus=m+np.sqrt(max(m*m-a*a,0))
    def stop(_,y):return y[1]-max(rplus+.08,.08)
    stop.terminal=True;stop.direction=-1
    so=solve_ivp(rhs,(0,grid[-1]),y,t_eval=grid,rtol=rtol,atol=rtol*.03,method='DOP853',events=stop)
    if not so.success or len(so.t)!=len(grid):
        raise RuntimeError(f'incomplete ray m={m} a={a}: {so.message}, t={so.t[-1]}')
    return so.y.T

def calculate(m,a,sign,radial,eps,rtol,rot=0.):
    x,u,n,S=initial(m,a,sign,radial,rot)
    grid=np.linspace(0,7 if radial else 20,81)
    ref=trace(x,u+n,m,a,rtol,grid,S)
    jets=[]
    for j in range(2):
        plus=trace(x,u+np.cos(eps)*n+np.sin(eps)*S[:,j],m,a,rtol,grid)
        minus=trace(x,u+np.cos(eps)*n-np.sin(eps)*S[:,j],m,a,rtol,grid)
        jets.append((plus[:,:4]-minus[:,:4])/(2*eps))
    D=[];E=[];L=[];null=[];ortho=[];orthok=[]
    for row,jets_i in zip(ref,np.stack(jets,axis=2)):
        g=metric(row[:4],m,a);k=row[4:8];B=row[8:].reshape(4,2);cov=g@k
        D.append(B.T@g@jets_i)
        E.append(-cov[0]);L.append(cov[3]);null.append(abs(k@cov))
        ortho.append(np.max(abs(B.T@g@B-np.eye(2))));orthok.append(np.max(abs(B.T@cov)))
    D=np.array(D);E=np.array(E);L=np.array(L)
    invariants={'energy_rel':float(max(abs(E-E[0]))/abs(E[0])),
                'angular_momentum_scaled':float(max(abs(L-L[0]))/max(1,abs(L[0]))),
                'null_abs':float(max(null)),'screen_ortho_abs':float(max(ortho)),
                'screen_k_abs':float(max(orthok))}
    return grid,D,ref,invariants

def difference(A,B):
    return float(np.max(np.linalg.norm(A-B,axis=(1,2))/np.maximum(1,np.linalg.norm(B,axis=(1,2)))))

def run():
    cases=[('flat',0,0,1,False),('schwarz_radial',1,0,1,True)]
    cases += [(f'kerr_{a}_{sign}',1,a,sign,False) for a in (0.,.5,.9) for sign in (1,-1)]
    out={}
    for name,m,a,sgn,rad in cases:
        grid,D0,_,inv0=calculate(m,a,sgn,rad,1e-3,1e-9)
        _,D,ref,inv=calculate(m,a,sgn,rad,2.5e-4,1e-11)
        # independent separation step and integration tolerance changes
        _,Dtol,_,_=calculate(m,a,sgn,rad,2.5e-4,1e-9)
        err=difference(D0,D);tolerr=difference(Dtol,D)
        assert max(inv.values())<1e-6 and max(inv0.values())<1e-6,(name,inv,inv0)
        assert err<3e-4 and tolerr<3e-4,(name,err,tolerr)
        sv=np.linalg.svd(D,compute_uv=False)
        det=np.linalg.det(D)
        c={'min_r':float(min(ref[:,1])),'final_r':float(ref[-1,1]),'lambda_end':float(grid[-1]),
           'invariants':inv,'invariants_coarse':inv0,'refinement_error':err,'tolerance_error':tolerr,
           'samples':[{'lambda':float(grid[i]),'r':float(ref[i,1]),'theta':float(ref[i,2]),
                       'matrix':D[i].tolist(),'singular_values':sv[i].tolist(),'det':float(det[i])}
                      for i in range(len(grid))]}
        if name in ('flat','schwarz_radial'):
            expected=grid[:,None,None]*np.eye(2)[None,:,:]
            control=float(np.max(abs(D-expected)));c['control_abs_error']=control
            assert control<2e-4*grid[-1],(name,control)
        if name=='kerr_0.9_1':
            _,R,_,_=calculate(m,a,sgn,rad,2.5e-4,1e-11,.37)
            O=np.array([[np.cos(.37),-np.sin(.37)],[np.sin(.37),np.cos(.37)]])
            c['rotation_covariance_error']=difference(R, O.T@D@O)
            c['rotation_sv_error']=float(np.max(abs(np.linalg.svd(R,compute_uv=False)-sv)/np.maximum(1,sv)))
            c['rotation_det_error']=float(np.max(abs(np.linalg.det(R)-det)/np.maximum(1,abs(det))))
            assert max(c['rotation_covariance_error'],c['rotation_sv_error'],c['rotation_det_error'])<3e-4,c
        out[name]=c
        print(name,'min_r',c['min_r'],'refinement',err,'tolerance',tolerr,'end_sv',sv[-1].tolist(),'det',det[-1],flush=True)
    return {'units':'G=c=M=1 for curved cases; locally normalized initial photon energy; fixed affine sampling',
            'checks_pass':True,'cases':out}
def summary(d):
    s={k:v for k,v in d.items() if k!='cases'}
    s['cases']={}
    for name,c in d['cases'].items():
        row={k:v for k,v in c.items() if k!='samples'}
        row['sample_stride']=10;row['samples']=c['samples'][::10]
        s['cases'][name]=row
    s['full_samples_per_case']=81
    s['note']='Full 81-sample-per-case output reproducible with optical_jacobi.py; summary retains 9 inclusive samples and all diagnostics.'
    return s

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--summary');args=p.parse_args()
    result=run();Path(args.output).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    if args.summary:
        Path(args.summary).write_text(json.dumps(summary(result),indent=2,allow_nan=False)+'\n')
