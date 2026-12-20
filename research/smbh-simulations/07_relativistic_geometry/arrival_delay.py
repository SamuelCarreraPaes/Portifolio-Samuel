"""Finite-source finite-static-receiver Schwarzschild null arrival time benchmark."""
import argparse,json
from pathlib import Path
import numpy as np
from scipy.integrate import quad,solve_ivp
from scipy.optimize import brentq

RS,RO=12.,16.

def integrals(m,rt,tol):
    b=rt/np.sqrt(1-2*m/rt)
    def one(R,kind):
        def f(s):
            r=rt+s*s
            # cubic divided difference; exact zero at rt
            w=2*rt*rt*(rt-3*m)/(rt-2*m)+3*rt*s*s+s**4
            if kind=='angle':return 2*b/(np.sqrt(r)*np.sqrt(w))
            return 2*r**1.5/((1-2*m/r)*np.sqrt(w))
        return quad(f,0,np.sqrt(R-rt),epsabs=tol,epsrel=tol,limit=200)[0]
    return b,one(RS,'angle')+one(RO,'angle'),one(RS,'time')+one(RO,'time')

def shoot(m,target,tol):
    lo=3*m+1e-7 if m else 1e-5
    rt=brentq(lambda r:integrals(m,r,tol)[1]-target,lo,RS-1e-9,xtol=3e-14,rtol=1e-14)
    b,ang,t=integrals(m,rt,tol)
    return rt,b,ang,t

def ode(m,b,sgn,tol):
    def f(_,y):
        r,v,t,p=y
        return [v,b*b*(r-3*m)/r**4,1/(1-2*m/r),sgn*b/r**2]
    y=[RS,-np.sqrt(1-b*b*(1-2*m/RS)/RS**2),0.,0.]
    def stop(_,y):return y[0]-RO
    stop.terminal=True;stop.direction=1
    s=solve_ivp(f,(0,400),y,rtol=tol,atol=tol*.02,max_step=.10,method='DOP853',events=stop)
    assert s.success and len(s.t_events[0])==1
    r,v,t,phi=s.y
    con=float(np.max(abs(v*v-(1-b*b*(1-2*m/r)/r**2))))
    return {'time':float(t[-1]),'phi':float(phi[-1]),'r_final':float(r[-1]),
            'constraint':con,'affine':float(s.t[-1])}

def run():
    rt,b,ang,t=shoot(0,np.pi/2,1e-12)
    flat=ode(0,b,1,1e-12)
    assert max(abs(t-20),abs(rt-9.6),abs(flat['time']-20),abs(flat['phi']-np.pi/2))<1e-7
    result={'flat':{'turn':rt,'time':t,'ode':flat},'branches':{},'clock_factor':float(np.sqrt(1-2/RO))}
    for sgn,start,label in [(1,np.pi/2,'positive'),(-1,3*np.pi/2,'negative')]:
        rows=[]
        for n in range(3):
            target=start+2*np.pi*n
            rt,b,ang,t=shoot(1,target,1e-12)
            rt0,b0,ang0,t0=shoot(1,target,1e-9)
            coarse=ode(1,b,sgn,1e-10);fine=ode(1,b,sgn,1e-12)
            angle_error=abs(fine['phi']-sgn*target)
            t_error=abs(fine['time']/t-1)
            convergence=abs(coarse['time']/fine['time']-1)
            assert max(fine['constraint'],coarse['constraint'])<1e-8
            assert angle_error<.003 and max(t_error,convergence,abs(t0/t-1))<.001,(label,n,angle_error,t_error,convergence)
            rows.append({'n':n,'target_phi':float(sgn*target),'turn':float(rt),'b':float(b),'quad_time':float(t),
                         'quad_angle_error':float(abs(ang-target)),'quad_refinement_time_rel':float(abs(t0/t-1)),
                         'fine':fine,'coarse':coarse,'ode_angle_error':float(angle_error),'ode_time_rel_error':float(t_error),
                         'ode_refinement_time_rel':float(convergence)})
        times=np.array([v['quad_time'] for v in rows]);dt=np.diff(times);predict=6*np.pi*np.sqrt(3)
        err=abs(dt[-1]/predict-1);assert err<.005,(label,err)
        result['branches'][label]={'rows':rows,'coordinate_increment':dt.tolist(),
                                    'receiver_proper_increment':(dt*result['clock_factor']).tolist(),
                                    'asymptotic_coordinate_period':float(predict),
                                    'last_increment_rel_error':float(err)}
        print(label,'coordinate times',times.tolist(),'coordinate increments',dt.tolist(),'last rel err',err,flush=True)
    first=result['branches']['positive']['rows'][0]['quad_time']
    for branch in result['branches'].values():
        for row in branch['rows']:
            row['receiver_proper_delay_from_first']=(row['quad_time']-first)*result['clock_factor']
    result['checks_pass']=True;return result
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(),indent=2,allow_nan=False)+'\n')
