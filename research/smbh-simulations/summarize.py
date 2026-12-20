"""Le os JSONs em results/ e imprime a tabela-resumo usada no RELATORIO.md."""
import json
import os

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def load(name):
    p = os.path.join(R, name)
    return json.load(open(p)) if os.path.exists(p) else None


def main():
    lt = load("lt_validation.json")
    if lt:
        circ = [c for c in lt["cases"] if c["e"] == 0]
        print(f"[01] LT: erro max (circulares) = {max(abs(c['rel_error']) for c in circ):.2e}; "
              f"(excentricas) = {max(abs(c['rel_error']) for c in lt['cases'] if c['e'] > 0):.2e}")
    hv = load("hydro_validation.json")
    if hv:
        print(f"[02] Sod L1: {[round(x['L1_rho'], 5) for x in hv['sod']]} ordens {[round(o, 2) for o in hv['sod_orders']]}; "
              f"Sedov expoente {hv['sedov']['slope']:.4f}, dE/E {hv['sedov']['energy_rel_change']:.1e}; "
              f"hidrostatico Mach max {hv['hydrostatic']['mach_history'][-1][1]:.1e}")
    bf = load("bar_inflow_fit.json")
    if bf:
        print(f"[03] Mdot ~ a_m^k: bruto {bf['mdot_power_law_index_raw']:.3f}, "
              f"descontado {bf['mdot_power_law_index_control_subtracted']:.3f}")
    bc = load("bar_budget_convergence.json")
    if bc:
        for x in bc:
            print(f"     budget n={x['n']} a_m={x['a_m']} w={x['w_phys']}: massa {x['mass_residual_rel']:+.3f}, "
                  f"torque numerico/gravitacional {x['J_numerical_torque_over_grav_torque']:.2f}")
    fg = load("feedback_geometry.json")
    if fg:
        for n, res in fg.items():
            for mode, d in res.items():
                print(f"[04] n={n} {mode:8s} f_couple(r<0.3)={d['f_couple_R0.3']:.3f} f_couple(r<0.5)={d['f_couple_R0.5']:.3f} "
                      f"f_escape={d['f_escape']:.3f} dlnK={d['dlnK_core']:.3f} sigma_v={d['sigma_v_R0.5']:.3f} "
                      f"fecho={d['energy_closure']:.4f}")
    h1 = load("h1_alignment.json")
    if h1:
        for lab in ("isotropico", "alinhado"):
            d = h1[lab]
            print(f"[05a] {lab}: verdade {d['truth']} | corrigido a={d['correct']['alpha']['median']:.3f} "
                  f"b={d['correct']['beta']['median']:.3f} | ingenuo a={d['naive']['alpha']['median']:.3f} "
                  f"b={d['naive']['beta']['median']:.3f}")
        print("      cobertura:", h1["coverage_68"])
    h2 = load("h2_kinematics.json")
    if h2:
        for k, d in h2.items():
            if k.startswith("N"):
                print(f"[05b] {k}: verdade {d['truth']['gamma']:+.2f} | ingenuo {d['naive_gamma']['median']:+.3f} | "
                      f"corrigido {d['correct_gamma']['median']:+.3f} "
                      f"[{d['correct_gamma']['lo']:+.3f},{d['correct_gamma']['hi']:+.3f}]")
        print("      cobertura:", h2["coverage_N400"])


if __name__ == "__main__":
    main()
