"""C2: experimento controlado de circulação de gás, não modelo cosmológico calibrado."""
import json
from pathlib import Path
import numpy as np
import self_regulation as S
ROOT = Path(__file__).resolve().parent.parent
# name, mode, v_launch/sigma, return timescale in t200, SN bound, AGN bound allowed, disk
SCENARIOS = [
    ("legacy", True, 1., 1., False, False, False),
    ("legacy_no_agn", False, 1., 1., False, False, False),
    ("fountain", True, 1., 1., True, True, False),
    ("fast_return", True, 1., .1, True, True, False),
    ("slow_return", True, 1., 3., True, True, False),
    ("launch_3sigma", True, 3., 1., True, True, False),
    ("launch_6sigma", True, 6., 1., True, True, False),
    ("fountain_disk", True, 1., 1., True, True, True),
    ("no_agn_fountain_disk", False, 1., 1., True, True, True),
    ("sn_only_fountain", True, 1., 1., True, False, False),
]
def advance(gas, mg_in, star, wind, acc, agn, dt):
    """Aplica simultaneamente sumidouros não negativos ao orçamento disponível."""
    avail = gas + mg_in
    sink = (star+wind+acc+agn)*dt
    scale = np.minimum(1.,avail/np.maximum(sink,1e-30))
    star,wind,acc,agn = [x*dt*scale for x in (star,wind,acc,agn)]
    return np.maximum(avail-star-wind-acc-agn,0.),star,wind,acc,agn

def test_advance():
    g=np.array([2.,3.,4.]); z=np.zeros(3)
    out=advance(g,z,np.array([0.,1.,2.]),np.array([0.,2.,3.]),z,z,1.)
    assert np.allclose(out[0],[2,0,0])
    assert np.allclose(sum(out),g)
    assert all(np.all(x>=0) for x in out)

def run(sigma, eps, dt, scenarios=SCENARIOS, delays=None):
    n=len(sigma); shape=(len(scenarios),n)
    delay=np.zeros((len(scenarios),1)) if delays is None else np.asarray(delays,dtype=float)[:,None]
    assert delay.shape==(len(scenarios),1) and np.all(delay>=0)
    active, launch,tau,sn_bound,agn_allowed,disk=[np.array([x[i] for x in scenarios])[:,None] for i in range(1,7)]
    radius=2*(sigma/200)
    td=radius*3.086e16/sigma/S.YR
    mh=1e12*(sigma/150)**3
    H0=70*S.KMS/(1e3*3.086e21)
    r200=(S.G_CGS*mh*S.MSUN/(100*H0**2))**(1/3)/3.086e21
    t200=1/(10*H0*S.YR)
    escape=2*sigma*np.sqrt(1+np.log(r200/radius))
    agn_bound=agn_allowed & (launch*sigma<escape)
    td_disk=(.04*r200/np.sqrt(2))*3.086e16/(np.sqrt(2)*sigma)/S.YR
    eta=(S.V_SN/sigma)**2
    rng=np.random.default_rng(7)
    initial=1e5*10**rng.normal(0,.3,n)
    bh=np.broadcast_to(initial,shape).copy()
    g,gd,stars,sd,cgm,cgmd,loss,radiated,inflow,energy=[np.zeros(shape) for _ in range(10)]
    lx=np.zeros(n); ly=np.zeros(n)
    min_mass=0.
    for k in range(int(S.T_END/dt)):
        lx += -lx*dt/1e8+.5*np.sqrt(2*dt/1e8)*rng.normal(size=n)
        ly += -ly*dt/1e7+np.sqrt(2*dt/1e7)*rng.normal(size=n)
        f=np.exp(lx*np.log(10)-.5*(.5*np.log(10))**2)
        noise=np.exp(ly*np.log(10)-.5*np.log(10)**2)
        inc=S.F_BULGE*S.F_B*mh/S.TAU_IN*np.exp(-k*dt/S.TAU_IN)*f*dt
        # Same numerical ordering as legacy: rates from cold gas before returning CGM.
        sfr=S.EPS_STAR*g/td
        sf_disk=S.EPS_STAR*gd/td_disk
        acc=np.minimum(eps*g/td*noise,S.mdot_edd(bh))
        acc=np.where(k*dt>=delay,acc,0.)
        wind=active*S.EPS_R*acc*S.C/(launch*sigma*S.KMS)
        ret=np.minimum(cgm,cgm*dt/(tau*t200))
        retd=np.minimum(cgmd,cgmd*dt/(tau*t200))
        cgm-=ret; cgmd-=retd
        g,ds,dw,db,da=advance(g,inc+ret,(1-S.R_RET)*sfr,eta*sfr,acc,wind,dt)
        gd,dsd,dwd,_,_=advance(gd,inc*disk+retd,(1-S.R_RET)*sf_disk,eta*sf_disk,0.,0.,dt)
        stars+=ds; sd+=dsd; bh+=(1-S.EPS_R)*db
        cgm+=sn_bound*dw+agn_bound*da
        cgmd+=sn_bound*dwd
        loss+=(~sn_bound)*(dw+dwd)+(~agn_bound)*da
        radiated+=S.EPS_R*db
        energy+=S.EPS_R*db*S.MSUN*S.C**2
        inflow+=inc*(1+disk)
        if k%1000==0:
            min_mass=min(min_mass,float(min(x.min() for x in (g,gd,stars,sd,bh,cgm,cgmd,loss))))
    closure=(g+gd+stars+sd+bh-initial+cgm+cgmd+loss+radiated)/inflow-1
    max_error=np.max(np.abs(closure),axis=1)
    assert max(max_error)<1e-10 and min_mass>=0.
    rows={}
    for i,s in enumerate(scenarios):
        stats=S.analyze(sigma,eps,{"mbh":bh[i],"ms":stars[i]})
        ref=.0049*(stars[i]/1e11)**.14*stars[i]
        resid=np.log10(bh[i]/ref)
        stats.update({"median_bulge_residual_KH13_dex":float(np.median(resid)),
                      "bulge_residual_scatter_dex":float(np.std(resid)),
                      "sigma_norm_residual_KH13_dex":float(np.log10(stats["norm_at_200"]/S.kh13(200))),
                      "median_total_stellar_ratio":float(np.median(bh[i]/(stars[i]+sd[i]))),
                      "median_bulge_mass":float(np.median(stars[i])),
                      "median_disk_mass":float(np.median(sd[i])),
                      "max_mass_closure_error":float(max_error[i]),
                      "potential_agn_bound_fraction_of_galaxies":float(agn_bound[i].mean()),
                      "median_final_cgm_fraction":float(np.median((cgm[i]+cgmd[i])/inflow[i])),
                      "median_escape_fraction":float(np.median(loss[i]/inflow[i])),
                      "median_radiated_energy_erg":float(np.median(energy[i]))})
        rows[s[0]]=stats
        print(dt,s[0],f"BH/bojo={100*stats['median_MBH_over_Mstar']:.3f}% residual={stats['median_bulge_residual_KH13_dex']:.3f} dex M200={stats['norm_at_200']:.3e} sensitivity={stats['dlogM_dlogeps']:.3f}",flush=True)
    return rows,{"t200_years":t200,"escape_sigma_min_max":[float(np.min(escape/sigma)),float(np.max(escape/sigma))],"minimum_mass":min_mass}

def main():
    test_advance()
    rng=np.random.default_rng(2026); n=300
    sigma=10**rng.uniform(np.log10(60),np.log10(350),n)
    eps=10**rng.uniform(-4,-2,n)
    result={"N":n,"scenarios":SCENARIOS,"runs":{}}
    reference=json.loads((ROOT/"results/stellar_mass_diagnostic.json").read_text())
    for dt in (200000,100000):
        rows,meta=run(sigma,eps,dt)
        for key,old in (("legacy","baseline"),("legacy_no_agn","no_AGN_control")):
            for metric in ("norm_at_200","dlogM_dlogeps","median_MBH_over_Mstar"):
                assert np.isclose(rows[key][metric],reference["runs"][str(dt)][old][metric],rtol=1e-10), (dt,key,metric,rows[key][metric])
        result["runs"][str(dt)]=rows
        result["meta"]=meta
        (ROOT/"results/multi_reservoir.json").write_text(json.dumps(result,indent=2))
    # Strict paired, same-architecture control only for fountain_disk.
    for k,r in result["runs"]["100000"].items():
        old=result["runs"]["200000"][k]
        stable=max(abs(np.log10(r["norm_at_200"]/old["norm_at_200"])),abs(r["scatter_dex"]-old["scatter_dex"]),abs(r["median_bulge_residual_KH13_dex"]-old["median_bulge_residual_KH13_dex"]))<=.1
        r["time_step_stable"]=bool(stable)
        r["observational_band_gate"]=bool(abs(r["median_bulge_residual_KH13_dex"])<=.29 and abs(r["sigma_norm_residual_KH13_dex"])<=.29)
        r["matched_thermostat_gate"]=bool(r["dlogM_dlogeps"]<=.5*result["runs"]["100000"]["no_agn_fountain_disk"]["dlogM_dlogeps"]) if k=="fountain_disk" else None
    (ROOT/"results/multi_reservoir.json").write_text(json.dumps(result,indent=2))
if __name__=="__main__":main()
