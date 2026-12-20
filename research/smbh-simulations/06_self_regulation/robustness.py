"""
Robustez do modulo 06: o sinal do termostato (M_BH insensivel a eps_BH com
feedback, proporcional sem feedback) sobrevive a variacoes dos parametros que
NAO foram calibrados (vento de SN, fracao de gas no bojo, eficiencia estelar,
massa da semente)? Cada parametro e variado por fator 2-4 para cima e para baixo.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import self_regulation as S  # noqa: E402

VARIATIONS = [("base", {}), ("V_SN", {"V_SN": 60.0}), ("V_SN", {"V_SN": 240.0}),
              ("F_BULGE", {"F_BULGE": 0.05}), ("F_BULGE", {"F_BULGE": 0.4}),
              ("EPS_STAR", {"EPS_STAR": 0.005}), ("EPS_STAR", {"EPS_STAR": 0.08}),
              ("seed", {"seed": 1e3})]


def main():
    rng = np.random.default_rng(2026)
    N = 300
    sigma = 10 ** rng.uniform(np.log10(60), np.log10(350), N)
    eps_bh = 10 ** rng.uniform(-4, -2, N)
    base = {k: getattr(S, k) for k in ("V_SN", "F_BULGE", "EPS_STAR")}
    rows = []
    for name, ch in VARIATIONS:
        for k, v in base.items():
            setattr(S, k, v)
        seed = ch.get("seed", 1e5)
        for k, v in ch.items():
            if k != "seed":
                setattr(S, k, v)
        row = dict(variation=name, change=ch)
        for mode in ("none", "momentum"):
            a = S.analyze(sigma, eps_bh, S.run(sigma, eps_bh, mode, np.random.default_rng(7), seed_mass=seed))
            row[mode] = dict(slope=a["slope_sigma_only"], dlogeps=a["dlogM_dlogeps"],
                             scatter=a["scatter_dex"], M200=a["norm_at_200"],
                             mbh_mstar=a["median_MBH_over_Mstar"])
        rows.append(row)
        print(f"{name:9s} {str(ch):22s} | sem feedback: incl {row['none']['slope']:.2f}, dlogeps {row['none']['dlogeps']:+.2f} "
              f"| momento: incl {row['momentum']['slope']:.2f}, dlogeps {row['momentum']['dlogeps']:+.2f}, "
              f"disp {row['momentum']['scatter']:.2f}, M200 {row['momentum']['M200']:.1e}, MBH/M* {row['momentum']['mbh_mstar']:.1e}")
    with open(os.path.join(os.path.dirname(HERE), "results", "self_regulation_robustness.json"), "w") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
