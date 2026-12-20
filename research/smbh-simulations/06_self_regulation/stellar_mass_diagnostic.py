"""Diagnóstico C: orçamento de massa e teste limite de reciclagem, sem calibrar EPS_STAR.
Reciclagem total de SN é um limite otimista, não um modelo calibrado.
t_rec = 1/(10 H0) ~ 1,4 Gyr (H0=70 km/s/Mpc, tempo dinâmico virial).
Não recicla ejecta AGN nem adiciona disco arbitrariamente para comparar com bojos.
"""
import json
from pathlib import Path
import numpy as np
import self_regulation as S
ROOT=Path(__file__).resolve().parent.parent

def main():
    rng=np.random.default_rng(2026); N=300
    sigma=10**rng.uniform(np.log10(60),np.log10(350),N)
    eps=10**rng.uniform(-4,-2,N); res={}
    for dt in [200000,100000]:
        rows={}
        for name,recycle,sn,mode in [('baseline',False,120,'momentum'),('no_SN_upper_bound',False,0,'momentum'),('recycle_SN_upper_bound',True,120,'momentum'),('no_AGN_control',False,120,'none'),('recycle_SN_no_AGN_control',True,120,'none')]:
            S.V_SN=sn
            o=S.run(sigma,eps,mode,np.random.default_rng(7),dt=dt,record_history=False,recycle_sn=recycle,audit_budget=True)
            b=o['budget']; inflow=b['inflow']
            closure=(o['mg']+o['ms']+o['mbh']-b['initial_bh']+b['reservoir']+b['lost_sn']+b['lost_agn']+b['radiated'])/inflow
            assert np.max(np.abs(closure-1))<1e-10
            a=S.analyze(sigma,eps,o)
            a['budget_median_fractions']={k:float(np.median(v/inflow)) for k,v in [('stars',o['ms']),('gas',o['mg']),('BH_growth',o['mbh']-b['initial_bh']),('SN_loss',b['lost_sn']),('AGN_loss',b['lost_agn']),('reservoir',b['reservoir']),('radiated',b['radiated'])]}
            a['max_mass_closure_error']=float(np.max(np.abs(closure-1)))
            rows[name]=a
            print(dt,name,a['median_MBH_over_Mstar'],a['dlogM_dlogeps'],a['budget_median_fractions'],flush=True)
        res[str(dt)]=rows
        (ROOT/'results/stellar_mass_diagnostic.json').write_text(json.dumps({"N":N,"recycle_tau_years":1.4e9,"runs":res},indent=2))
if __name__=='__main__':main()
