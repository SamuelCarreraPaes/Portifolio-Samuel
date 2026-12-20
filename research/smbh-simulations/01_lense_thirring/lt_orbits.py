"""
Modulo 01 - Precessao Lense-Thirring.

O que este script faz
---------------------
1. Integra numericamente orbitas de particulas-teste em torno de um buraco
   negro em rotacao, usando a aceleracao gravitomagnetica pos-newtoniana
   (limite de particula-teste, unidades G = c = M = 1):

       a = -r/|r|^3 + (2/|r|^3) [ (3/|r|^2) (J.r)(r x v) + v x J ],  J = a* z

   Esse termo e a origem do efeito Lense-Thirring (LT). Nenhuma formula de
   precessao e imposta: a precessao e MEDIDA na orbita integrada.

2. Compara a taxa de precessao nodal medida com a previsao analitica

       dOmega_node/dt = 2 J / [ a^3 (1 - e^2)^{3/2} ]   (= Eq. 7/9 do manuscrito
                                                          para orbita circular)

   para varios raios, spins, inclinacoes e excentricidades. Este e o TESTE DE
   VALIDACAO do modulo.

3. Com a formula validada, calcula o periodo de precessao rigida de um disco
   (Sigma ~ r^-zeta) em unidades fisicas, para massas 1e6-1e9 Msun, e compara
   com tempos tipicos de vida de jatos. Isso responde quantitativamente se a
   precessao LT pode reorientar jatos durante um episodio de atividade.

Saidas: results/lt_validation.json, results/lt_disk_periods.json,
        figures/lt_validation.png, figures/lt_disk_periods.png
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp, quad

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")

# constantes fisicas (cgs)
G_CGS = 6.674e-8
C_CGS = 2.998e10
MSUN = 1.989e33
YR = 3.156e7


def rhs(t, y, a_spin):
    r = y[:3]
    v = y[3:]
    J = np.array([0.0, 0.0, a_spin])
    rn = np.linalg.norm(r)
    acc = -r / rn**3
    acc += (2.0 / rn**3) * (3.0 / rn**2 * np.dot(J, r) * np.cross(r, v) + np.cross(v, J))
    return np.concatenate([v, acc])


def initial_state(a_orb, e, incl, a_spin=0.0):
    """Orbita iniciando no pericentro, no plano inclinado por `incl` em torno do
    eixo x (no ascendente em longitude 0).

    Correcao (iteracao 2): a forca LT tem componente radial 2 a* v cos(i)/r^3
    (para fora em orbitas progradas). Com a velocidade kepleriana pura a orbita
    nasce levemente excentrica e com raio medio maior (~3% em r=15 Rg), o que
    gerava um erro sistematico de ate 6.7% na comparacao. Para e=0 resolvemos
    v^2/r = 1/r^2 - 2 a* v cos(i)/r^3, que da a orbita circular verdadeira."""
    rp = a_orb * (1 - e)
    if e == 0.0:
        b = 2 * a_spin * np.cos(incl) / a_orb**2
        vp = 0.5 * (-b + np.sqrt(b**2 + 4 / a_orb))
    else:
        vp = np.sqrt((1 + e) / (a_orb * (1 - e)))
    r0 = np.array([rp, 0.0, 0.0])
    v0 = np.array([0.0, vp * np.cos(incl), vp * np.sin(incl)])
    return np.concatenate([r0, v0])


def measure_node_rate(a_orb, e, incl, a_spin, n_orbits=40):
    P = 2 * np.pi * a_orb**1.5
    t_end = n_orbits * P
    y0 = initial_state(a_orb, e, incl, a_spin)
    t_eval = np.linspace(0, t_end, 40 * n_orbits)
    sol = solve_ivp(rhs, (0, t_end), y0, args=(a_spin,), method="DOP853",
                    rtol=1e-11, atol=1e-13, t_eval=t_eval)
    r = sol.y[:3].T
    v = sol.y[3:].T
    L = np.cross(r, v)
    node = np.unwrap(np.arctan2(L[:, 0], -L[:, 1]))
    incl_t = np.arccos(L[:, 2] / np.linalg.norm(L, axis=1))
    # media movel de 1 orbita para remover oscilacoes intra-orbitais
    slope = np.polyfit(sol.t, node, 1)[0]
    # energia como diagnostico de precisao numerica (o termo LT nao realiza trabalho)
    E = 0.5 * np.sum(v**2, axis=1) - 1 / np.linalg.norm(r, axis=1)
    dE = np.max(np.abs(E - E[0]) / abs(E[0]))
    return slope, np.ptp(incl_t), dE, sol.t, node


def analytic_node_rate(a_orb, e, a_spin):
    return 2 * a_spin / (a_orb**3 * (1 - e**2) ** 1.5)


def validation():
    cases = []
    for a_orb in (15.0, 30.0, 60.0):
        for a_spin in (0.3, 0.9):
            for incl_deg in (10.0, 45.0, 80.0):
                cases.append((a_orb, 0.0, np.radians(incl_deg), a_spin))
    for e in (0.2, 0.5):
        cases.append((30.0, e, np.radians(30.0), 0.9))

    out = []
    for (a_orb, e, incl, a_spin) in cases:
        num, d_incl, dE, _, _ = measure_node_rate(a_orb, e, incl, a_spin)
        ana = analytic_node_rate(a_orb, e, a_spin)
        rel = (num - ana) / ana
        out.append(dict(a_orb_Rg=a_orb, e=e, incl_deg=float(np.degrees(incl)), a_spin=a_spin,
                        rate_numeric=num, rate_analytic=ana, rel_error=rel,
                        incl_variation_rad=float(d_incl), energy_drift=float(dE)))
        print(f"a={a_orb:5.1f} e={e:.1f} i={np.degrees(incl):4.0f} a*={a_spin:.1f} "
              f"num={num:.4e} ana={ana:.4e} erro={rel:+.2e} dE={dE:.1e}")
    return out


def wrong_formula_check():
    """Formula da Revisao 7: Omega = 2 G a* M / (c^2 r^3). Em unidades fisicas
    ela tem dimensao de 1/comprimento^2, nao de frequencia. Mostramos isso
    numericamente: o 'valor' muda com a escolha de unidade de comprimento."""
    M = 1e8 * MSUN
    r = 20 * G_CGS * M / C_CGS**2
    a = 0.9
    w_cgs = 2 * G_CGS * a * M / (C_CGS**2 * r**3)
    # mesma conta com comprimentos em metros (G em m^3 kg^-1 s^-2, c em m/s)
    G_SI, C_SI = 6.674e-11, 2.998e8
    w_si = 2 * G_SI * a * (M / 1e3) / (C_SI**2 * (r / 100) ** 3)
    correct = 2 * a * G_CGS**2 * M**2 / (C_CGS**3 * r**3)
    return dict(revisao7_cgs=w_cgs, revisao7_SI=w_si, ratio_cgs_over_SI=w_cgs / w_si,
                correct_s_inv=correct,
                note="Se a formula tivesse dimensao de frequencia, a razao cgs/SI seria 1.")


def disk_precession(a_spin, zeta, r_in, r_out):
    """Precessao rigida do disco (unidades G=c=M=1): media de Omega_LT ponderada
    pelo momento angular do disco, dL = Sigma r^3 Omega_K dr (Fragile+2007)."""
    w = lambda r: r ** (-zeta) * r**3 * r ** (-1.5)
    num = quad(lambda r: 2 * a_spin / r**3 * w(r), r_in, r_out)[0]
    den = quad(w, r_in, r_out)[0]
    return num / den


def disk_table():
    rows = []
    for logM in (6, 7, 8, 9):
        M = 10.0**logM * MSUN
        t_unit = G_CGS * M / C_CGS**3  # s
        for r_out in (50.0, 200.0, 1000.0):
            Om = disk_precession(0.9, 0.0, 6.0, r_out)
            P_yr = 2 * np.pi / Om * t_unit / YR
            rows.append(dict(logM=logM, a_spin=0.9, zeta=0.0, r_in_Rg=6.0, r_out_Rg=r_out,
                             P_prec_yr=P_yr))
    return rows


def main():
    os.makedirs(FIG, exist_ok=True)
    os.makedirs(RES, exist_ok=True)

    print("== Validacao: precessao nodal medida x analitica")
    val = validation()
    max_err = max(abs(c["rel_error"]) for c in val)
    print(f"maior erro relativo: {max_err:.2e}")

    # figura de validacao
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    ana = np.array([c["rate_analytic"] for c in val])
    num = np.array([c["rate_numeric"] for c in val])
    ax[0].loglog(ana, num, "o", color="#2b6cb0")
    lim = [ana.min() * 0.7, ana.max() * 1.4]
    ax[0].plot(lim, lim, "k--", lw=1, label="1:1 (teoria)")
    ax[0].set_xlabel(r"$\dot\Omega_{\rm node}$ analitico  $[c^3/GM]$")
    ax[0].set_ylabel(r"$\dot\Omega_{\rm node}$ medido na orbita")
    ax[0].legend()
    ax[0].set_title("Lense-Thirring: simulacao x teoria")
    # teste de convergencia: a formula analitica e de 1a ordem em
    # eps = Omega_LT/Omega_K; o erro residual deve escalar ~ eps e -> 0.
    eps = np.array([c["rate_analytic"] * c["a_orb_Rg"] ** 1.5 for c in val])
    err = np.abs([c["rel_error"] for c in val])
    circ = np.array([c["e"] == 0.0 for c in val])
    ax[1].loglog(eps[circ], err[circ], "o", color="#c05621", label="orbitas circulares")
    ax[1].loglog(eps[~circ], err[~circ], "s", color="#718096", label="excentricas")
    xs = np.array([eps.min(), eps.max()])
    ax[1].plot(xs, xs * np.median(err[circ] / eps[circ]), "k--", lw=1, label=r"$\propto\epsilon$")
    ax[1].set_xlabel(r"$\epsilon=\Omega_{\rm LT}/\Omega_K$")
    ax[1].set_ylabel("|erro relativo|")
    ax[1].set_title("convergencia: erro -> 0 com $\\epsilon$")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "lt_validation.png"), dpi=130)

    wrong = wrong_formula_check()
    print("== Formula da Revisao 7 (dimensionalmente errada):", wrong)

    print("== Periodo de precessao rigida do disco (a*=0.9, Sigma=const, r_in=6 Rg)")
    table = disk_table()
    for r in table:
        print(f"logM={r['logM']} r_out={r['r_out_Rg']:6.0f} Rg  P_prec = {r['P_prec_yr']:.3e} anos")

    fig, ax = plt.subplots(figsize=(6, 4))
    for r_out, mk in ((50.0, "o-"), (200.0, "s-"), (1000.0, "^-")):
        sel = [r for r in table if r["r_out_Rg"] == r_out]
        ax.semilogy([r["logM"] for r in sel], [r["P_prec_yr"] for r in sel], mk,
                    label=fr"$r_{{\rm out}}={r_out:.0f}\,R_g$")
    ax.axhspan(1e6, 1e8, color="gray", alpha=0.2, label="vida tipica de jatos (1e6-1e8 anos)")
    ax.set_xlabel(r"$\log_{10} M_{\rm BH}/M_\odot$")
    ax.set_ylabel("periodo de precessao LT do disco [anos]")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "lt_disk_periods.png"), dpi=130)

    with open(os.path.join(RES, "lt_validation.json"), "w") as f:
        json.dump(dict(cases=val, max_rel_error=max_err, revisao7_formula=wrong), f, indent=2)
    with open(os.path.join(RES, "lt_disk_periods.json"), "w") as f:
        json.dump(table, f, indent=2)


if __name__ == "__main__":
    main()
