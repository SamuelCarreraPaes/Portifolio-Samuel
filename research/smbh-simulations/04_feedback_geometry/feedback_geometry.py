"""
Modulo 04 - Feedback AGN a potencia fixa: a geometria importa?

Teste direto da previsao 6.4 do manuscrito ("nao-equivalencia do feedback
anisotropico a potencia fixa") usando o codigo hydro2d validado.

Setup (unidades do codigo): atmosfera isotermica em equilibrio hidrostatico num
potencial logaritmico (a mesma do teste hidrostatico do modulo 02), 2D planar.
A mesma potencia P e injetada durante t_on em todos os modos:

  iso      - injecao termica isotropica num circulo central (mesma carga de massa dos jatos)
  jet      - jato bipolar cinetico de direcao fixa (eixo x)
  precess  - jato bipolar cuja direcao oscila num cone de +-35 graus (precessao)
  sweep    - jato bipolar que gira 360 graus (reorientacao completa)
  control  - sem feedback (subtraido de todos os diagnosticos)

A energia total adicionada por passo e exatamente P*dt em todos os modos.

Diagnosticos em t_end (sempre em relacao ao controle):
  f_couple(R) - fracao da energia injetada que permanece no gas dentro de R
                (termica + cinetica + potencial)
  f_escape    - fracao que saiu do dominio
  dlnK_core   - aumento da entropia (K = p/rho^gamma) media no nucleo r<0.15
  sigma_v     - dispersao de velocidade ponderada por massa em r<0.5
                (proxy da "turbulencia" que degrada V/sigma, hipotese H2)
  anis        - contraste de aquecimento entre o cone do eixo x e o perpendicular
  energy_closure - (energia no dominio + energia que escapou)/E_inj; deve ser ~1

Limitacao assumida: 2D planar (os "jatos" sao laminas); o resultado
quantitativo difere de 3D, mas a comparacao entre modos a potencia fixa e
direta. Rodamos duas resolucoes para checar a robustez.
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

GAMMA = 5.0 / 3.0
V0, RC, CS2 = 1.0, 0.1, 0.5
P_JET = 0.25
T_ON = 0.4
T_END = 1.2
V_JET = 5.0
NOZ_L, NOZ_W = 0.04, 0.02
R_INJ = 0.04
PSI = np.radians(35.0)
T_PREC = 0.1
T_SWEEP = 0.2


def phi_grav(X, Y):
    return 0.5 * V0**2 * np.log(X**2 + Y**2 + RC**2)


def gravity(s, t):
    r2 = s.X**2 + s.Y**2 + RC**2
    return -V0**2 * s.X / r2, -V0**2 * s.Y / r2


def jet_angle(mode, t):
    if mode == "jet":
        return 0.0
    if mode == "precess":
        return PSI * np.sin(2 * np.pi * t / T_PREC)
    if mode == "sweep":
        return 2 * np.pi * t / T_SWEEP
    return 0.0


def make_source(mode, log):
    def src(s, U, t, dt):
        if t >= T_ON or mode == "control":
            return
        dtt = min(dt, T_ON - t)
        dA = s.dx * s.dy
        if mode == "iso":
            # Correcao (iteracao 2): injecao termica "seca" num circulo pequeno
            # esvazia a regiao, a temperatura diverge e o passo de tempo colapsa.
            # O modo isotropico recebe a MESMA carga de massa dos jatos, de modo
            # que os modos diferem apenas na geometria do momento injetado.
            r_inj = max(R_INJ, 3 * s.dx)
            m = (s.X**2 + s.Y**2) < r_inj**2
            A = np.sum(m) * dA
            mdot = 2 * P_JET / V_JET**2
            U[0][m] += mdot * dtt / A
            U[3][m] += P_JET * dtt / A
            log["E_phi_inj"] += np.sum(mdot * dtt / A * phi_grav(s.X[m], s.Y[m])) * dA
        else:
            th = jet_angle(mode, t)
            nx, ny = np.cos(th), np.sin(th)
            along = s.X * nx + s.Y * ny
            perp = -s.X * ny + s.Y * nx
            m = (np.abs(along) < NOZ_L) & (np.abs(perp) < NOZ_W) & (np.abs(along) > 0.25 * s.dx)
            A = np.sum(m) * dA
            mdot = 2 * P_JET / V_JET**2
            sgn = np.sign(along[m])
            U[0][m] += mdot * dtt / A
            U[1][m] += sgn * nx * V_JET * mdot * dtt / A
            U[2][m] += sgn * ny * V_JET * mdot * dtt / A
            U[3][m] += P_JET * dtt / A
            log["E_phi_inj"] += np.sum(mdot * dtt / A * phi_grav(s.X[m], s.Y[m])) * dA
        log["E_inj"] += P_JET * dtt
    return src


def run(mode, n):
    # Correcao (iteracao 4): com CFL=0.35 o modo "sweep" em 288^2 criava 5% de
    # energia espuria pelo piso de pressao (energia interna negativa em
    # escoamento de alto Mach). Com CFL=0.2 a energia de piso cai para ~0.3%.
    s = Hydro2D(n, n, (-1, 1), (-1, 1), gamma=GAMMA, bc="outflow", cfl=0.2)
    R2 = s.X**2 + s.Y**2
    rho = ((R2 + RC**2) / RC**2) ** (-0.5 * V0**2 / CS2)
    s.set_primitive(rho, 0 * rho, 0 * rho, rho * CS2)
    s.gravity = gravity
    s.phi = phi_grav(s.X, s.Y)
    log = dict(E_inj=0.0, E_phi_inj=0.0)
    s.source = make_source(mode, log)
    t0 = time.time()
    nst = s.run(T_END, max_steps=200000)
    print(f"  {mode:8s} n={n}: {nst} passos, {time.time() - t0:.0f} s, E_inj={log['E_inj']:.4f}")
    return s, log


def energies(s, R):
    rho, u, v, p = s.primitive()
    sl = s.interior
    X, Y = s.X[sl], s.Y[sl]
    m = (X**2 + Y**2) < R**2
    dA = s.dx * s.dy
    eth = np.sum((p[sl] / (GAMMA - 1))[m]) * dA
    ekin = np.sum((0.5 * rho[sl] * (u[sl]**2 + v[sl]**2))[m]) * dA
    egr = np.sum((rho[sl] * phi_grav(X, Y))[m]) * dA
    return eth, ekin, egr


def diagnostics(s, ctrl, log):
    """Correcao (iteracao 3): a massa injetada nasce no fundo do poco de
    potencial e carrega energia potencial E_phi_inj = sum(dm * Phi) < 0. Sem
    descontar esse termo, o fechamento de energia dava 0.82 independentemente
    da resolucao (sem gravidade fechava em 1.0000)."""
    E_inj = log["E_inj"]
    Ephi = log["E_phi_inj"]
    out = {}
    for R in (0.3, 0.5, 0.9, 10.0):  # R=10 -> dominio inteiro (checagem de conservacao)
        a = energies(s, R)
        b = energies(ctrl, R)
        out[f"f_couple_R{R}"] = float(sum(a) - sum(b) - Ephi) / E_inj
        out[f"f_thermal_R{R}"] = float(a[0] - b[0]) / E_inj
        out[f"f_kinetic_R{R}"] = float(a[1] - b[1]) / E_inj
    # energia que escapou = fluxo de (E + p) v  +  energia potencial da massa que saiu
    out["f_escape"] = float((s.e_flux_out + s.phi_flux_out) - (ctrl.e_flux_out + ctrl.phi_flux_out)) / E_inj
    out["energy_closure"] = out["f_couple_R10.0"] + out["f_escape"]  # deve ser ~1
    out["f_floor_energy"] = float(s.e_floor_added - ctrl.e_floor_added) / E_inj  # energia criada pelos pisos
    rho, u, v, p = s.primitive()
    rc_, uc, vc, pc = ctrl.primitive()
    sl = s.interior
    X, Y = s.X[sl], s.Y[sl]
    R = np.sqrt(X**2 + Y**2)
    core = R < 0.15
    K = np.log(p[sl] / rho[sl] ** GAMMA)
    Kc = np.log(pc[sl] / rc_[sl] ** GAMMA)
    out["dlnK_core"] = float(np.average(K[core], weights=rho[sl][core]) -
                             np.average(Kc[core], weights=rc_[sl][core]))
    m5 = R < 0.5
    sv = np.sqrt(np.average((u[sl]**2 + v[sl]**2)[m5], weights=rho[sl][m5]))
    svc = np.sqrt(np.average((uc[sl]**2 + vc[sl]**2)[m5], weights=rc_[sl][m5]))
    out["sigma_v_R0.5"] = float(sv)
    out["sigma_v_control"] = float(svc)
    # anisotropia do aquecimento: cone de 30 graus em torno do eixo x vs eixo y
    ang = np.abs(np.arctan2(Y, X))
    ang = np.minimum(ang, np.pi - ang)  # 0 = eixo x, pi/2 = eixo y
    T = p[sl] / rho[sl]; Tc = pc[sl] / rc_[sl]
    sh = (R > 0.1) & (R < 0.5)
    dT_x = np.mean((T - Tc)[sh & (ang < np.radians(30))])
    dT_y = np.mean((T - Tc)[sh & (ang > np.radians(60))])
    # contraste em [-1, 1]: +1 aquecimento so no eixo x, 0 isotropico
    out["anis_heating_contrast"] = float((dT_x - dT_y) / (abs(dT_x) + abs(dT_y) + 1e-30))
    out["mass_core_frac_removed"] = float(1 - np.sum(rho[sl][core]) / np.sum(rc_[sl][core]))
    return out


def main():
    os.makedirs(FIG, exist_ok=True)
    modes = ["iso", "jet", "precess", "sweep"]
    allres = {}
    snaps = {}
    for n in (192, 288):
        print(f"== resolucao {n}^2")
        ctrl, _ = run("control", n)
        res = {}
        for mode in modes:
            s, log = run(mode, n)
            d = diagnostics(s, ctrl, log)
            res[mode] = d
            print("   ", mode, json.dumps({k: round(v, 4) if isinstance(v, float) else v for k, v in d.items()}))
            if n == 288:
                snaps[mode] = s
        allres[n] = res
    with open(os.path.join(RES, "feedback_geometry.json"), "w") as f:
        json.dump(allres, f, indent=2)

    # figura: mapas de temperatura relativa e metricas
    fig = plt.figure(figsize=(15, 7.5))
    for k, mode in enumerate(modes):
        ax = fig.add_subplot(2, 4, k + 1)
        s = snaps[mode]
        rho, u, v, p = s.primitive()
        T = (p / rho)[s.interior]
        ax.imshow(np.log10(T / CS2).T, origin="lower", extent=(-1, 1, -1, 1), cmap="inferno",
                  vmin=0, vmax=1.5)
        ax.set_title(f"{mode}: log T/T0, t={T_END}")
        ax.set_xticks([]); ax.set_yticks([])
    labels = {"f_couple_R0.3": "f acoplada (r<0.3)", "f_couple_R0.5": "f acoplada (r<0.5)",
              "f_escape": "f escapou", "dlnK_core": "d ln K (nucleo)"}
    for k, key in enumerate(["f_couple_R0.3", "f_couple_R0.5", "dlnK_core", "sigma_v_R0.5"]):
        ax = fig.add_subplot(2, 4, 5 + k)
        for n, mk in ((192, "o"), (288, "s")):
            vals = [allres[n][m][key] for m in modes]
            ax.plot(range(len(modes)), vals, mk + "-", label=f"{n}^2")
        if key == "sigma_v_R0.5":
            ax.axhline(allres[288]["iso"]["sigma_v_control"], color="gray", ls=":", label="controle")
        ax.set_xticks(range(len(modes)))
        ax.set_xticklabels(modes)
        ax.set_title(labels.get(key, "sigma_v (r<0.5)"))
        ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "feedback_geometry.png"), dpi=120)


if __name__ == "__main__":
    main()
