"""C3: teste de separação temporal, com controles pareados e atraso pré-registrado."""
import json
from pathlib import Path
import numpy as np
import multi_reservoir as M
ROOT=Path(__file__).resolve().parent.parent
def main():
    rng=np.random.default_rng(2026); n=300
    sigma=10**rng.uniform(np.log10(60),np.log10(350),n)
    eps=10**rng.uniform(-4,-2,n)
    delays=[0.,.25e9,.75e9,3e9]; sc=[]; d=[]
    for t in delays:
        for active in (True,False):
            sc.append((f"{t/1e9:g}Gyr_"+("AGN" if active else "noAGN"),active,1.,1.,True,True,False))
            d.append(t)
    result={"N":n,"delays_years":delays,"runs":{}}
    for dt in (200000,100000):
        rows,_=M.run(sigma,eps,dt,sc,d)
        ref=json.loads((ROOT/"results/multi_reservoir.json").read_text())["runs"][str(dt)]["fountain"]
        for key in ("median_bulge_residual_KH13_dex","norm_at_200","dlogM_dlogeps"):
            assert np.isclose(rows["0Gyr_AGN"][key],ref[key],rtol=1e-10)
        for t in delays:
            name=f"{t/1e9:g}Gyr_"
            a=rows[name+"AGN"]; c=rows[name+"noAGN"]
            a["thermostat_gate"]=bool(a["dlogM_dlogeps"]<=.5*c["dlogM_dlogeps"])
            a["observational_band_gate"]=bool(abs(a["median_bulge_residual_KH13_dex"])<=.29 and abs(a["sigma_norm_residual_KH13_dex"])<=.29)
        result["runs"][str(dt)]=rows
        (ROOT/"results/preassembly_test.json").write_text(json.dumps(result,indent=2))
    for key,r in result["runs"]["100000"].items():
        old=result["runs"]["200000"][key]
        r["time_step_stable"]=bool(max(abs(np.log10(r["norm_at_200"]/old["norm_at_200"])),abs(r["scatter_dex"]-old["scatter_dex"]),abs(r["median_bulge_residual_KH13_dex"]-old["median_bulge_residual_KH13_dex"]))<=.1)
    (ROOT/"results/preassembly_test.json").write_text(json.dumps(result,indent=2))
if __name__=="__main__":main()
