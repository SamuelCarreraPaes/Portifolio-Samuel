"""
Modulo 05a - Hipotese H1 (alinhamento jato-filamento): teste de identificabilidade
REAL, com projecao no ceu.

Problema identificado no artigo vetorial: o LOFAR mede angulos de POSICAO no
plano do ceu. Para direcoes 3D isotropicas, o angulo projetado psi e uniforme
em [0, 90 graus], e <cos psi> = 2/pi = 0.637, nao 0.5. Um pipeline que usa a
Eq. 4 (cujo valor isotropico e 0.5) com verossimilhanca gaussiana em cos psi
(Eq. 6) "detecta" alinhamento em dados isotropicos.

Este script:
 1. Modelo gerador 3D: direcao do jato segue uma distribuicao de Watson em
    torno do eixo do filamento, f(x=|cos theta|) ~ exp(kappa x^2), com a
    media <|cos theta|> dada pela Eq. 4 do artigo:
        mu(M) = 0.5 [1 + tanh(alpha log10(M/M0) + beta)]
    Filamentos com orientacao aleatoria em relacao a linha de visada; ambos
    os vetores sao projetados no ceu; erro de medida de 10 graus no angulo.
 2. Pipeline INGENUO (como no artigo): gaussiana em cos psi com y_hat = mu(M).
 3. Pipeline CORRIGIDO: verossimilhanca exata do angulo projetado p(psi|kappa)
    tabelada por Monte Carlo (inclui projecao e erro de medida).
 4. Roda ambos em (a) dados isotropicos (alpha=beta=0) e (b) dados com
    alinhamento injetado; MCMC (emcee) com diagnostico de autocorrelacao.
 5. Cobertura: fracao de realizacoes em que o intervalo de 68% contem a verdade.
"""
import json
import logging
import os
import time

import corner
import emcee
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.optimize import minimize

logging.getLogger("emcee").setLevel(logging.ERROR)
np.seterr(invalid="ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")

SIG_PSI = np.radians(10.0)
KGRID = np.linspace(-40, 40, 81)
NPSI = 60
PSI_EDGES = np.linspace(0, np.pi / 2, NPSI + 1)
PSI_C = 0.5 * (PSI_EDGES[1:] + PSI_EDGES[:-1])


# ---------------- distribuicao de Watson ----------------
_xg = np.linspace(0, 1, 4001)


def mu_of_kappa(k):
    w = np.exp(k * (_xg**2 - (1.0 if k > 0 else 0.0)))
    return np.trapezoid(_xg * w, _xg) / np.trapezoid(w, _xg)


MU_GRID = np.array([mu_of_kappa(k) for k in KGRID])  # monotonica crescente


def kappa_of_mu(mu):
    mu = np.clip(mu, MU_GRID[0], MU_GRID[-1])
    return np.interp(mu, MU_GRID, KGRID)


def sample_watson_x(k, n, rng):
    """amostra x = |cos theta| em [0,1] com densidade ~ exp(k x^2)"""
    w = np.exp(k * (_xg**2 - (1.0 if k > 0 else 0.0)))
    cdf = np.cumsum(w); cdf /= cdf[-1]
    return np.interp(rng.random(n), cdf, _xg)


def random_unit(n, rng):
    v = rng.normal(size=(n, 3))
    return v / np.linalg.norm(v, axis=1)[:, None]


def jets_around(fil, x, rng):
    """vetor do jato com |cos| = x em relacao a fil, azimute aleatorio"""
    a = np.where(np.abs(fil[:, 0:1]) < 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    e1 = np.cross(fil, a); e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(fil, e1)
    ph = 2 * np.pi * rng.random(len(x))
    st = np.sqrt(1 - x**2)
    sgn = np.where(rng.random(len(x)) < 0.5, 1.0, -1.0)
    return sgn[:, None] * x[:, None] * fil + st[:, None] * (np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2)


def projected_angle(j, f, rng, sig=SIG_PSI):
    """linha de visada = eixo z; angulo axial entre as projecoes em [0, pi/2],
    com erro gaussiano de medida no angulo de posicao do jato."""
    pa_j = np.arctan2(j[:, 1], j[:, 0]) + sig * rng.normal(size=len(j))
    pa_f = np.arctan2(f[:, 1], f[:, 0])
    d = np.mod(pa_j - pa_f, np.pi)
    return np.minimum(d, np.pi - d)


# ---------------- tabela p(psi | kappa) ----------------
def build_table(rng, nsamp=1000000):
    """Correcao (iteracao 2): a 1a versao sorteava amostras INDEPENDENTES para
    cada kappa; o ruido de Monte Carlo (~1.4% por bin) tornava a
    verossimilhanca serrilhada em kappa e a cobertura de 68% caiu para 53%.
    Agora usamos numeros aleatorios COMUNS a todas as linhas (mesmas direcoes de
    filamento, mesmos desvios uniformes para a CDF inversa, mesmos azimutes e
    erros de medida): o ruido residual varia suavemente com kappa."""
    f = random_unit(nsamp, rng)
    u = rng.random(nsamp)
    ph = 2 * np.pi * rng.random(nsamp)
    sgn = np.where(rng.random(nsamp) < 0.5, 1.0, -1.0)
    err = SIG_PSI * rng.normal(size=nsamp)
    a = np.where(np.abs(f[:, 0:1]) < 0.9, np.array([[1.0, 0, 0]]), np.array([[0, 1.0, 0]]))
    e1 = np.cross(f, a); e1 /= np.linalg.norm(e1, axis=1)[:, None]
    e2 = np.cross(f, e1)
    pa_f = np.arctan2(f[:, 1], f[:, 0])
    tab = np.zeros((len(KGRID), NPSI))
    for i, k in enumerate(KGRID):
        w = np.exp(k * (_xg**2 - (1.0 if k > 0 else 0.0)))
        cdf = np.cumsum(w); cdf /= cdf[-1]
        x = np.interp(u, cdf, _xg)
        st = np.sqrt(1 - x**2)
        j = sgn[:, None] * x[:, None] * f + st[:, None] * (np.cos(ph)[:, None] * e1 + np.sin(ph)[:, None] * e2)
        pa_j = np.arctan2(j[:, 1], j[:, 0]) + err
        d = np.mod(pa_j - pa_f, np.pi)
        psi = np.minimum(d, np.pi - d)
        h, _ = np.histogram(psi, bins=PSI_EDGES, density=True)
        tab[i] = np.maximum(h, 1e-6)
    return RegularGridInterpolator((KGRID, PSI_C), np.log(tab), bounds_error=False, fill_value=None)


# ---------------- mocks ----------------
def make_mock(alpha, beta, N, rng):
    logm = rng.uniform(-1.5, 1.5, N)  # log10(M/M0)
    mu = 0.5 * (1 + np.tanh(alpha * logm + beta))
    k = kappa_of_mu(mu)
    f = random_unit(N, rng)
    x = np.array([sample_watson_x(ki, 1, rng)[0] for ki in k])
    j = jets_around(f, x, rng)
    psi = projected_angle(j, f, rng)
    return logm, psi


# ---------------- verossimilhancas ----------------
def logp_correct(theta, logm, psi, table):
    a, b = theta
    if not (-4 < a < 4 and -4 < b < 4):
        return -np.inf
    mu = 0.5 * (1 + np.tanh(a * logm + b))
    k = kappa_of_mu(mu)
    return np.sum(table(np.column_stack([k, psi])))


def logp_naive(theta, logm, psi):
    """Eq. 6 do artigo vetorial, com y = cos(psi) e y_hat = Eq. 4."""
    a, b, ls = theta
    if not (-4 < a < 4 and -4 < b < 4 and -6 < ls < 1):
        return -np.inf
    y = np.cos(psi)
    yhat = 0.5 * (1 + np.tanh(a * logm + b))
    s2 = (np.sin(psi) * SIG_PSI) ** 2 + np.exp(2 * ls)
    return -0.5 * np.sum((y - yhat) ** 2 / s2 + np.log(s2) + np.log(2 * np.pi))


def run_mcmc(logp, ndim, args, rng, nwalk=32, nstep=2500, burn=800):
    start = np.zeros(ndim)
    if ndim == 3:
        start[2] = -1.0  # ln(sigma_intr) inicial
    x0 = minimize(lambda t: -logp(t, *args), start, method="Nelder-Mead").x
    p0 = x0 + 1e-3 * rng.normal(size=(nwalk, ndim))
    sampler = emcee.EnsembleSampler(nwalk, ndim, logp, args=args)
    sampler.run_mcmc(p0, nstep, progress=False)
    chain = sampler.get_chain(discard=burn, flat=True)
    try:
        tau = sampler.get_autocorr_time(discard=burn, quiet=True)
    except Exception:
        tau = np.full(ndim, np.nan)
    return chain, tau, sampler


def summarize(chain, names):
    out = {}
    for i, n in enumerate(names):
        q = np.percentile(chain[:, i], [16, 50, 84])
        out[n] = dict(median=float(q[1]), lo=float(q[0]), hi=float(q[2]))
    return out


def main():
    os.makedirs(FIG, exist_ok=True)
    rng = np.random.default_rng(20261220)
    t0 = time.time()
    table = build_table(rng)
    print(f"tabela p(psi|kappa) construida em {time.time() - t0:.0f} s")

    # demonstracao: isotropia 3D -> <cos psi> projetado
    f = random_unit(200000, rng); j = random_unit(200000, rng)
    psi_iso = projected_angle(j, f, rng, sig=0.0)
    mean_cos = float(np.mean(np.cos(psi_iso)))
    print(f"isotropia 3D: <cos psi_projetado> = {mean_cos:.4f} (2/pi = {2/np.pi:.4f}); "
          f"<|cos theta|> 3D = {np.mean(np.abs(np.sum(f*j,1))):.4f}")

    N = 400
    results = dict(mean_cos_projected_isotropic=mean_cos)
    chains = {}
    for label, (a_t, b_t) in (("isotropico", (0.0, 0.0)), ("alinhado", (0.8, 0.0))):
        logm, psi = make_mock(a_t, b_t, N, rng)
        ch_c, tau_c, _ = run_mcmc(logp_correct, 2, (logm, psi, table), rng)
        ch_n, tau_n, _ = run_mcmc(logp_naive, 3, (logm, psi), rng)
        sc = summarize(ch_c, ["alpha", "beta"])
        sn = summarize(ch_n, ["alpha", "beta", "ln_sig_intr"])
        results[label] = dict(truth=dict(alpha=a_t, beta=b_t), correct=sc, naive=sn,
                              tau_correct=tau_c.tolist(), tau_naive=tau_n.tolist(),
                              n_eff_correct=float(len(ch_c) / np.nanmax(tau_c)))
        chains[label] = (ch_c, ch_n)
        print(f"[{label}] verdade alpha={a_t}, beta={b_t}")
        print(f"   corrigido: alpha={sc['alpha']['median']:.3f} [{sc['alpha']['lo']:.3f},{sc['alpha']['hi']:.3f}]  "
              f"beta={sc['beta']['median']:.3f} [{sc['beta']['lo']:.3f},{sc['beta']['hi']:.3f}]  tau={np.round(tau_c,1)}")
        print(f"   ingenuo:   alpha={sn['alpha']['median']:.3f} [{sn['alpha']['lo']:.3f},{sn['alpha']['hi']:.3f}]  "
              f"beta={sn['beta']['median']:.3f} [{sn['beta']['lo']:.3f},{sn['beta']['hi']:.3f}]  tau={np.round(tau_n,1)}")

    # cobertura (60 realizacoes por cenario, MCMC mais curto)
    cov = {}
    for label, (a_t, b_t) in (("isotropico", (0.0, 0.0)), ("alinhado", (0.8, 0.0))):
        hits = dict(correct_alpha=0, correct_beta=0, naive_alpha=0, naive_beta=0)
        beta_n, beta_c, alpha_c, alpha_n = [], [], [], []
        nrep = 100
        for r in range(nrep):
            logm, psi = make_mock(a_t, b_t, N, rng)
            ch_c, _, _ = run_mcmc(logp_correct, 2, (logm, psi, table), rng, nwalk=16, nstep=1200, burn=400)
            ch_n, _, _ = run_mcmc(logp_naive, 3, (logm, psi), rng, nwalk=16, nstep=1200, burn=400)
            for nm, ch, idx, tv in (("correct_alpha", ch_c, 0, a_t), ("correct_beta", ch_c, 1, b_t),
                                    ("naive_alpha", ch_n, 0, a_t), ("naive_beta", ch_n, 1, b_t)):
                lo, hi = np.percentile(ch[:, idx], [16, 84])
                hits[nm] += int(lo <= tv <= hi)
            beta_c.append(np.median(ch_c[:, 1])); beta_n.append(np.median(ch_n[:, 1]))
            alpha_c.append(np.median(ch_c[:, 0])); alpha_n.append(np.median(ch_n[:, 0]))
        cov[label] = {k: v / nrep for k, v in hits.items()}
        cov[label]["mean_beta_correct"] = float(np.mean(beta_c))
        cov[label]["mean_beta_naive"] = float(np.mean(beta_n))
        cov[label]["mean_alpha_correct"] = float(np.mean(alpha_c))
        cov[label]["sd_alpha_correct"] = float(np.std(alpha_c))
        cov[label]["mean_alpha_naive"] = float(np.mean(alpha_n))
        cov[label]["n_rep"] = nrep
        print(f"cobertura 68% [{label}]:", cov[label])
    results["coverage_68"] = cov

    with open(os.path.join(RES, "h1_alignment.json"), "w") as fjs:
        json.dump(results, fjs, indent=2)

    # figuras
    ch_c, ch_n = chains["alinhado"]
    fig = corner.corner(ch_c, labels=[r"$\alpha$", r"$\beta$"], truths=[0.8, 0.0],
                        quantiles=[0.16, 0.5, 0.84], show_titles=True, levels=(0.68, 0.95))
    fig.suptitle("H1 - pipeline corrigido (projecao no ceu), mock N=400", y=1.02)
    fig.savefig(os.path.join(FIG, "h1_corner_corrected.png"), dpi=120, bbox_inches="tight")

    fig, ax = plt.subplots(1, 2, figsize=(11, 4))
    ax[0].hist(np.degrees(psi_iso), bins=45, density=True, color="#a0aec0", label="isotropico 3D projetado")
    ax[0].axhline(1 / 90, color="k", ls="--", label="uniforme em psi")
    ax[0].set_xlabel("angulo projetado jato-filamento [graus]")
    ax[0].set_title(f"<cos psi> = {mean_cos:.3f}, nao 0.5")
    ax[0].legend(fontsize=8)
    ch_ci, ch_ni = chains["isotropico"]
    ax[1].hist(ch_ci[:, 1], bins=60, density=True, alpha=0.7, label="corrigido")
    ax[1].hist(ch_ni[:, 1], bins=60, density=True, alpha=0.7, label="ingenuo (artigo)")
    ax[1].axvline(0, color="k", ls="--", label="verdade (isotropia)")
    ax[1].set_xlabel(r"$\beta$ (dados isotropicos)")
    ax[1].set_title("pipeline ingenuo detecta alinhamento falso")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "h1_projection_bias.png"), dpi=130)


if __name__ == "__main__":
    main()
