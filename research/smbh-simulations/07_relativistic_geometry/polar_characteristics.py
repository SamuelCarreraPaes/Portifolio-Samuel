"""Local covariant EsGB principal-symbol test in an orthonormal frame.

Temporal-gauge spatial metric/scalar pencil, at nonzero frequency.
No inference about gauge-fixed strong hyperbolicity or finite-l spectra.
"""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.linalg import eig
from coupled_branch import integrate
from radial_stability import bg_rhs,profiles
from axial_perturbations import aux

eta=np.diag([-1.,1.,1.,1.])
sign=np.diag(eta)
pairs=[(i,j) for i in range(1,4) for j in range(i,4)]
basis=np.zeros((7,4,4))
for j,(a,b) in enumerate(pairs):
    basis[j,a,b]=basis[j,b,a]=1.
scalar=np.r_[np.zeros(6),1.]

def curvature(R):
    ric=np.einsum('ac,...abcd->...bd',eta,R)
    tr=np.einsum('ab,...ab->...',eta,ric)
    G=ric-.5*tr[...,None,None]*eta
    P=(R+np.einsum('...bc,ad->...abcd',ric,eta)
       -np.einsum('...bd,ac->...abcd',ric,eta)
       -np.einsum('...ac,bd->...abcd',ric,eta)
       +np.einsum('...ad,bc->...abcd',ric,eta)
       +.5*tr[...,None,None,None,None]*(np.einsum('ac,bd->abcd',eta,eta)-np.einsum('ad,bc->abcd',eta,eta)))
    return G,P

def background(x,y,a,b):
    m,u,v,d=y;mx,ux,vx,dx=bg_rhs(x,y,a,b)
    r=2/x;N=1-x*m;Nr=x*x*(m+x*mx)/2;dr=-x*x*dx/2
    p=-x*x*v/2;pr=x**3*v/2+x**4*vx/4
    k=a*u-b*u**3;l=a-3*b*u*u;C=k*p;Cp=l*p*p+k*pr
    # B=N*nu_r, nu=delta+log(N)/2. R_0101=B_r+B*delta_r.
    def B(x,y):
        m,u,v,d=y;mx,ux,vx,dx=bg_rhs(x,y,a,b)
        return (1-x*m)*(-x*x*dx/2)+x*x*(m+x*mx)/4
    B0=N*dr+Nr/2
    Br=np.imag(B(x+1e-23j,y+1e-23j*bg_rhs(x,y,a,b)))/1e-23*(-x*x/2)
    vals=[Br+B0*dr,B0/r,B0/r,-Nr/(2*r),-Nr/(2*r),(1-N)/r**2]
    R=np.zeros((4,)*4)
    for (i,j),val in zip([(0,1),(0,2),(0,3),(1,2),(1,3),(2,3)],vals):
        R[i,j,i,j]=R[j,i,j,i]=val;R[i,j,j,i]=R[j,i,i,j]=-val
    S=np.diag([-B0*C,N*Cp+Nr*C/2,N*C/r,N*C/r])
    G,P=curvature(R)
    stress=np.diag([N*p*p/2,N*p*p/2,-N*p*p/2,-N*p*p/2])
    res=G+4*np.einsum('acbd,cd->ab',P,S)-stress/2
    return P,S,k,float(np.max(abs(res)))

def symbol(kcov,P,S,Fp):
    kcon=eta@kcov
    K=np.outer(kcov,kcov)
    dR=.5*(np.einsum('bc,jad->jabcd',K,basis)+np.einsum('ad,jbc->jabcd',K,basis)
             -np.einsum('bd,jac->jabcd',K,basis)-np.einsum('ac,jbd->jabcd',K,basis))
    dG,dP=curvature(dR)
    metric=dG+4*np.einsum('jacbd,cd->jab',dP,S)+4*Fp*np.einsum('acbd,c,d,j->jab',P,kcon,kcon,scalar)
    raisedP=P*np.einsum('a,b,c,d->abcd',sign,sign,sign,sign)
    sc=(kcov@kcon)*scalar+2*Fp*np.einsum('abcd,jabcd->j',raisedP,dR)
    return np.array([*(metric[:,i,j] for i,j in pairs),sc]),metric,sc

def modes(P,S,Fp,angle):
    n=np.array([0.,np.cos(angle),np.sin(angle),0.])
    t=np.array([1.,0.,0.,0.])
    A=symbol(t,P,S,Fp)[0];B=symbol(n,P,S,Fp)[0]
    mix=symbol(t+n,P,S,Fp)[0]-A-B
    assert np.max(abs(mix))<1e-12
    odd=[2,4];even=[0,1,3,5,6]
    assert max(np.max(abs(A[np.ix_(odd,even)])),np.max(abs(B[np.ix_(odd,even)])),
               np.max(abs(A[np.ix_(even,odd)])),np.max(abs(B[np.ix_(even,odd)])))<1e-12
    spectra=[];errors=[];gauge=[];imag=[]
    for block,count in ((odd,1),(even,2)):
        vals,vecs=eig(-B[np.ix_(block,block)],A[np.ix_(block,block)])
        assert np.all(np.isfinite(vals))
        ids=np.argsort(np.abs(vals))[-count:]
        zero=np.delete(vals,ids)
        gauge.append(float(max(abs(zero))))
        assert gauge[-1]<1e-6,zero
        roots=vals[ids];imag.append(float(max(abs(roots.imag))))
        assert imag[-1]<1e-8,roots
        # Nonzero-frequency physical candidate roots. If this fails stop
        # and inspect zero-root separation and/or complex roots.
        assert min(roots.real)>.05,roots
        for j in ids:
            q=float(vals[j].real)
            _,mm,ss=symbol(np.sqrt(q)*t+n,P,S,Fp)
            vec=np.zeros(7,dtype=complex);vec[block]=vecs[:,j]
            errors.append(float(max(np.max(abs(np.einsum('jab,j->ab',mm,vec))),abs(ss@vec))))
        spectra.extend(sorted(roots.real))
    return np.array(spectra),max(errors),max(gauge),max(imag)

def scan(a,b,e,n,angles,cut,rtol):
    s,_=integrate(a,b,e,cut,rtol)
    # Near infinity, log grid; mid field, linear; near horizon, log gap.
    xs=np.unique(np.r_[np.geomspace(1e-5,.1,n),np.linspace(.1,.9,2*n),1-np.geomspace(.1,1e-5,n)])
    theta=np.linspace(0,np.pi/2,angles)
    out=np.empty((len(xs),angles,3))
    res=bgres=axerr=raderr=gauge=imag=0.
    for i,x in enumerate(xs):
        y=s.sol(x);P,S,k,br=background(x,y,a,b)
        bgres=max(bgres,br)
        p0,s0,w0=aux(x,y,a,b)[0]
        K,Pr,*_=profiles(x,y,a,b)
        N=1-x*y[0];d=y[-1]
        scalar_speed=Pr/K/(np.exp(2*d)*N*N)
        for j,t in enumerate(theta):
            roots,er,g,im=modes(P,S,k,t)
            out[i,j]=roots
            res=max(res,er);gauge=max(gauge,g);imag=max(imag,im)
            axerr=max(axerr,abs(roots[0]-p0*(np.cos(t)**2/s0+np.sin(t)**2/w0)))
            if j==0:raderr=max(raderr,float(max(abs(roots[1:]-np.sort([p0/s0,scalar_speed])))))
    assert bgres<1e-8 and res<1e-8 and axerr<1e-8 and raderr<1e-7
    assert np.max(abs(out[0]-1))<1e-7
    if e==0:assert np.max(abs(out-1))<1e-10
    def span(arr):return [float(np.min(arr)),float(np.max(arr))]
    idx=np.unravel_index(np.argmin(out[:,:,1]),out[:,:,1].shape)
    samples=[]
    for x in [.02,.1,.2,.4,.6,.8,.9,.95,.99,.999,1-1e-5]:
        j=int(np.argmin(abs(xs-x)))
        samples.append({'x':float(xs[j]),'r_over_rh':float(1/xs[j]),
                       'angular_odd':float(out[j,-1,0]),'angular_polar_minus':float(out[j,-1,1]),'angular_polar_plus':float(out[j,-1,2])})
    return {'radial_points':len(xs),'angles':angles,'direction_points':int(len(xs)*angles),
            'background_residual':bgres,'constraint_residual':res,'gauge_root_max_abs':gauge,'imaginary_root_max':imag,
            'axial_crosscheck_error':float(axerr),'radial_crosscheck_error':float(raderr),
            'all_directions':{k:span(out[:,:,j]) for j,k in enumerate(['odd','polar_minus','polar_plus'])},
            'angular':{k:span(out[:,-1,j]) for j,k in enumerate(['odd','polar_minus','polar_plus'])},
            'radial':{k:span(out[:,0,j]) for j,k in enumerate(['odd','polar_minus','polar_plus'])},
            'minimum_polar_minus_location':{'r_over_rh':float(1/xs[idx[0]]),'angle_deg':float(np.degrees(theta[idx[1]]))},
            'near_horizon_angular_speed2':out[-1,-1].tolist(),'samples':samples}

def run(path):
    from scipy.optimize import brentq
    data=json.loads(Path(path).read_text())
    ac=data['alpha_critical']
    # Independent published Fig. 3 benchmark, paper conventions:
    # xi=eta/8(phi^2+alpha_p phi^4), eta/r_h^2=a, alpha_p=-b/(2*a).
    a=brentq(lambda a: integrate(a,20*a,.15,1e-7,2e-12)[0].y[1,-1],1.,1.05,xtol=2e-13)
    s,_=integrate(a,20*a,.15,1e-7,2e-12)
    P,S,k,_=background(1-1e-5,s.sol(1-1e-5),a,20*a)
    roots,*_=modes(P,S,k,np.pi/2)
    ref=np.array([.78,1.30])
    assert abs(a-1.0257)<5e-5 and max(abs(roots[1:]-ref))<.005
    benchmark={'a':a,'alpha_paper':-10.,'epsilon':.15,'polar_angular_speed2':roots[1:].tolist(),'reference_rounded':ref.tolist()}
    print('Published control',benchmark,flush=True)
    cases=[{'alpha_horizon_units':ac,'beta':1.,'epsilon':0.}]+data['branches']
    rows=[]
    for q in cases:
        a,b,e=[q[k] for k in ('alpha_horizon_units','beta','epsilon')]
        coarse=scan(a,b,e,25,5,1e-6,2e-10)
        fine=scan(a,b,e,50,9,1e-7,2e-12)
        diff=max(abs(np.array(list(coarse['all_directions'].values()))-np.array(list(fine['all_directions'].values()))).ravel())
        assert diff<.001,diff
        print('case',b,e,'extrema',fine['all_directions'],'angular',fine['near_horizon_angular_speed2'],'diff',diff,'radial check',fine['radial_crosscheck_error'],flush=True)
        rows.append({'beta':b,'epsilon':e,'alpha_horizon_units':a,'coarse':coarse,'fine':fine,'extrema_refinement_abs':float(diff)})
    return {'checks_pass':True,'scope':'sampled local nonzero propagating principal roots, not finite-l mode stability or strong hyperbolicity',
            'published_control':benchmark,'cases':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.background),indent=2,allow_nan=False)+'\n')
