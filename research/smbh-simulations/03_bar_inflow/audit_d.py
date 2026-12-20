"""Verificação reproduzível dos artefatos D1–D2; não executa simulações."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / "results"
def load(name):
    return json.loads((ROOT / (name + ".json")).read_text())
cart = [load("d_budget_"+str(n)) for n in (128,256,512)]
control = load("d_budget_128_control")
full = [x for x in cart if x["complete"]]
assert len(full) >= 2
assert control["complete"] and control["D_over_abs_gravity"] is None
assert all(abs(x[k]) < 1e-9 for x in full+[control]
           for k in ("exact_mass_closure_rel","exact_J_closure_rel"))
def frac_change(x,y):
    return abs(y-x)/abs(x)
polar = {k:load("d_polar"+k) for k in ("","_contact","_diode")}
for x in polar.values():
    assert len(x["kepler"]) == 2
    for row in x["kepler"]+x["bar"]:
        assert abs(row["mass_closure_rel"]) < 1e-9
        assert abs(row["J_closure_rel"]) < 1e-9
for k in ("_contact","_diode"):
    x=polar[k]
    assert x["kepler_gate"] and len(x["bar"]) == 4
    a,b=x["kepler"]
    assert all(r["radial_rms_Mach"]<.1 and r["azimuth_velocity_rms_rel"]<.02
               for r in (a,b))
    assert all(b[z]<=a[z]+1e-12 for z in ("radial_rms_Mach","azimuth_velocity_rms_rel"))
    assert all(r["periods"]==.5 for r in x["bar"])
    assert set((r["nr"],r["a_m"]) for r in x["bar"])=={(64,0.),(96,0.),(64,.04),(96,.04)}
    assert x["uniform_flux_test"]
    assert abs(x["shear_test"]["contact"][2]) < 1e-14
assert not polar[""]["kepler_gate"]
assert all(r["inner_M"]<0 for r in polar["_contact"]["bar"])
assert all(r["inner_M"]>=-1e-13 for r in polar["_diode"]["bar"])
a,b=full[-2:]
print(json.dumps({
    "completed_cartesian": [x["n"] for x in full],
    "cartesian_abs_D_over_T": [x["D_over_abs_gravity"] for x in full],
    "sink_fractional_change_last_two_complete":frac_change(a["sink_M_rate"],b["sink_M_rate"]),
    "cartesian_gate_demonstrated": bool(all(x["D_over_abs_gravity"]<.1 for x in (a,b)) and
        frac_change(a["sink_M_rate"],b["sink_M_rate"])<.1 and
        frac_change(a["face_M"],b["face_M"])<.1 and a["n"]>=384 and b["n"]>=512),
    "polar_kepler_hll":polar[""]["kepler_gate"],
    "polar_kepler_contact":polar["_contact"]["kepler_gate"],
    "polar_kepler_diode":polar["_diode"]["kepler_gate"],
    "polar_pilot_diode_budget_and_boundary_gate":True,
    "polar_late_physical_convergence_demonstrated":False,
    "note":"Short early pilots; no validation of general shocks or late physical accretion."
},indent=2))
