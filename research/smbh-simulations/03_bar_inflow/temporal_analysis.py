"""D6: fixed-window lag and out-of-sample audit, no tuning on holdout."""
import json
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[1] / "results"

def corr(x,y):
    return float(np.corrcoef(x,y)[0,1]) if np.std(x)>0 and np.std(y)>0 else None

def correlations(x,y,diff=False):
    if diff:
        x,y=np.r_[np.nan,np.diff(x)],np.r_[np.nan,np.diff(y)]
    idx=np.arange(11 if diff else 10,40)
    pairs=[(k,corr(x[idx-k],y[idx])) for k in range(-10,11)]
    valid=[p for p in pairs if p[1] is not None]
    best=max(valid,key=lambda p:(p[1],-abs(p[0]))) if valid else (None,None)
    return {"peak_lag":best[0],"peak_r":best[1],"all":dict(pairs)}

def linear(A,b,T,U,y):
    coef=np.linalg.lstsq(np.c_[np.ones(len(A)),A],b,rcond=None)[0]
    pred=lambda X:np.c_[np.ones(len(X)),X]@coef
    return {"train_rmse":float(np.sqrt(np.mean((pred(T)-b)**2))),
            "test_rmse":float(np.sqrt(np.mean((pred(U)-y)**2))),
            "coefficients":coef.tolist()}

def metrics(x,y,m):
    tr=np.arange(15,35); te=np.arange(35,50)
    fits={}
    for k in range(16):
        A=x[tr-k,None]; B=x[te-k,None]
        fits[k]=linear(A,y[tr],A,B,y[te])
    chosen=min(fits,key=lambda k:(fits[k]["train_rmse"],k))
    persistence=float(np.sqrt(np.mean((y[te-1]-y[te])**2)))
    state=np.c_[x,m]
    model=linear(state[tr],y[tr],state[tr],state[te],y[te])
    selected=fits[chosen]["test_rmse"]
    return {"levels":correlations(x,y),"differences":correlations(x,y,True),
            "selected_lag":chosen,"fits":fits,"persistence_test_rmse":persistence,
            "state_model":model,"selected_test_rmse":selected,
            "improved_10pct_both":bool(selected<=.9*fits[0]["test_rmse"] and selected<=.9*persistence)}

def inventory(d):
    r=d["rows"]
    return {"complete":d["complete"],"periods":d["periods_reached"],
            "mass_rel_max":max(abs(v["mass_closure_rel"]) for v in r),
            "J_rel_max":max(abs(v["J_closure_rel"]) for v in r),
            "min_inner_M":min(v["inner_M"] for v in r),
            "regression":d.get("regression")}

def load_pair(n,a):
    ds=[json.loads((BASE/f"d6_{n}_a{a}_{kind}.json").read_text()) for kind in ["bar","control"]]
    result={"runs":[inventory(d) for d in ds]}
    # Incomplete scenarios must never enter the pre-registered analysis.
    if not all(d["complete"] and len(d["rows"])==50 for d in ds):
        result["status"]="incomplete";return result
    assert all(np.allclose([v["t0_periods"] for v in d["rows"]],np.arange(50)*.1) for d in ds)
    def delta(key):
        return np.array([v[key] for v in ds[0]["rows"]])-np.array([v[key] for v in ds[1]["rows"]])
    x=-delta("outer_M")/.1;y=delta("sink_M")/.1;z=delta("inner_M")/.1;m=delta("initial_mass")
    ledger=delta("delta_M")-.1*(x-y-z)-delta("floor_M")
    result.update(status="complete",paired_ledger_max_abs=float(max(abs(ledger))), 
                  primary=metrics(x,y,m),secondary=metrics(x,y+z,m),
                  time_series={"x":x.tolist(),"sink_excess":y.tolist(),"total_removed_excess":(y+z).tolist(),"mass_excess_initial":m.tolist()})
    return result

def synthetic():
    rng=np.random.default_rng(731);x=rng.normal(size=50);y=np.r_[np.zeros(4),2*x[:-4]]+.01*rng.normal(size=50)
    r=metrics(x,y,np.zeros(50));lead=np.r_[x[4:],np.zeros(4)]
    assert r["levels"]["peak_lag"]==r["differences"]["peak_lag"]==r["selected_lag"]==4
    assert correlations(x,lead)["peak_lag"]==-4
    assert r["improved_10pct_both"]
    return {"known_lag":4,"selected_lag":r["selected_lag"],"known_lead":-4,"estimated_lead":correlations(x,lead)["peak_lag"],"pass":True}

def gates(pair):
    if not all(p["status"]=="complete" for p in pair):
        return {"status":"incomplete; not evaluated","pass":False}
    vals=[p["primary"] for p in pair]
    peaks=lambda k:[v[k]["peak_lag"] for v in vals]
    positive=lambda l:all(v is not None and 0<v<10 for v in l)
    pp,dd=peaks("levels"),peaks("differences")
    ss=[v["selected_lag"] for v in vals]
    comparable=lambda l:positive(l) and max(l)-min(l)<=2
    checks={"positive_interior_levels_and_agreement":comparable(pp),
            "positive_interior_differences_and_agreement":comparable(dd),
            "positive_training_lag_and_agreement":all(v>0 for v in ss) and max(ss)-min(ss)<=2,
            "holdout_10pct_vs_both":all(v["improved_10pct_both"] for v in vals),
            "secondary_same_positive_sign":all((p["secondary"]["levels"]["peak_lag"] or 0)>0 and (p["secondary"]["differences"]["peak_lag"] or 0)>0 and p["secondary"]["selected_lag"]>0 for p in pair),
            "conservation_and_regression": all(r["mass_rel_max"]<1e-9 and r["J_rel_max"]<1e-9 and r["min_inner_M"]>=-1e-12 and r["regression"] and r["regression"]["final_state_bitwise"] is True and all(r["regression"][k]["pass"] for k in ["1.5-2.5","4-5"]) for p in pair for r in p["runs"])}
    return {"checks":checks,"pass":all(checks.values()),"status":"supported" if all(checks.values()) else "inconclusive"}
if __name__=="__main__":
    synth=synthetic()
    cases={f"{n}_a{a}":load_pair(n,a) for n,a in [(98,"0"),(98,"0p1"),(98,"1"),(196,"1")]}
    result={"synthetic":synth,"lag_unit_periods":.1,"cases":cases,"alpha1_gates":gates([cases["98_a1"],cases["196_a1"]])}
    (BASE/"d6_audit.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps(result["alpha1_gates"]))
    for k,p in cases.items():
        print(k,p["status"])
        if p["status"]=="complete":
            for target in ["primary","secondary"]:
                v=p[target];print(target,"peaks",v["levels"]["peak_lag"],v["differences"]["peak_lag"],"chosen",v["selected_lag"],"test RMSE",v["selected_test_rmse"],v["fits"][0]["test_rmse"],v["persistence_test_rmse"])
