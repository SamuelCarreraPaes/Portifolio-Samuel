"""
Modulo 06 - Modelo de autorregulacao buraco negro <-> galaxia (uma zona).

Pergunta: o buraco negro funciona como um TERMOSTATO que leva a galaxia a um
equilibrio, de modo que o "numero X" (M_BH/M_bojo, ou a relacao M_BH-sigma)
emerge com uma dispersao natural?

Modelo (por galaxia, bojo de dispersao de velocidade sigma):
  gas     dMg/dt  = Mdot_in - (1-R) SFR - eta_SN SFR - Mdot_BH - Mdot_AGN
  estrelas dMs/dt = (1-R) SFR
  BH      dMbh/dt = (1-eps_r) Mdot_BH

  Mdot_in : chegada de gas do halo, declinando no tempo, com flutuacoes
            aleatorias (lognormal correlacionada, 100 Myr)
  SFR     = eps_* Mg / t_dyn
  eta_SN  = (v_SN/sigma)^2  (vento de supernovas, mais forte em galaxias pequenas)
  Mdot_BH = min(eps_BH Mg/t_dyn * ruido, Mdot_Eddington)   (alimentacao estocastica)
  L       = eps_r Mdot_BH c^2

  Tres variantes de feedback do AGN:
   none     - sem feedback (controle)
   momentum - o momento da radiacao L/c empurra o gas a ~sigma:
              Mdot_AGN = (L/c)/sigma            (King 2003)
   energy   - fracao eps_f da energia vai para o gas:
              Mdot_AGN = 2 eps_f L / sigma^2    (Silk & Rees 1998)

Nenhuma relacao M_BH-sigma e imposta: o buraco negro so para de crescer se o
proprio feedback esvaziar o gas. A inclinacao resultante decorre da lei de
feedback (momento -> sigma^4, energia -> sigma^5, como na teoria analitica).

O TESTE NAO TRIVIAL do termostato: cada galaxia recebe uma eficiencia de
alimentacao eps_BH sorteada num intervalo de 100x. Sem regulacao, M_BH deve
seguir eps_BH; com regulacao, M_BH deve ficar quase insensivel a ela.
Medimos d log M_BH / d log eps_BH a sigma fixo.

Comparacao observacional: Kormendy & Ho (2013),
  M_BH = 3.09e8 Msun (sigma/200 km/s)^4.38, dispersao intrinseca 0.29 dex.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")

# constantes (cgs) e conversoes
C = 2.998e10
G_CGS = 6.674e-8
MP = 1.673e-24
SIG_T = 6.652e-25
MSUN = 1.989e33
YR = 3.156e7
KMS = 1e5

# parametros fisicos (valores tipicos da literatura de modelos semi-analiticos)
EPS_R = 0.1          # eficiencia radiativa
EPS_STAR = 0.02      # eficiencia de formacao estelar por tempo dinamico
R_RET = 0.3          # fracao de massa devolvida pelas estrelas
V_SN = 120.0         # km/s, escala do vento de supernovas
F_BULGE = 0.15       # fracao dos barions do halo que chega ao bojo
F_B = 0.16           # fracao barionica cosmica
TAU_IN = 3.0e9       # anos, decaimento da chegada de gas
T_END = 12.0e9       # anos
DT = 2.0e5           # anos
EPS_F = 0.05         # acoplamento de energia (variante energy)
T_EDD = SIG_T * C / (4 * np.pi * G_CGS * MP) / YR  # ~4.5e8 anos


def mdot_edd(mbh):
    """taxa de Eddington [Msun/ano] para eficiencia EPS_R"""
    return mbh / (EPS_R * T_EDD)


def run(sigma, eps_bh, mode, rng, seed_mass=1e5, *, coupling=1.0, dt=None, record_history=True, recycle_sn=False, recycle_tau=1.4e9, audit_budget=False):
    """Evolui N galaxias ao mesmo tempo (vetorizado). sigma em km/s."""
    dt = DT if dt is None else float(dt)
    if dt <= 0 or dt > DT or np.any(np.asarray(coupling) < 0):
        raise ValueError("passo temporal ou acoplamento invalido")
    if recycle_tau <= 0:
        raise ValueError("tempo de reciclagem invalido")
    n = len(sigma)
    R_kpc = 2.0 * (sigma / 200.0)
    t_dyn = R_kpc * 3.086e16 / sigma / YR  # anos (km -> kpc: 3.086e16 km)
    m_halo = 1e12 * (sigma / 150.0) ** 3
    eta_sn = (V_SN / sigma) ** 2
    mg = np.zeros(n); ms = np.zeros(n)
    mbh = seed_mass * 10 ** rng.normal(0, 0.3, n)
    initial_bh = mbh.copy()
    reservoir = np.zeros(n); total_in = np.zeros(n); lost_sn = np.zeros(n); lost_agn = np.zeros(n); radiated = np.zeros(n)
    lx_in = np.zeros(n)  # log das flutuacoes (Ornstein-Uhlenbeck)
    lx_bh = np.zeros(n)
    corr_in, corr_bh = 1.0e8, 1.0e7
    sd_in, sd_bh = 0.5, 1.0
    nsteps = int(T_END / dt)
    rec_every = int(5e6 / dt)
    hist = dict(t=[], mbh=[], lam=[], mg=[])
    e_agn = np.zeros(n)
    for k in range(nsteps):
        t = k * dt
        lx_in += -lx_in * dt / corr_in + sd_in * np.sqrt(2 * dt / corr_in) * rng.normal(size=n)
        lx_bh += -lx_bh * dt / corr_bh + sd_bh * np.sqrt(2 * dt / corr_bh) * rng.normal(size=n)
        # media lognormal unitaria
        f_in = np.exp(lx_in * np.log(10) - 0.5 * (sd_in * np.log(10)) ** 2)
        f_bh = np.exp(lx_bh * np.log(10) - 0.5 * (sd_bh * np.log(10)) ** 2)
        mdot_in = F_BULGE * F_B * m_halo / TAU_IN * np.exp(-t / TAU_IN) * f_in
        sfr = EPS_STAR * mg / t_dyn
        mdot_bh = np.minimum(eps_bh * mg / t_dyn * f_bh, mdot_edd(mbh))
        L_cgs = EPS_R * mdot_bh * MSUN / YR * C**2  # erg/s
        if mode == "none":
            mdot_agn = np.zeros(n)
        elif mode == "momentum":
            mdot_agn = coupling * (L_cgs / C) / (sigma * KMS) / MSUN * YR
        elif mode == "energy":
            mdot_agn = 2 * EPS_F * L_cgs / (sigma * KMS) ** 2 / MSUN * YR
        sinks = (1 - R_RET) * sfr + eta_sn * sfr + mdot_bh + mdot_agn
        # nao remover mais gas do que existe
        returned = np.minimum(reservoir, reservoir * dt / recycle_tau) if recycle_sn else 0.0
        avail = mg + mdot_in * dt + returned
        reservoir -= returned
        scale = np.where(sinks * dt > avail, avail / np.maximum(sinks * dt, 1e-30), 1.0)
        sfr *= scale; mdot_bh *= scale; mdot_agn *= scale
        mg = avail - ((1 - R_RET) * sfr + eta_sn * sfr + mdot_bh + mdot_agn) * dt
        mg = np.maximum(mg, 0.0)
        ms += (1 - R_RET) * sfr * dt
        mbh += (1 - EPS_R) * mdot_bh * dt
        if audit_budget or recycle_sn:
            wind = eta_sn * sfr * dt
            if recycle_sn:
                reservoir += wind
            else:
                lost_sn += wind
            total_in += mdot_in * dt
            lost_agn += mdot_agn * dt
            radiated += EPS_R * mdot_bh * dt
        e_agn += L_cgs * dt * YR
        if record_history and k % rec_every == 0:
            hist["t"].append(t)
            hist["mbh"].append(mbh.copy())
            hist["lam"].append(mdot_bh / mdot_edd(mbh))
            hist["mg"].append(mg.copy())
    hist = {k: np.array(v) for k, v in hist.items()}
    result = dict(mbh=mbh, ms=ms, mg=mg, e_agn=e_agn, hist=hist)
    if audit_budget or recycle_sn:
        result["budget"] = dict(inflow=total_in, reservoir=reservoir, lost_sn=lost_sn, lost_agn=lost_agn, radiated=radiated, initial_bh=initial_bh)
    return result


def king_mass(sigma, f_g=0.16):
    """M_sigma = f_g kappa sigma^4 / (pi G^2), kappa = sigma_T/m_p (King 2003)"""
    kappa = SIG_T / MP
    return f_g * kappa * (sigma * KMS) ** 4 / (np.pi * G_CGS**2) / MSUN


def kh13(sigma):
    return 3.09e8 * (sigma / 200.0) ** 4.38


def analyze(sigma, eps_bh, out):
    lm = np.log10(out["mbh"]); ls = np.log10(sigma / 200.0); le = np.log10(eps_bh)
    # ajuste conjunto: log M = a + b log(sigma/200) + c log(eps_BH)
    A = np.column_stack([np.ones_like(ls), ls, le])
    coef, *_ = np.linalg.lstsq(A, lm, rcond=None)
    resid = lm - A @ coef
    # dispersao a sigma fixo sem controlar eps_BH (o que um observador veria)
    A2 = np.column_stack([np.ones_like(ls), ls])
    c2, *_ = np.linalg.lstsq(A2, lm, rcond=None)
    scatter_obs = float(np.std(lm - A2 @ c2))
    ratio = out["mbh"] / np.maximum(out["ms"], 1)
    return dict(slope_sigma=float(coef[1]), dlogM_dlogeps=float(coef[2]),
                norm_at_200=float(10 ** c2[0]), slope_sigma_only=float(c2[1]),
                scatter_dex=scatter_obs, scatter_after_eps_dex=float(np.std(resid)),
                median_MBH_over_Mstar=float(np.median(ratio)),
                scatter_MBH_over_Mstar_dex=float(np.std(np.log10(ratio))))


def main():
    os.makedirs(FIG, exist_ok=True)
    rng = np.random.default_rng(2026)
    N = 600
    sigma = 10 ** rng.uniform(np.log10(60), np.log10(350), N)
    eps_bh = 10 ** rng.uniform(-4, -2, N)  # alimentacao varia 100x
    results, outs = {}, {}
    for mode in ("none", "momentum", "energy"):
        o = run(sigma, eps_bh, mode, np.random.default_rng(7))
        a = analyze(sigma, eps_bh, o)
        results[mode] = a; outs[mode] = o
        print(f"[{mode:8s}] inclinacao M-sigma = {a['slope_sigma_only']:.2f} | "
              f"d logM/d log eps_BH = {a['dlogM_dlogeps']:+.2f} | dispersao = {a['scatter_dex']:.2f} dex | "
              f"M_BH(200 km/s) = {a['norm_at_200']:.2e} | M_BH/M* mediana = {a['median_MBH_over_Mstar']:.1e}")
    kh = dict(slope=4.38, norm=3.09e8, scatter=0.29)
    results["kormendy_ho_2013"] = kh
    results["king_2003_norm_at_200"] = float(king_mass(200.0))

    # ciclos: fracao do tempo com lambda_Edd > 0.01 (AGN "ligado") apos 2 Gyr
    for mode in ("none", "momentum"):
        h = outs[mode]["hist"]
        late = h["t"] > 2e9
        results[mode]["duty_cycle_lambda_gt_0.01"] = float(np.mean(h["lam"][late] > 0.01))
        print(f"[{mode}] ciclo de atividade (lambda>0.01) = {results[mode]['duty_cycle_lambda_gt_0.01']:.2f}")

    with open(os.path.join(RES, "self_regulation.json"), "w") as f:
        json.dump(results, f, indent=2)

    # ---------------- figuras ----------------
    ss = np.linspace(55, 380, 50)
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
    cols = dict(none="#a0aec0", momentum="#2b6cb0", energy="#c05621")
    names = dict(none="sem feedback (controle)", momentum="feedback por momento", energy="feedback por energia")
    for mode in ("none", "momentum", "energy"):
        ax[0].loglog(sigma, outs[mode]["mbh"], ".", ms=3, color=cols[mode], alpha=0.6,
                     label=f"{names[mode]}: inclinacao {results[mode]['slope_sigma_only']:.1f}")
    ax[0].fill_between(ss, kh13(ss) / 10**0.29, kh13(ss) * 10**0.29, color="k", alpha=0.15)
    ax[0].loglog(ss, kh13(ss), "k-", lw=2, label="observado (Kormendy & Ho 2013)")
    ax[0].loglog(ss, king_mass(ss), "k--", lw=1, label="King 2003 (analitico)")
    ax[0].set_xlabel(r"$\sigma$ [km/s]"); ax[0].set_ylabel(r"$M_{\rm BH}$ final [$M_\odot$]")
    ax[0].set_title("O 'numero X': relacao M-sigma que emerge")
    ax[0].legend(fontsize=7)

    # teste do termostato: residuo vs eficiencia de alimentacao
    for mode in ("none", "momentum"):
        lm = np.log10(outs[mode]["mbh"]); ls = np.log10(sigma / 200)
        c2 = np.polyfit(ls, lm, 1)
        ax[1].semilogx(eps_bh, lm - np.polyval(c2, ls), ".", ms=3, color=cols[mode], alpha=0.6,
                       label=f"{names[mode]}: inclinacao {results[mode]['dlogM_dlogeps']:+.2f}")
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_xlabel(r"eficiencia de alimentacao $\epsilon_{\rm BH}$ (varia 100x)")
    ax[1].set_ylabel(r"$\Delta\log M_{\rm BH}$ a $\sigma$ fixo [dex]")
    ax[1].set_title("Teste do termostato: o BH ignora a alimentacao?")
    ax[1].legend(fontsize=8)

    # historia de uma galaxia tipica (sigma ~ 200) com feedback por momento
    i = int(np.argmin(np.abs(sigma - 200) + 10 * np.abs(np.log10(eps_bh) + 3)))
    h = outs["momentum"]["hist"]
    ax2 = ax[2].twinx()
    ax[2].semilogy(h["t"] / 1e9, np.maximum(h["lam"][:, i], 1e-5), color="#2b6cb0", lw=0.6)
    ax2.semilogy(h["t"] / 1e9, h["mbh"][:, i], color="k", lw=2)
    ax[2].set_xlabel("tempo [bilhoes de anos]")
    ax[2].set_ylabel(r"taxa de Eddington $\lambda$ (azul)")
    ax2.set_ylabel(r"$M_{\rm BH}$ (preto)")
    ax[2].set_title(fr"Ciclos de uma galaxia ($\sigma$={sigma[i]:.0f} km/s)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "self_regulation.png"), dpi=130)


if __name__ == "__main__":
    main()
