"""D5 audit, no promotion of uncompleted or nonconverged windows."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/"results"
def load(name):return json.loads((ROOT/(name+".json")).read_text())
def pair(n,al,window):
    b=load(f"d5_{n}_a{al}_bar");c=load(f"d5_{n}_a{al}_control")
    if window not in b["windows"] or window not in c["windows"]:return {"complete":False,"periods_reached":[b["periods_reached"],c["periods_reached"]]}
    a,d=b["windows"][window],c["windows"][window]
    assert a["complete"] and d["complete"] and a["window_time"]==d["window_time"]
    for x in (a,d):
        assert abs(x["mass_closure_rel"])<1e-9 and abs(x["J_closure_rel"])<1e-9 and x["inner_M"]>=-1e-12 and x["dissipation_global"]>=0
    diff={k:a[k]-d[k] for k in ("sink_M","inner_M","outer_M","outer_J","viscous_J","delta_M","delta_J","gravity_torque")}
    diff["removed_M"]=diff["sink_M"]+diff["inner_M"];diff["inward_M"]=-diff.pop("outer_M");diff["inward_J"]=-diff.pop("outer_J")
    return {"complete":True,"control_sink":d["sink_M"],"bar_sink":a["sink_M"],"excess":diff,
            "control_viscous_J":d["viscous_J"],"bar_viscous_J":a["viscous_J"],
            "floor_fraction_max":max(x["floor_M"]/x["initial_mass"] for x in (a,d)),
            "closure_max":max(abs(x[k]) for x in (a,d) for k in ("mass_closure_rel","J_closure_rel"))}
def main():
    val=load("d5_validation");assert val["pass"]
    out={"validation_pass":True,"order":val["order"],"coarse":{},"fine":{}}
    for al in ("0","0p1","1"):
        out["coarse"][al]={w:pair(98,al,w) for w in ("1.5-2.5","4-5")}
    for w in ("1.5-2.5","4-5"):out["fine"][w]=pair(196,"1",w)
    # Full inviscid result must reproduce all D4 budget fields exactly at 2.5.
    keys=("initial_mass","initial_J","delta_M","delta_J","outer_M","outer_J","inner_M","inner_J","gravity_torque","sink_M","sink_J","floor_M","mass_closure_rel","J_closure_rel")
    # Check physical fields exactly, closure formula adds zero viscous term.
    regression={}
    for m in ("control","bar"):
        a=load(f"d4_98_{m}");b=load(f"d5_98_a0_{m}")["windows"]["1.5-2.5"]
        regression[m]=all(a[k]==b[k] for k in keys)
    assert all(regression.values());out["D4_full_window_regression"]=regression
    for al in ("0p1","1"):
        for w in ("1.5-2.5","4-5"):
            a=out["coarse"][al][w];c=out["coarse"]["0"][w]
            if a["complete"] and c["complete"]:a["interaction_vs_alpha0"]={k:a["excess"][k]-c["excess"][k] for k in ("sink_M","removed_M","inward_M","delta_M")}
    # Fine alpha=1 comparison to fine inviscid D4 (early window).
    w="1.5-2.5";d4=load("d34_audit")["aligned_196"]["excess"];f=out["fine"][w]
    if f["complete"]:
        f["interaction_vs_alpha0"]={k:f["excess"][k]-d4["total_removed_M" if k=="removed_M" else k] for k in ("sink_M","removed_M","inward_M","delta_M")}
    gs={}
    for w in ("1.5-2.5","4-5"):
        a,b=out["coarse"]["1"][w],out["fine"][w]
        if not a["complete"] or not b["complete"]:gs[w]={"pass":False,"reason":"incomplete"};continue
        x,y=a["excess"],b["excess"];ks=("sink_M","removed_M","inward_M","gravity_torque")
        diffs={k:abs(x[k]-y[k])/abs(y[k]) if abs(y[k])>1e-15 else None for k in ks}
        gates={"positive_sink_and_total_removed":all(z["sink_M"]>0 and z["removed_M"]>0 for z in (x,y)),
            "positive_influx_negative_torque":all(z["inward_M"]>0 and z["gravity_torque"]<0 for z in (x,y)),
            "convergence":all(d is not None and d<.1 for d in diffs.values()),
            "floor":max(a["floor_fraction_max"],b["floor_fraction_max"])<1e-5}
        gs[w]={"relative_changes":diffs,"gates":gates,"pass":all(gates.values())}
    out["alpha1_promotion_gates"]=gs
    out["alpha0p1_convergence_demonstrated"]=False
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
