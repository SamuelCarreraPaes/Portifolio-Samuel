"""Verify D3/D4 evidence and scientific gates from full-period artifacts."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/"results"
def load(k): return json.loads((ROOT/(k+".json")).read_text())
def diff(a,b):
    return abs(a-b)/abs(b) if abs(b)>1e-15 else None
def strip(d):
    for x in d["runs"]: x.pop("elapsed",None)
    return d
def pair(prefix):
    b=load(prefix+"_bar");a=load(prefix+"_control")
    if not (a["complete"] and b["complete"]):return {"complete":False,"periods":[a["periods_reached"],b["periods_reached"]]}
    assert abs(a["am"])<1e-14 and abs(b["am"]-.04)<1e-14
    for x in (a,b):
        assert x["periods_reached"]==2.5 and abs(x["sink_face"]-.06)<1e-12 and abs(x["cut_face"]-.30)<1e-12
        assert abs(x["window_time"]-2*3.141592653589793*1.2)<1e-12
        assert abs(x["mass_closure_rel"])<1e-9 and abs(x["J_closure_rel"])<1e-9
        assert x["inner_M"]>=-1e-12
    d={k:b[k]-a[k] for k in ("sink_M","inner_M","delta_M","delta_J","gravity_torque","outer_M","outer_J")}
    d["inward_M"]=-d.pop("outer_M"); d["inward_J"]=-d.pop("outer_J")
    d["total_removed_M"]=d["sink_M"]+d["inner_M"]
    return {"complete":True,"excess":d,"control_sink":a["sink_M"],"bar_sink":b["sink_M"],
            "floor_fraction_max":max(x["floor_M"]/x["initial_mass"] for x in (a,b)),
            "closure_max":max(abs(x[k]) for x in (a,b) for k in ("mass_closure_rel","J_closure_rel"))}

def main():
    flux=load("d3_flux");disk=load("d3_disk")
    regression=all(strip(load("d3_"+x))==strip(load("d3_"+x+"_after")) for x in ("flux","disk"))
    perf=load("d4_perf_after")
    assert flux["pass"] and disk["pass"] and regression and perf["bitwise_equal"]
    a,b,c=pair("d4_98"),pair("d4_196"),pair("d4b_99")
    out={"D3_pass":True,"D3_flux_runs":len(flux["runs"]),"D3_disk_runs":len(disk["runs"]),"D3_regression_bitwise_metrics":regression,
         "performance_fixture_bitwise":perf["bitwise_equal"],"rhs_median_speedup":perf["speedup"],
         "aligned_98":a,"aligned_196":b,"boundary_99":c}
    if a["complete"] and b["complete"]:
        x,y=a["excess"],b["excess"]; keys=("sink_M","inward_M","gravity_torque","inward_J")
        changes={k:diff(x[k],y[k]) for k in keys}
        gates={"positive_sink_excess":x["sink_M"]>0 and y["sink_M"]>0,
               "positive_inward_M":x["inward_M"]>0 and y["inward_M"]>0,
               "negative_torque":x["gravity_torque"]<0 and y["gravity_torque"]<0,
               "convergence_10pct":all(z is not None and z<.1 for z in changes.values()),
               "floor":max(a["floor_fraction_max"],b["floor_fraction_max"])<1e-5}
        out.update(D4_relative_changes=changes,D4_gates=gates,D4_pass=all(gates.values()))
    else: out["D4_pass"]=False
    if a["complete"] and c["complete"]:
        x,y=a["excess"],c["excess"]
        changes={k:diff(y[k],x[k]) for k in ("sink_M","total_removed_M","inward_M","gravity_torque","inward_J")}
        out["D4b_relative_changes"]=changes
        out["D4b_center_dependence"]=any(changes[k] is None or changes[k]>.1 or x[k]*y[k]<0 for k in ("sink_M","total_removed_M"))
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
