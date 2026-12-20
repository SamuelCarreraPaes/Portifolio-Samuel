"""Tarefa A; protocolo prévio em PREVISAO_GEOMETRIA.md."""
import json
from pathlib import Path
import numpy as np
import self_regulation as S
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
MODES = ["iso", "jet", "precess", "sweep"]
N = 600

class PairedNoise:
    """Repete os mesmos choques estocásticos entre cenários contrafactuais."""
    def __init__(self, seed, n, scenarios):
        self.rng = np.random.default_rng(seed)
        self.n, self.scenarios = n, scenarios
    def normal(self, loc=0, scale=1, size=None):
        assert size == self.n * self.scenarios
        return np.tile(self.rng.normal(loc, scale, self.n), self.scenarios)

def main():
    geom = json.loads((ROOT / "results/feedback_geometry.json").read_text())
    rng = np.random.default_rng(2026)
    sigma = 10 ** rng.uniform(np.log10(60), np.log10(350), N)
    eps = 10 ** rng.uniform(-4, -2, N)
    choice = np.random.default_rng(1729).integers(0, 4, N)
    labels = [(mesh, m) for mesh in sorted(geom) for m in MODES] + [("controle", "none")]
    fc = np.array([geom[mesh][m]["f_couple_R0.3"]/geom[mesh]["iso"]["f_couple_R0.3"]
                   if mesh != "controle" else 0 for mesh,m in labels])
    result = {"protocol": "PREVISAO_GEOMETRIA.md", "N": N, "population_seed": 2026,
              "noise_seed": 7, "mixture_seed": 1729, "mixture_counts": np.bincount(choice).tolist(),
              "observed_scatter_dex_reference": 0.29, "runs": {}}
    for dt in (200000, 100000):
        print("Passo", dt, flush=True)
        out = S.run(np.tile(sigma,len(labels)), np.tile(eps,len(labels)), "momentum",
                    PairedNoise(7,N,len(labels)), coupling=np.repeat(fc,N), dt=dt, record_history=False)
        mbh = out["mbh"].reshape(-1,N)
        ms = out["ms"].reshape(-1,N)
        r = {}
        for mesh in sorted(geom):
            ids = [labels.index((mesh,m)) for m in MODES]
            iso = ids[0]
            modes = {}
            for j,m in zip(ids,MODES):
                a = S.analyze(sigma,eps,dict(mbh=mbh[j],ms=ms[j]))
                modes[m] = dict(a, coupling=float(fc[j]), analytic_shift_dex=float(-np.log10(fc[j])),
                                measured_paired_shift_dex=float(np.mean(np.log10(mbh[j]/mbh[iso]))))
            for m in MODES:
                modes[m]["normalization_shift_dex"] = float(np.log10(modes[m]["norm_at_200"]/modes["iso"]["norm_at_200"]))
            ids2 = np.array(ids)[choice]
            mixed = S.analyze(sigma,eps,dict(mbh=mbh[ids2,np.arange(N)],ms=ms[ids2,np.arange(N)]))
            geom_scatter = float(np.sqrt(np.mean(np.var(np.log10(mbh[ids]),axis=0))))
            r[mesh] = {"modes":modes,"mixed":mixed,"geometry_only_conditional_scatter_dex":geom_scatter,
                       "geometry_fraction_observed_variance":(geom_scatter/.29)**2}
            print(mesh, {m:round(modes[m]["normalization_shift_dex"],4) for m in MODES},
                  "mixed", mixed["scatter_dex"], "geom only", geom_scatter, flush=True)
        r["control"] = S.analyze(sigma,eps,dict(mbh=mbh[-1],ms=ms[-1]))
        if dt == 200000:
            baseline=json.loads((ROOT/"results/self_regulation.json").read_text())
            for metric in ("norm_at_200","dlogM_dlogeps","scatter_dex"):
                assert np.isclose(r["288"]["modes"]["iso"][metric],baseline["momentum"][metric],rtol=1e-10)
                assert np.isclose(r["control"][metric],baseline["none"][metric],rtol=1e-10)
        result["runs"][str(dt)] = r
        (ROOT/"results/geometry_coupling.json").write_text(json.dumps(result,indent=2))
    fig,ax=plt.subplots(figsize=(8,5))
    p=result["runs"]["100000"]["288"]["modes"]
    x=np.arange(4); w=.36
    ax.bar(x-w/2,[p[m]["analytic_shift_dex"] for m in MODES],w,label="Previsão analítica")
    ax.bar(x+w/2,[p[m]["normalization_shift_dex"] for m in MODES],w,label="Modelo numérico")
    ax.set(xticks=x,xticklabels=MODES,ylabel="Deslocamento de log M a 200 km/s (dex)")
    ax.legend(); fig.tight_layout(); fig.savefig(ROOT/"figures/geometry_coupling.png",dpi=150)
if __name__=="__main__": main()
