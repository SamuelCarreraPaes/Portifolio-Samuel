"""Kerr equatorial finite-source/common-static-receiver arrival delays."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq

RS,RO=12.,16.

def crit(a,s):
    r=2*(1+np.cos((2/3)*np.arccos(-s*a)))
    return r,a+s*r**1.5

def integ(a,s,rt,tol):
    D0=rt*rt-2*rt+a*a
    u=s*rt*rt/(np.sqrt(D0)+s*a);b=a+u
    w0=2/rt*(rt**1.5-abs(u))*(rt**1.5+abs(u))
    assert w0>0,(a,s,rt,w0)
    def one(R,k):
        def fn(x):
            r=rt+x*x;D=r*r-2*r+a*a;P=r*r-a*u
            w=w0+3*rt*x*x+x**4
            top=u+a*P/D if k==0 else (r*r+a*a)*P/D+a*u
            return 2*top/np.sqrt(r*w)
        return quad(fn,0,np.sqrt(R-rt),epsabs=tol,epsrel=tol,limit=300)[0]
    return b,one(RS,0)+one(RO,0),one(RS,1)+one(RO,1)

def shoot(a,s,target,tol):
    rc,bc=crit(a,s)
    rt=brentq(lambda r:s*integ(a,s,r,tol)[1]-target,rc+1e-7,RS-1e-9,xtol=3e-14,rtol=1e-14)
    b,p,t=integ(a,s,rt,tol)
    return rt,b,p,t

def ode(a,b,tol):
    u=b-a
    def F(r):return 1+(a*a-b*b)/r**2+2*u*u/r**3
    def rhs(_,y):
        r,v,t,phi=y;P=r*r-a*u;D=r*r-2*r+a*a
        return [v,(b*b-a*a)/r**3-3*u*u/r**4,((r*r+a*a)*P/D+a*u)/r**2,(u+a*P/D)/r**2]
    def out(_,y):return y[0]-RO
    out.terminal=True;out.direction=1
    def horizon(_,y):return y[0]-(1+np.sqrt(1-a*a)+1e-5)
    horizon.terminal=True;horizon.direction=-1
    y=[RS,-np.sqrt(F(RS)),0.,0.]
    sol=solve_ivp(rhs,[0,400],y,method='DOP853',rtol=tol,atol=tol*.02,max_step=.1,events=[out,horizon])
    assert sol.success and len(sol.t_events[0])==1 and len(sol.t_events[1])==0
    r,v,t,p=sol.y;con=float(max(abs(v*v-F(r))))
    return {'time':float(t[-1]),'phi':float(p[-1]),'r_final':float(r[-1]),
            'constraint':con,'affine':float(sol.t[-1]),'r_min_sampled':float(min(r))}

def run(baseline):
    fac=float(np.sqrt(1-2/RO));out=[]
    for a in (0.,.5,.9,.99):
        c={'spin':a,'clock_factor':fac,'branches':{}}
        for s,start,key in [(1,np.pi/2,'positive'),(-1,3*np.pi/2,'negative')]:
            rc,bc=crit(a,s);rows=[]
            for n in range(7 if a in (.9,.99) and s==1 else 3):
                angle=start+2*np.pi*n
                rt,b,p,t=shoot(a,s,angle,1e-12)
                _,_,p0,t0=shoot(a,s,angle,1e-9)
                f=ode(a,b,1e-12);o=ode(a,b,1e-10)
                e=float(abs(f['phi']-s*angle));et=float(abs(f['time']/t-1));ec=float(abs(o['time']/f['time']-1));eq=float(abs(t0/t-1))
                assert max(f['constraint'],o['constraint'])<1e-8
                assert e<.003 and max(et,ec,eq)<.001,(a,s,n,e,et,ec,eq)
                row={'n':n,'turn':float(rt),'b':float(b),'target_phi':float(s*angle),'quad_phi':float(p),'quad_time':float(t),
                     'quad_angle_error':float(abs(p-s*angle)),'quad_time_refinement':eq,'fine':f,'coarse':o,
                     'ode_angle_error':e,'ode_time_rel_error':et,'ode_time_refinement':ec}
                if a==0:
                    ref=baseline['branches'][key]['rows'][n]['quad_time']
                    assert abs(t/ref-1)<1e-7
                    row['g3a_relative_error']=float(abs(t/ref-1))
                rows.append(row)
            dt=np.diff([r['quad_time'] for r in rows]);pred=2*np.pi*abs(bc);dev=float(abs(dt[1]/pred-1))
            original_gate=(dev<.02) if a<=.9 else None
            extended_gate=(float(abs(dt[-1]/pred-1))<.02) if len(rows)>3 else None
            c['branches'][key]={'critical_r':float(rc),'critical_b':float(bc),'rows':rows,'coordinate_increment':dt.tolist(),
                                'proper_increment':(fac*dt).tolist(),'critical_coordinate_period':float(pred),'original_n2_n1_rel_deviation':dev,'original_asymptotic_gate':original_gate,
                                'extension_n6_n5_rel_deviation':float(abs(dt[-1]/pred-1)) if len(rows)>3 else None,
                                'extension_asymptotic_gate':extended_gate}
            print('spin',a,key,'times',[r['quad_time'] for r in rows],'proper increments',(dt*fac).tolist(),'original limiting period dev',dev,'original gate',original_gate,'extension gate',extended_gate,flush=True)
        first=min(b['rows'][0]['quad_time'] for b in c['branches'].values())
        for br in c['branches'].values():
            for r in br['rows']:r['receiver_proper_delay_from_first']=(r['quad_time']-first)*fac
        c['asymptotic_proper_period_ratio_positive_over_negative']=abs(c['branches']['positive']['critical_b']/c['branches']['negative']['critical_b'])
        out.append(c)
    return {'units':'G=c=M=E=1; static equatorial receiver clock','numerical_checks_pass':True,'original_asymptotic_checks_pass':all(b['original_asymptotic_gate'] is not False for a in out for b in a['branches'].values()),'extension_asymptotic_checks_pass':all(b['extension_asymptotic_gate'] is not False for a in out for b in a['branches'].values()),'cases':out}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);p.add_argument('--baseline',default='results/g3a_arrival_delay.json');a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(json.loads(Path(a.baseline).read_text())),indent=2,allow_nan=False)+'\n')
