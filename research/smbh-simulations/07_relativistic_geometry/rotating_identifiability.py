"""Synthetic metric/nuisance identifiability: separable rotating benchmark."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq,minimize_scalar,least_squares
from numpy.polynomial.legendre import leggauss
from metric_degeneracy import shape

NODES={}
SIG=np.array([.01,.003,.01,.01,.02,.02,.03])
NAMES=['shadow_diameter','height_over_width','period_pro','period_retro','instability_pro','instability_retro','isco_omega']

def nodes(n):
    if n not in NODES:
        x,w=leggauss(n);NODES[n]=((x+1)*np.pi/2,w*np.pi/2)
    return NODES[n]

def geometry(a,p,q,i,n=64):
    def D(r):return r*r-2*r+a*a+p+q/r
    def Dp(r):return 2*r-2-q/r**2
    def Dpp(r):return 2+2*q/r**3
    hs=np.roots([1.,-2.,a*a+p,q]);h=max(float(z.real) for z in hs if abs(z.imag)<1e-9 and z.real>0)
    assert Dp(h)>0 and abs(D(h))<1e-8
    def crit(r):
        d=D(r);dp=Dp(r)
        xi=(r*r+a*a-4*r*d/dp)/a
        eta=16*r*r*d/dp**2-(xi-a)**2
        return xi,eta
    def eta(r):return crit(r)[1]
    pivot=brentq(lambda r:crit(r)[0],h+1e-5,8,xtol=2e-13)
    assert eta(h+1e-5)<0 and eta(pivot)>0 and eta(8)<0
    rpro=brentq(eta,h+1e-5,pivot,xtol=2e-13)
    rretro=brentq(eta,pivot,8,xtol=2e-13)
    bpro,bretro=crit(rpro)[0],crit(rretro)[0];assert bpro>0 and bretro<0
    def B2(r):
        b,k=crit(r);return k+a*a*np.cos(i)**2-(b/np.tan(i))**2
    middle=brentq(lambda r:crit(r)[0],rpro,rretro)
    assert B2(middle)>0
    if abs(i-np.pi/2)<1e-10:l,u=rpro,rretro
    else:l=brentq(B2,rpro,middle,xtol=2e-13);u=brentq(B2,middle,rretro,xtol=2e-13)
    def alpha(r):return -crit(r)[0]/np.sin(i)
    def alphap(r):return (2*r+4*D(r)/Dp(r)-4*r*D(r)*Dpp(r)/Dp(r)**2)/(a*np.sin(i))
    t,w=nodes(n);rr=(u+l)/2-(u-l)/2*np.cos(t)
    assert min(alphap(rr))>0 and min(B2(rr))>-1e-7
    area=2*np.sum(w*np.sqrt(np.maximum(B2(rr),0))*alphap(rr)*(u-l)/2*np.sin(t))
    width=alpha(u)-alpha(l)
    pk=minimize_scalar(lambda r:-B2(r),bounds=(l,u),method='bounded',options={'xatol':1e-12})
    height=2*np.sqrt(B2(pk.x));diam=2*np.sqrt(area/np.pi)
    def gamma(r,x):
        P=r*r+a*a-a*x;C=(x-a)**2
        R=P*P-D(r)*C;Rp=4*r*P-Dp(r)*C
        Rpp=8*r*r+4*P-Dpp(r)*C;tm=(r*r+a*a)*P/D(r)+a*(x-a)
        assert max(abs(R),abs(Rp))<1e-7 and Rpp>0 and tm>0
        return np.sqrt(Rpp/2)/tm*abs(x)
    gp,gm=gamma(rpro,bpro),gamma(rretro,bretro)
    def circ(r):
        H=2/r-p/r**2-q/r**3;Hp=-2/r**2+2*p/r**3+3*q/r**4
        gtt=-1+H;gt=-a*H;gpp=r*r+a*a+a*a*H
        gt1=-a*Hp;gpp1=2*r+a*a*Hp
        O=(-gt1+np.sqrt(gt1*gt1-Hp*gpp1))/gpp1
        norm=-(gtt+2*gt*O+gpp*O*O)
        ut=1/np.sqrt(norm)
        E=-(gtt+gt*O)*ut;L=(gt+gpp*O)*ut
        P=E*(r*r+a*a)-a*L;C=r*r+(L-a*E)**2
        R=P*P-D(r)*C;Rp=4*E*r*P-Dp(r)*C-2*r*D(r)
        Rpp=8*E*E*r*r+4*E*P-Dpp(r)*C-4*r*Dp(r)-2*D(r)
        return O,E,L,R,Rp,Rpp
    rgrid=np.geomspace(rpro+1e-3,30,160);vs=circ(rgrid)[-1];br=np.where(vs[:-1]*vs[1:]<0)[0]
    assert len(br)>=1
    k=br[-1];ri=brentq(lambda r:circ(r)[-1],rgrid[k],rgrid[k+1],xtol=1e-12)
    O,E,L,R,Rp,Rpp=circ(ri)
    assert max(abs(R),abs(Rp))/max(1,ri**4)<1e-8 and circ(ri+1e-3)[-1]<0
    return {'horizon':float(h),'rpro':float(rpro),'rretro':float(rretro),'bpro':float(bpro),'bretro':float(bretro),
            'diameter':float(diam),'width':float(width),'height':float(height),'gamma_pro':float(gp),'gamma_retro':float(gm),
            'isco':float(ri),'isco_omega':float(O)}

def obs(v,n=64):
    m,a,i,p,q=v[:5];g=geometry(a,p,q,i,n)
    M=np.exp(m)
    z=np.log([M*g['diameter'],g['height']/g['width'],2*np.pi*M*g['bpro'],-2*np.pi*M*g['bretro'],g['gamma_pro'],g['gamma_retro'],g['isco_omega']/M])
    if len(v)==6:z[0]+=v[5]
    return z

def analytic_isco(a):
    z1=1+(1-a*a)**(1/3)*((1+a)**(1/3)+(1-a)**(1/3))
    z2=np.sqrt(3*a*a+z1*z1)
    return 3+z2-np.sqrt((3-z1)*(3+z1+2*z2))

def controls():
    worst=0.;out=[]
    for a in (.2,.6,.85):
        g=geometry(a,0,0,np.pi/2,128)
        r1=2*(1+np.cos(2/3*np.arccos(-a)));r2=2*(1+np.cos(2/3*np.arccos(a)))
        want=analytic_isco(a)
        e=max(abs(g['rpro']-r1),abs(g['rretro']-r2),abs(g['isco']-want))
        assert e<1e-8 and abs(g['height']-6*np.sqrt(3))<1e-7
        x=np.array([0,a,np.pi/3,0,0]);er=float(max(abs(obs(x,64)-obs(x,128))))
        assert er<1e-7;worst=max(worst,er);out.append({'spin':a,'analytic_radius_error':e,'vertical_diameter_error':float(abs(g['height']-6*np.sqrt(3))),'refinement':er})
    aa=geometry(.001,.2,.2,np.pi/3,128);ref=shape(.2,.2)
    er=[abs(aa['diameter']/(2*ref['b_c'])-1),abs(aa['height']/aa['width']-1),
        abs(aa['gamma_pro']/ref['gamma_dimensionless']-1),abs(aa['isco_omega']/ref['isco_omega']-1)]
    assert max(er[:2])<1e-5 and max(er[2:])<.002,er
    return {'kerr':out,'near_static_errors':er}

def fit(target,inds,kind):
    if kind=='full':
        lo=[-.4,.30,.40,-.1,-.15];hi=[.4,.75,1.5,.12,.15]
        def v(x):return x
        starts=[[0,.5,1.,0.,0.],[.04,.65,.8,.05,.08],[-.04,.45,1.2,-.05,-.05]]
    else:
        lo=[-.4,.15,.35];hi=[.4,.85,1.5]
        if kind=='cal':
            lo+=[-.05];hi+=[.05]
            def v(x):return [x[0],x[1],x[2],0,0,x[3]]
            starts=[[0,.5,1.,0],[.04,.65,.8,.01],[-.04,.45,1.2,-.01]]
        else:
            def v(x):return [x[0],x[1],x[2],0,0]
            starts=[[0,.5,1.],[.04,.65,.8],[-.04,.45,1.2]]
    def fun(x):return ((obs(v(x))-target)/SIG)[inds]
    sols=[least_squares(fun,x,bounds=(lo,hi),xtol=1e-11,ftol=1e-11,gtol=1e-11,max_nfev=300) for x in starts]
    best=min(sols,key=lambda z:np.linalg.norm(z.fun))
    return {'params':list(v(best.x)),'norm':float(np.linalg.norm(best.fun)),
            'success':bool(best.success),'residual_all_sigma':((obs(v(best.x))-target)/SIG).tolist(),
            'start_norms':[float(np.linalg.norm(s.fun)) for s in sols],
            'start_status':[int(s.status) for s in sols], 'start_nfev':[int(s.nfev) for s in sols]}

def jac(x,h):
    J=np.zeros((7,len(x)))
    for k in range(len(x)):
        e=np.zeros(len(x));e[k]=h
        J[:,k]=(obs(x+e)-obs(x-e))/(2*h*SIG)
    return J

def projected(J,inds,cal):
    A=J[inds];nui=[0,1,2]+([5] if cal else [])
    U,s,V=np.linalg.svd(A[:,nui],full_matrices=False)
    tol=1e-6*np.linalg.svd(A,compute_uv=False)[0]
    rank=int(sum(s>tol));basis=U[:,:rank]
    Z=A[:,[3,4]]-basis@(basis.T@A[:,[3,4]])
    sv=np.linalg.svd(Z,compute_uv=False);nr=int(sum(sv>tol))
    return {'nuisance_rank':rank,'projected_singular_values':sv.tolist(),'projected_shape_rank':nr,
            'tol':float(tol),'condition_nonzero':float(sv[0]/sv[nr-1]) if nr else None}

def run():
    ctrl=controls();x=np.array([0,.6,np.pi/3,0,0]);J=jac(x,5e-5);J0=jac(x,1e-4)
    err=float(max(abs(J-J0).ravel()));assert err<.001
    Jcal=jac(np.r_[x,0.],5e-5);errcal=float(max(abs(Jcal-jac(np.r_[x,0.],1e-4)).ravel()));assert errcal<.001
    sets={'shadow':[0,1],'shadow_periods':[0,1,2,3],'full':list(range(7))}
    proj={k:projected(J,v,False) for k,v in sets.items()};proj['full_free_calibration']=projected(Jcal,sets['full'],True)
    print('projected',proj,flush=True)
    out={}
    for name,p,q in [('kerr',0,0),('KN',.08,0),('cubic',0,.12),('mixed',.08,.12)]:
        a=np.array([0,.6,np.pi/3,p,q]);target=obs(a)
        e=float(max(abs(target-obs(a,128))));assert e<1e-7
        fits={k:fit(target,inds,'kerr') for k,inds in sets.items()}
        fits['full_free_calibration']=fit(target,sets['full'],'cal')
        if name=='kerr':assert max(z['norm'] for z in fits.values())<1e-5
        if name=='mixed':
            fits['true_family_full']=fit(target,sets['full'],'full')
            assert fits['true_family_full']['norm']<1e-5
        out[name]={'injected':a.tolist(),'log_observables':target.tolist(),'numerical_refinement':e,'fits':fits}
        print(name,{k:round(z['norm'],8) for k,z in fits.items()},flush=True)
    return {'numerical_checks_pass':True,'observables':NAMES,'hypothetical_log_sigma':SIG.tolist(),
            'controls':ctrl,'jacobian_refinement':err,'jacobian_cal_refinement':errcal,'projected':proj,'injections':out}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
