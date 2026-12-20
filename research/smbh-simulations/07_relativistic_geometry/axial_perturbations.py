"""Odd-parity EsGB axial operator; positivity and finite-time ringdown tests."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.special import wrightomega
from scipy.optimize import least_squares
from coupled_branch import integrate,horizon
from radial_stability import bg_rhs

def aux(x,y,a,b):
    m,u,v,d=y;mx,ux,z,dx=bg_rhs(x,y,a,b)
    r=2/x;N=1-x*m;Nr=x*x*(m+x*mx)/2;dr=-x*x*dx/2
    p=-x*x*v/2;pr=x**3*v/2+x**4*z/4
    k=a*u-b*u**3;l=a-3*b*u*u;C=k*p;Cp=l*p*p+k*pr
    P0=1-4*C*(N*dr+Nr/2)
    S0=1-4*N*Cp-2*Nr*C
    W0=1-4*N*C/r
    return np.array([P0,S0,W0]),r,N,d

def basic(x,y,a,b,L):
    (p0,s0,w0),r,N,d=aux(x,y,a,b)
    f=1-x
    p=np.exp(d)*N/(r*r*s0)
    q=L*np.exp(d)/(r**4*w0)
    w=np.exp(-d)/(r*r*N*p0)
    return np.array([w*r*r*f,p*r*r/f,p*r,f*(p+q*r*r)])

def coeff(x,y,a,b,L):
    q=basic(x,y,a,b,L)
    h=1e-22;yp=bg_rhs(x,y,a,b)
    cp=np.imag(basic(x+1j*h,y+1j*h*yp,a,b,L)[2])/h*(-x*x*(1-x)/2)
    return np.array([q[0],q[1],q[3]-cp])

class Operator:
    def __init__(self,a,b,e,L):
        self.a=a;self.b=b;self.e=e;self.L=L
        self.s,_=integrate(a,b,e,1e-7,2e-12)
        self.M=self.s.y[0,-1];self.dinf=self.s.y[3,-1]
        self.cut=2e-6
        q=np.geomspace(self.cut,1e-4,31)
        ys=self.y(1-q)
        self.poly=np.polynomial.polynomial.polyfit(q,coeff(1-q,ys,a,b,L).T,2)
        # finite derivative/potential near endpoint
        self.poly[0,2]=0
        assert min(self.poly[0,:2])>0
    def y(self,x):
        y=self.s.sol(x);y[3]-=self.dinf
        return y
    def at_z(self,z):
        w=wrightomega(z/2-1);q=w/(1+w);x=1/(1+w)
        near=q<self.cut
        out=np.empty((3,len(z)))
        out[:,near]=np.polynomial.polynomial.polyval(q[near],self.poly)
        if np.any(~near):out[:,~near]=coeff(x[~near],self.y(x[~near]),self.a,self.b,self.L)
        return out
    def scan(self,n):
        x=np.r_[np.geomspace(1e-8,.1,n),np.linspace(.1,.9,3*n//2),1-np.geomspace(.1,1e-6,n)]
        p,s,w=aux(x,self.y(x),self.a,self.b)[0]
        vh,zh,mh,dh,disc=horizon(self.a,self.b,self.e)
        Nr=(1+mh)/2;k=self.a*self.e-self.b*self.e**3
        Ch=-k*vh/2;end=1-2*Nr*Ch
        assert abs(p[-1]-end)<1e-5 and abs(s[-1]-end)<1e-5 and abs(w[-1]-1)<1e-5
        assert max(abs(np.array([p[0],s[0],w[0]])-1))<1e-7
        assert min(min(p),min(s),min(w),end)>0
        def span(q):return [float(min(q)),float(max(q))]
        return {'P0':span(p),'S0':span(s),'W0':span(w),'radial_speed2':span(p/s),
                'angular_speed2':span(p/w),'horizon_limits':[float(end),float(end),1.0],
                'infinity_limits':[1.,1.,1.],'samples':int(len(x))}

def evolve(op,dx):
    z=np.linspace(-180,220,round(400/dx)+1);h=z[1]-z[0]
    W,P,V=op.at_z(z);Pface=op.at_z((z[1:]+z[:-1])/2)[1]
    maxspeed=float(max(np.sqrt(P/W)));dt=.4*h
    assert dt/h*maxspeed<.9 and 100*maxspeed<min(200,200)
    assert min(W)>0 and min(P)>0
    # Conservative spatial flux; Dirichlet boundaries outside causal observation domain.
    def acc(u):
        out=np.zeros_like(u);fl=Pface*np.diff(u)/h
        out[1:-1]=(np.diff(fl)/h-V[1:-1]*u[1:-1])/W[1:-1]
        return out
    u=np.exp(-.5*((z-5)/2.5)**2)
    u[[0,-1]]=0
    prev=u+.5*dt*dt*acc(u) # zero initial time derivative
    obs=np.argmin(abs(z-20));steps=int(np.floor(100/dt))
    wave=np.empty(steps+1);wave[0]=u[obs]
    def energy(v,u):
        return .5*h*(np.sum(W*((v-u)/dt)**2)+np.sum(Pface*np.diff(v)*np.diff(u)/h**2)+np.sum(V*v*u))
    E0=energy(u,prev);assert E0>0
    maxdrift=0.
    for i in range(steps):
        nxt=2*u-prev+dt*dt*acc(u)
        if i%25==0 or i==steps-1:
            maxdrift=max(maxdrift,abs(energy(nxt,u)/E0-1))
        prev,u=u,nxt;wave[i+1]=u[obs]
    assert np.all(np.isfinite(wave))
    t=np.arange(steps+1)*dt
    assert maxdrift<1e-8
    return t,wave,maxspeed,float(maxdrift)

def fit(t,y,a,b):
    mask=(t>=a)&(t<=b)
    s=t[mask]-a;v=y[mask];scale=np.max(abs(v));v=v/scale
    def model(p):
        c,d,g,w=p
        return np.exp(-g*s)*(c*np.cos(w*s)+d*np.sin(w*s))
    p=least_squares(lambda q:model(q)-v,[v[0],.5,.09,.37],bounds=([-10,-10,0,.15],[10,10,.3,.65]),xtol=1e-11,ftol=1e-11,gtol=1e-11).x
    err=np.linalg.norm(model(p)-v)/np.linalg.norm(v)
    return {'window':[a,b],'omega_R':float(p[3]),'gamma':float(p[2]),'relative_rms':float(err)}

def run(bg):
    d=json.loads(Path(bg).read_text());ac=d['alpha_critical']
    # Exact Schwarzschild operator controls.
    controls=[]
    z=np.linspace(-20,100,500);w=wrightomega(z/2-1);r=2*(1+w);f=w/(1+w)
    for l in (2,3,4):
        o=Operator(ac,1,0,(l-1)*(l+2));W,P,V=o.at_z(z)
        err=float(max(abs(V-f*(l*(l+1)/r**2-6/r**3))))
        assert max(abs(W-1))<1e-8 and max(abs(P-1))<1e-8 and err<1e-8
        controls.append({'l':l,'potential_error':err})
    rows=[]
    cases=[{'alpha_horizon_units':ac,'beta':1.,'epsilon':0.}]+d['branches']
    for c in cases:
        a,b,e=[c[k] for k in ('alpha_horizon_units','beta','epsilon')]
        o=Operator(a,b,e,4);scan=o.scan(400);dense=o.scan(800)
        assert max(abs(np.array([scan[k] for k in ['P0','S0','W0']])-np.array([dense[k] for k in ['P0','S0','W0']] )).ravel())<1e-4
        runs=[]
        for dx in (.2,.1):
            t,y,s,ed=evolve(o,dx)
            fs=[fit(t,y,*win) for win in [(35,65),(45,75)]]
            runs.append({'dx':dx,'maxspeed_z':s,'fits':fs,'max_abs_wave':float(max(abs(y))),'last_window_peak_over_global_peak':float(max(abs(y[t>=90]))/max(abs(y))),'energy_max_relative_drift':ed})
        if e==0:
            for f,ref in [('omega_R',.37367),('gamma',.08896)]:
                assert abs(runs[-1]['fits'][-1][f]/ref-1)<.02,(f,runs)
                assert abs(runs[0]['fits'][-1][f]/runs[-1]['fits'][-1][f]-1)<.01
            assert runs[-1]['fits'][-1]['relative_rms']<.05
        r={'beta':b,'epsilon':e,'ADM_mass':float(o.M),'scan':scan,'dense_scan':dense,'evolution':runs}
        for f in runs[-1]['fits']:
            f['omega_R_M_ADM']=f['omega_R']*o.M;f['gamma_M_ADM']=f['gamma']*o.M
        print('case',b,e,'signs',dense['P0'],dense['S0'],dense['W0'],'speeds',dense['radial_speed2'],dense['angular_speed2'],'fits',runs[-1]['fits'],flush=True)
        assert runs[-1]['last_window_peak_over_global_peak']<.1
        if e==0 or (b==1 and e==.3):
            tt=np.arange(0,100,1.);r['waveform_fine']=[{'t':float(ti),'psi':float(vi)} for ti,vi in zip(tt,np.interp(tt,t,y))]
        rows.append(r)
    return {'checks_pass':True,'scope':'axial l>=2 positivity conditional on global signs; l=2 finite-time ringdown estimates','controls':controls,'cases':rows}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--background',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.background),indent=2,allow_nan=False)+'\n')
