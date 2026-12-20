"""
Modulo 03 - Inflow de gas induzido por torque gravitacional de uma barra.

Teste das Eqs. 1-5 (manuscrito multiscale) e da Eq. 1 do artigo vetorial:

    Mdot_torque(R) ~ eps_T |a_m| Sigma(R) R^2 Omega(R)

Simulacao: disco de gas isotermico 2D (codigo hydro2d validado no modulo 02)
num potencial logaritmico (curva de rotacao plana) mais uma perturbacao de
barra m=2 em rotacao rigida com amplitude a_m. Um sumidouro central remove o
gas que chega a R < R_sink (representa a "regiao de acrecao" nao resolvida).

Medimos, para varias amplitudes a_m (incluindo a_m = 0 como controle):
  * Mdot(R) = - integral Sigma v_R R dphi em R = 0.2, 0.3, 0.4
  * eps_T = Mdot / (a_m Sigma R^2 Omega)  -> a Eq. 1 supoe eps_T constante
  * conservacao do momento angular: dJ(<R)/dt = Torque_grav(<R) - fluxo de J
    por R - J removido pelo sumidouro. Isso testa a forma CORRIGIDA da Eq. 5:
    densidade de torque = -Sigma dPhi/dphi; para L_z especifico,
    dL_z/dt = -dPhi/dphi (sem o fator Sigma).

Unidades do codigo: v0 = 1 (velocidade circular), comprimento R_b = 1 (raio da barra).
"""
import json
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "02_hydro"))
from hydro2d import Hydro2D  # noqa: E402

FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")

V0 = 1.0
RC = 0.05      # raio de nucleo do potencial
RB = 1.0       # escala da barra
R_CR = 1.2     # raio de corrotacao
OMEGA_P = V0 / R_CR
CS = 0.08      # velocidade do som (gas frio, Mach ~ 12)
R_SINK = 0.06
T_RAMP = 2 * np.pi / OMEGA_P  # barra cresce suavemente em 1 rotacao


def bar_amp(t, a_m):
    return a_m * np.sin(0.5 * np.pi * min(t / T_RAMP, 1.0)) ** 2


def make_gravity(a_m):
    def grav(s, t):
        x, y = s.X, s.Y
        R2 = x**2 + y**2
        # potencial axissimetrico Phi0 = 0.5 v0^2 ln(R^2 + Rc^2)
        gx = -V0**2 * x / (R2 + RC**2)
        gy = -V0**2 * y / (R2 + RC**2)
        A = bar_amp(t, a_m)
        if A > 0:
            th = OMEGA_P * t
            c2, s2 = np.cos(2 * th), np.sin(2 * th)
            u = R2 / RB**2
            g = 4.0 / (RB**2 * (1 + u) ** 2)
            dg_dx = -16 * x / (RB**4 * (1 + u) ** 3)
            dg_dy = -16 * y / (RB**4 * (1 + u) ** 3)
            Q = (x**2 - y**2) * c2 + 2 * x * y * s2
            dQx = 2 * x * c2 + 2 * y * s2
            dQy = -2 * y * c2 + 2 * x * s2
            # Phi_bar = -A v0^2 g(R) Q ;  a = -grad Phi_bar
            gx = gx + A * V0**2 * (dg_dx * Q + g * dQx)
            gy = gy + A * V0**2 * (dg_dy * Q + g * dQy)
        return gx, gy
    return grav


def make_sink(state):
    def sink(s, U, t, dt):
        R2 = s.X**2 + s.Y**2
        m = R2 < R_SINK**2
        f = 1.0 - np.exp(-dt / 0.05)  # remove o gas em ~0.05 unidades de tempo
        dm = f * (U[0][m] - s.rho_floor * 10)
        dm = np.maximum(dm, 0)
        Lz = (s.X[m] * U[2][m] - s.Y[m] * U[1][m]) / U[0][m]
        state["M_acc"] += np.sum(dm) * s.dx * s.dy
        state["J_acc"] += np.sum(dm * Lz) * s.dx * s.dy
        frac = 1 - dm / U[0][m]
        for k in range(4):
            U[k][m] *= frac
    return sink


def ring_diagnostics(s, a_m, radii):
    """Mdot(R) atraves de aneis, Sigma media e torque."""
    rho, u, v, p = s.primitive()
    sl = s.interior
    x, y = s.X[sl], s.Y[sl]
    R = np.sqrt(x**2 + y**2)
    vR = (x * u[sl] + y * v[sl]) / np.maximum(R, 1e-12)
    out = {}
    for R0 in radii:
        w = 1.5 * s.dx
        m = np.abs(R - R0) < w / 2
        # Mdot = - integral Sigma v_R R dphi  ~= - sum(Sigma vR) dA / w
        mdot = -np.sum(rho[sl][m] * vR[m]) * s.dx * s.dy / w
        sig = np.mean(rho[sl][m])
        out[R0] = (mdot, sig)
    return out


def angular_momentum_budget(s, a_m, R0, t):
    rho, u, v, p = s.primitive()
    sl = s.interior
    x, y = s.X[sl], s.Y[sl]
    R = np.sqrt(x**2 + y**2)
    inside = R < R0
    dA = s.dx * s.dy
    J = np.sum((rho[sl] * (x * v[sl] - y * u[sl]))[inside]) * dA
    gx, gy = make_gravity(a_m)(s, t)
    # torque calculado pela forca: rho (x g_y - y g_x)
    tq_force = np.sum((rho[sl] * (x * gy[sl] - y * gx[sl]))[inside]) * dA
    # torque pela forma analitica corrigida: -Sigma dPhi/dphi
    A = bar_amp(t, a_m)
    phi = np.arctan2(y, x)
    f = 4 * (R**2 / RB**2) / (1 + R**2 / RB**2) ** 2
    dPhi_dphi = 2 * A * V0**2 * f * np.sin(2 * (phi - OMEGA_P * t))
    tq_formula = np.sum((-rho[sl] * dPhi_dphi)[inside]) * dA
    # fluxo de momento angular para fora atraves de R0 (adveccao)
    w = 1.5 * s.dx
    ring = np.abs(R - R0) < w / 2
    vR = (x * u[sl] + y * v[sl]) / np.maximum(R, 1e-12)
    lz = x * v[sl] - y * u[sl]
    Jflux = np.sum((rho[sl] * vR * lz)[ring]) * dA / w
    return J, tq_force, tq_formula, Jflux


def run(a_m, n=256, t_end=None, L=2.0, verbose=True):
    t_end = t_end if t_end is not None else 4 * T_RAMP
    s = Hydro2D(n, n, (-L, L), (-L, L), isothermal=True, cs2=CS**2, bc="outflow", cfl=0.4,
                rho_floor=1e-6)
    R = np.sqrt(s.X**2 + s.Y**2)
    sigma = np.exp(-(R / 1.6) ** 8) + 1e-3
    vc = V0 * R / np.sqrt(R**2 + RC**2)
    # correcao de pressao para equilibrio radial: vphi^2 = vc^2 + (R/Sigma) dP/dR
    dlnS = -8 * (R / 1.6) ** 8 * np.exp(-(R / 1.6) ** 8) / sigma
    vphi = np.sqrt(np.maximum(vc**2 + CS**2 * dlnS, 0))
    phi = np.arctan2(s.Y, s.X)
    s.set_primitive(sigma, -vphi * np.sin(phi), vphi * np.cos(phi), sigma * CS**2)
    s.gravity = make_gravity(a_m)
    state = dict(M_acc=0.0, J_acc=0.0)
    s.source = make_sink(state)

    radii = (0.2, 0.3, 0.4)
    hist = dict(t=[], M_acc=[], J=[], tq_force=[], tq_formula=[], Jflux=[], J_acc=[],
                **{f"mdot_{r}": [] for r in radii}, **{f"sig_{r}": [] for r in radii})

    def cb(sim):
        d = ring_diagnostics(sim, a_m, radii)
        J, tf, tF, Jf = angular_momentum_budget(sim, a_m, 0.3, sim.t)
        hist["t"].append(sim.t); hist["M_acc"].append(state["M_acc"])
        hist["J"].append(J); hist["tq_force"].append(tf); hist["tq_formula"].append(tF)
        hist["Jflux"].append(Jf); hist["J_acc"].append(state["J_acc"])
        for r0 in radii:
            hist[f"mdot_{r0}"].append(d[r0][0]); hist[f"sig_{r0}"].append(d[r0][1])

    t0 = time.time()
    nsteps = s.run(t_end, callback=cb, every=0.05)
    if verbose:
        print(f"a_m={a_m:.3f}: {nsteps} passos, {time.time() - t0:.0f} s, massa acretada = {state['M_acc']:.4e}")
    return s, hist


def analyze(a_m, hist):
    t = np.array(hist["t"])
    late = t > 2 * T_RAMP  # descarta o transiente de crescimento da barra
    res = dict(a_m=a_m)
    # taxa de acrecao no sumidouro: inclinacao de M_acc(t) no regime tardio
    res["mdot_sink"] = float(np.polyfit(t[late], np.array(hist["M_acc"])[late], 1)[0])
    for r0 in (0.2, 0.3, 0.4):
        md = np.mean(np.array(hist[f"mdot_{r0}"])[late])
        sg = np.mean(np.array(hist[f"sig_{r0}"])[late])
        Om = V0 / r0 * r0 / np.sqrt(r0**2 + RC**2)
        res[f"mdot_R{r0}"] = float(md)
        res[f"sigma_R{r0}"] = float(sg)
        res[f"eps_T_R{r0}"] = float(md / (a_m * sg * r0**2 * Om)) if a_m > 0 else None
    # balanco de momento angular em R=0.3: dJ/dt =? torque - fluxo - J_acc_rate
    J = np.array(hist["J"]); tq = np.array(hist["tq_force"]); tqF = np.array(hist["tq_formula"])
    Jf = np.array(hist["Jflux"]); Ja = np.array(hist["J_acc"])
    dJdt = np.gradient(J, t)
    dJa = np.gradient(Ja, t)
    resid = dJdt - (tq - Jf - dJa)
    scale = np.mean(np.abs(tq[late])) + np.mean(np.abs(Jf[late])) + 1e-30
    res["torque_force_vs_formula_maxrel"] = float(np.max(np.abs(tq - tqF)[late]) / (np.max(np.abs(tq[late])) + 1e-30))
    res["J_budget_residual_rel"] = float(np.mean(np.abs(resid[late])) / scale)
    res["J_budget_residual_mean_rel"] = float(np.mean(resid[late]) / scale)
    return res


def main():
    os.makedirs(FIG, exist_ok=True)
    amps = [0.0, 0.01, 0.02, 0.04, 0.08]
    results, hists, sims = [], {}, {}
    for a in amps:
        s, h = run(a)
        r = analyze(a, h)
        results.append(r); hists[a] = h; sims[a] = s
        print(json.dumps(r, indent=1))

    with open(os.path.join(RES, "bar_inflow.json"), "w") as f:
        json.dump(results, f, indent=2)

    # ---- figuras ----
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    s = sims[0.04]
    rho, u, v, p = s.primitive()
    ax[0].imshow(np.log10(rho[s.interior].T), origin="lower", extent=(-2, 2, -2, 2),
                 cmap="viridis", vmin=-2, vmax=1)
    ax[0].set_title(r"log $\Sigma$, barra $a_m=0.04$, t = %.0f" % s.t)
    ax[0].set_xlim(-1.6, 1.6); ax[0].set_ylim(-1.6, 1.6)

    a_pos = np.array([r["a_m"] for r in results if r["a_m"] > 0])
    md = np.array([r["mdot_sink"] for r in results if r["a_m"] > 0])
    md0 = [r["mdot_sink"] for r in results if r["a_m"] == 0][0]
    ax[1].loglog(a_pos, md, "o-", color="#2b6cb0", label="simulacao (sumidouro)")
    k = np.polyfit(np.log(a_pos), np.log(np.maximum(md, 1e-30)), 1)
    ax[1].loglog(a_pos, np.exp(k[1]) * a_pos ** k[0], "k--",
                 label=fr"ajuste: $\dot M\propto a_m^{{{k[0]:.2f}}}$")
    ax[1].loglog(a_pos, md[0] * a_pos / a_pos[0], ":", color="gray", label=r"Eq. 1: $\dot M\propto a_m$")
    ax[1].axhline(max(md0, 1e-30), color="#c05621", lw=1, label=f"controle a_m=0: {md0:.1e}")
    ax[1].set_xlabel(r"amplitude da barra $a_m$"); ax[1].set_ylabel(r"$\dot M$ (unid. codigo)")
    ax[1].legend(fontsize=8)
    ax[1].set_title("Eq. 1: Mdot escala linearmente com a_m?")

    for a in amps[1:]:
        h = hists[a]
        ax[2].plot(h["t"], h["M_acc"], label=f"a_m={a}")
    ax[2].plot(hists[0.0]["t"], hists[0.0]["M_acc"], "k--", label="a_m=0")
    ax[2].axvline(2 * T_RAMP, color="gray", lw=0.8)
    ax[2].set_xlabel("t"); ax[2].set_ylabel("massa acretada"); ax[2].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "bar_inflow.png"), dpi=130)
    # o controle a_m=0 acreta por transporte NUMERICO de momento angular
    # (ver budget_convergence.py); descontado, isola-se o efeito da barra
    k_sub = np.polyfit(np.log(a_pos), np.log(md - md0), 1)
    with open(os.path.join(RES, "bar_inflow_fit.json"), "w") as f:
        json.dump(dict(mdot_power_law_index_raw=float(k[0]),
                       mdot_power_law_index_control_subtracted=float(k_sub[0]),
                       mdot_control=md0), f, indent=2)
    print("indice Mdot ~ a_m^k: bruto k =", k[0], "| descontando o controle k =", k_sub[0])


if __name__ == "__main__":
    main()
