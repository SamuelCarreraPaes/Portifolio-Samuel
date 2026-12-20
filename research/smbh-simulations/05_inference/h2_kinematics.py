"""
Modulo 05b - Hipotese H2 (degradacao cinematica V/sigma pelo AGN).

Modelo do artigo vetorial (Eq. 5):  log(V/sigma) = gamma log(lambda_Edd) + delta + eps

Dois problemas realistas que a verossimilhanca da Eq. 6 ignora:
 (1) erro de medida em x = log(lambda_Edd): a correcao bolometrica de L[OIII]
     tem espalhamento ~0.3-0.5 dex. Ignorar erros em x atenua gamma em direcao
     a zero ("regression dilution").
 (2) confundidor: massa estelar M* afeta V/sigma (galaxias massivas sao mais
     dominadas por dispersao) e tambem a distribuicao de lambda_Edd. Sem
     controlar M*, aparece um gamma espurio mesmo se o AGN nao tiver efeito.

Modelo corrigido (exato, marginalizando analiticamente o x verdadeiro):
    x_true ~ N(mu0 + kx*m, tau^2),  m = log10(M*/1e10.5)
    x_obs  = x_true + e_x,          e_x ~ N(0, sx^2)
    y      = gamma*x_true + eta*m + delta + eps,  eps ~ N(0, s_int^2)
    y_obs  = y + e_y
 => (x_obs, y_obs) | m ~ normal bivariada com covariancia
    [[tau^2+sx^2, gamma tau^2], [gamma tau^2, gamma^2 tau^2 + s_int^2 + sy^2]]

Cenarios (N = 400 como no artigo, e N = 1500):
  S1: efeito real, gamma = -0.30
  S2: sem efeito do AGN (gamma = 0), mas com confundidor (eta, kx != 0)
"""
import json
import logging
import os

import corner
import emcee
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize

logging.getLogger("emcee").setLevel(logging.ERROR)
np.seterr(invalid="ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")

SX = 0.40    # erro em log lambda_Edd (dex)
SY = 0.087   # erro em log V/sigma (20% fracionario)


def make_mock(N, gamma, eta, kx, rng, delta=0.4, s_int=0.15, mu0=-2.0, tau=0.6):
    m = rng.normal(0.0, 0.5, N)
    x = mu0 + kx * m + tau * rng.normal(size=N)
    y = gamma * x + eta * m + delta + s_int * rng.normal(size=N)
    return m, x + SX * rng.normal(size=N), y + SY * rng.normal(size=N)


def logp_naive(th, m, xo, yo):
    """Eq. 6 do artigo: gaussiana em y, x tratado como exato, sem M*."""
    g, d, ls = th
    if not (-3 < g < 3 and -5 < d < 5 and -6 < ls < 1):
        return -np.inf
    s2 = SY**2 + np.exp(2 * ls)
    return -0.5 * np.sum((yo - g * xo - d) ** 2 / s2 + np.log(2 * np.pi * s2))


def logp_correct(th, m, xo, yo):
    g, eta, d, ls, mu0, kx, lt = th
    if not (-3 < g < 3 and -3 < eta < 3 and -5 < d < 5 and -6 < ls < 1 and -6 < mu0 < 2
            and -3 < kx < 3 and -4 < lt < 1):
        return -np.inf
    t2 = np.exp(2 * lt); si2 = np.exp(2 * ls)
    a = t2 + SX**2
    c = g * t2
    b = g * g * t2 + si2 + SY**2
    det = a * b - c * c
    mx = mu0 + kx * m
    my = g * mx + eta * m + d
    dx = xo - mx; dy = yo - my
    q = (b * dx * dx - 2 * c * dx * dy + a * dy * dy) / det
    return -0.5 * np.sum(q + np.log(det) + 2 * np.log(2 * np.pi))


NAMES_C = ["gamma", "eta", "delta", "ln_s_int", "mu0", "kx", "ln_tau"]


def fit(logp, ndim, args, rng, nwalk=32, nstep=3000, burn=1000):
    start = np.zeros(ndim)
    if ndim == 3:
        start[2] = -1.5
    else:
        start[3] = -1.5; start[4] = -2.0; start[6] = -0.5
    x0 = minimize(lambda t: -logp(t, *args), start, method="Nelder-Mead",
                  options=dict(maxiter=20000, maxfev=20000)).x
    p0 = x0 + 1e-3 * rng.normal(size=(nwalk, ndim))
    s = emcee.EnsembleSampler(nwalk, ndim, logp, args=args)
    s.run_mcmc(p0, nstep, progress=False)
    ch = s.get_chain(discard=burn, flat=True)
    tau = s.get_autocorr_time(discard=burn, quiet=True)
    return ch, tau


def q(ch, i):
    lo, md, hi = np.percentile(ch[:, i], [16, 50, 84])
    return dict(median=float(md), lo=float(lo), hi=float(hi))


def main():
    os.makedirs(FIG, exist_ok=True)
    rng = np.random.default_rng(42)
    scen = {"S1_efeito_real": dict(gamma=-0.30, eta=-0.40, kx=0.0),
            "S2_sem_efeito_confundido": dict(gamma=0.0, eta=-0.40, kx=-0.8)}
    out = {}
    keep = {}
    for N in (400, 1500):
        for name, pars in scen.items():
            m, xo, yo = make_mock(N, pars["gamma"], pars["eta"], pars["kx"], rng)
            chn, taun = fit(logp_naive, 3, (m, xo, yo), rng)
            chc, tauc = fit(logp_correct, 7, (m, xo, yo), rng)
            r = dict(truth=pars, naive_gamma=q(chn, 0), correct_gamma=q(chc, 0),
                     correct_eta=q(chc, 1), tau_naive=taun.tolist(), tau_correct=tauc.tolist(),
                     n_eff_correct=float(len(chc) / np.max(tauc)))
            out[f"N{N}_{name}"] = r
            keep[(N, name)] = chc
            print(f"N={N} {name}: verdade gamma={pars['gamma']:+.2f} | ingenuo {r['naive_gamma']['median']:+.3f} "
                  f"[{r['naive_gamma']['lo']:+.3f},{r['naive_gamma']['hi']:+.3f}] | corrigido "
                  f"{r['correct_gamma']['median']:+.3f} [{r['correct_gamma']['lo']:+.3f},{r['correct_gamma']['hi']:+.3f}] "
                  f"| tau_max={np.max(tauc):.0f}")

    # cobertura com N=400
    cov = {}
    for name, pars in scen.items():
        hit_c = hit_n = 0
        gc, gn = [], []
        nrep = 60
        for r in range(nrep):
            m, xo, yo = make_mock(400, pars["gamma"], pars["eta"], pars["kx"], rng)
            chn, _ = fit(logp_naive, 3, (m, xo, yo), rng, nwalk=16, nstep=1500, burn=500)
            chc, _ = fit(logp_correct, 7, (m, xo, yo), rng, nwalk=24, nstep=2000, burn=700)
            lo, hi = np.percentile(chc[:, 0], [16, 84]); hit_c += int(lo <= pars["gamma"] <= hi)
            lo, hi = np.percentile(chn[:, 0], [16, 84]); hit_n += int(lo <= pars["gamma"] <= hi)
            gc.append(np.median(chc[:, 0])); gn.append(np.median(chn[:, 0]))
        cov[name] = dict(coverage68_correct=hit_c / nrep, coverage68_naive=hit_n / nrep,
                         mean_gamma_correct=float(np.mean(gc)), sd_gamma_correct=float(np.std(gc)),
                         mean_gamma_naive=float(np.mean(gn)), sd_gamma_naive=float(np.std(gn)))
        print(f"cobertura [{name}]:", cov[name])
    out["coverage_N400"] = cov
    with open(os.path.join(RES, "h2_kinematics.json"), "w") as f:
        json.dump(out, f, indent=2)

    ch = keep[(400, "S1_efeito_real")]
    fig = corner.corner(ch[:, :4], labels=[r"$\gamma$", r"$\eta$", r"$\delta$", r"$\ln\sigma_{\rm int}$"],
                        truths=[-0.30, -0.40, 0.4, np.log(0.15)], quantiles=[0.16, 0.5, 0.84],
                        show_titles=True, levels=(0.68, 0.95))
    fig.suptitle("H2 - pipeline corrigido (erros em x + confundidor M*), mock N=400", y=1.02)
    fig.savefig(os.path.join(FIG, "h2_corner_corrected.png"), dpi=110, bbox_inches="tight")

    fig, ax = plt.subplots(figsize=(6.5, 4))
    labels, xs = [], 0
    for name, pars in scen.items():
        c = cov[name]
        ax.errorbar(xs - 0.1, c["mean_gamma_naive"], yerr=c["sd_gamma_naive"], fmt="s", color="#c05621",
                    label="ingenuo (Eq. 6 do artigo)" if xs == 0 else None)
        ax.errorbar(xs + 0.1, c["mean_gamma_correct"], yerr=c["sd_gamma_correct"], fmt="o", color="#2b6cb0",
                    label="corrigido" if xs == 0 else None)
        ax.hlines(pars["gamma"], xs - 0.3, xs + 0.3, color="k", ls="--", label="verdade" if xs == 0 else None)
        labels.append(name.replace("_", " ")); xs += 1
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel(r"$\gamma$ recuperado (media $\pm$ dp, 60 mocks)")
    ax.legend(fontsize=8)
    ax.set_title("H2: atenuacao por erro em x e gamma espurio por confundidor")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "h2_bias.png"), dpi=130)


if __name__ == "__main__":
    main()
