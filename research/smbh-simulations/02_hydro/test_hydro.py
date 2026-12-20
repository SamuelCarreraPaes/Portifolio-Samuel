"""
Validacao do codigo hidrodinamico 2D (modulo 02).

Teste 1 - Tubo de choque de Sod: comparacao com a solucao EXATA do problema
          de Riemann (Toro 2009, cap. 4), em 4 resolucoes; mede o erro L1 e a
          ordem de convergencia (esperado ~1 para solucoes com descontinuidades).
Teste 2 - Explosao de Sedov-Taylor 2D (planar/cilindrica): a teoria de
          similaridade preve R_choque = xi0 (E t^2 / rho)^{1/4}, isto e,
          R ~ t^{1/2}. Medimos o expoente, a conservacao de energia e a
          anisotropia de grade (raio no eixo x diagonal).
Teste 3 - Equilibrio hidrostatico na atmosfera usada no modulo 04: mede o
          numero de Mach das velocidades espurias apos varios tempos de
          cruzamento do som.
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
sys.path.insert(0, HERE)
from hydro2d import Hydro2D, NG  # noqa: E402

FIG = os.path.join(ROOT, "figures")
RES = os.path.join(ROOT, "results")


# ------------------------------------------------------------------
# Solucao exata do problema de Riemann (Toro 2009)
# ------------------------------------------------------------------
def _fK(p, rK, pK, g):
    cK = np.sqrt(g * pK / rK)
    if p > pK:
        A = 2 / ((g + 1) * rK)
        B = (g - 1) / (g + 1) * pK
        f = (p - pK) * np.sqrt(A / (p + B))
        df = np.sqrt(A / (B + p)) * (1 - (p - pK) / (2 * (B + p)))
    else:
        f = 2 * cK / (g - 1) * ((p / pK) ** ((g - 1) / (2 * g)) - 1)
        df = 1 / (rK * cK) * (p / pK) ** (-(g + 1) / (2 * g))
    return f, df


def exact_riemann(rL, uL, pL, rR, uR, pR, g, xi):
    p = 0.5 * (pL + pR)
    for _ in range(100):
        fL, dL = _fK(p, rL, pL, g)
        fR, dR = _fK(p, rR, pR, g)
        dp = (fL + fR + uR - uL) / (dL + dR)
        p = max(p - dp, 1e-12)
        if abs(dp) < 1e-14 * p:
            break
    fL, _ = _fK(p, rL, pL, g)
    fR, _ = _fK(p, rR, pR, g)
    us = 0.5 * (uL + uR) + 0.5 * (fR - fL)
    cL = np.sqrt(g * pL / rL)
    cR = np.sqrt(g * pR / rR)
    rho = np.empty_like(xi); u = np.empty_like(xi); pr = np.empty_like(xi)
    for k, s in enumerate(xi):
        if s <= us:  # lado esquerdo
            if p > pL:  # choque
                SL = uL - cL * np.sqrt((g + 1) / (2 * g) * p / pL + (g - 1) / (2 * g))
                if s <= SL:
                    rho[k], u[k], pr[k] = rL, uL, pL
                else:
                    rho[k] = rL * ((p / pL + (g - 1) / (g + 1)) / ((g - 1) / (g + 1) * p / pL + 1))
                    u[k], pr[k] = us, p
            else:  # rarefacao
                cs = cL * (p / pL) ** ((g - 1) / (2 * g))
                SH, ST = uL - cL, us - cs
                if s <= SH:
                    rho[k], u[k], pr[k] = rL, uL, pL
                elif s >= ST:
                    rho[k] = rL * (p / pL) ** (1 / g); u[k], pr[k] = us, p
                else:
                    u[k] = 2 / (g + 1) * (cL + (g - 1) / 2 * uL + s)
                    c = 2 / (g + 1) * (cL + (g - 1) / 2 * (uL - s))
                    rho[k] = rL * (c / cL) ** (2 / (g - 1)); pr[k] = pL * (c / cL) ** (2 * g / (g - 1))
        else:  # lado direito
            if p > pR:
                SR = uR + cR * np.sqrt((g + 1) / (2 * g) * p / pR + (g - 1) / (2 * g))
                if s >= SR:
                    rho[k], u[k], pr[k] = rR, uR, pR
                else:
                    rho[k] = rR * ((p / pR + (g - 1) / (g + 1)) / ((g - 1) / (g + 1) * p / pR + 1))
                    u[k], pr[k] = us, p
            else:
                cs = cR * (p / pR) ** ((g - 1) / (2 * g))
                SH, ST = uR + cR, us + cs
                if s >= SH:
                    rho[k], u[k], pr[k] = rR, uR, pR
                elif s <= ST:
                    rho[k] = rR * (p / pR) ** (1 / g); u[k], pr[k] = us, p
                else:
                    u[k] = 2 / (g + 1) * (-cR + (g - 1) / 2 * uR + s)
                    c = 2 / (g + 1) * (cR - (g - 1) / 2 * (uR - s))
                    rho[k] = rR * (c / cR) ** (2 / (g - 1)); pr[k] = pR * (c / cR) ** (2 * g / (g - 1))
    return rho, u, pr


def test_sod():
    g = 1.4
    t_end = 0.2
    out = []
    profiles = {}
    for nx in (100, 200, 400, 800):
        sim = Hydro2D(nx, 4, (0, 1), (0, 4.0 / nx), gamma=g, bc="outflow")
        X = sim.X
        rho = np.where(X < 0.5, 1.0, 0.125)
        p = np.where(X < 0.5, 1.0, 0.1)
        sim.set_primitive(rho, 0 * X, 0 * X, p)
        sim.bc = "outflow_sod"  # sem a trava anti-inflow (problema 1D puro)
        sim.run(t_end)
        r, u, v, pp = sim.primitive()
        s = sim.interior
        x = X[s][:, 0]
        rn = r[s][:, 1]
        re, ue, pe = exact_riemann(1.0, 0.0, 1.0, 0.125, 0.0, 0.1, g, (x - 0.5) / t_end)
        L1 = np.mean(np.abs(rn - re))
        out.append(dict(nx=nx, L1_rho=L1))
        profiles[nx] = (x, rn, re)
        print(f"Sod nx={nx:4d}  L1(rho) = {L1:.3e}")
    ords = [np.log2(out[i]["L1_rho"] / out[i + 1]["L1_rho"]) for i in range(len(out) - 1)]
    print("ordens de convergencia:", np.round(ords, 2))
    return out, ords, profiles


def test_sedov():
    n = 256
    sim = Hydro2D(n, n, (-1, 1), (-1, 1), gamma=5 / 3, bc="outflow")
    R2 = sim.X**2 + sim.Y**2
    r_inj = 3.5 * sim.dx
    E0 = 1.0
    p_amb = 1e-5
    area = np.sum(R2[sim.interior] < r_inj**2) * sim.dx * sim.dy
    p = np.where(R2 < r_inj**2, (5 / 3 - 1) * E0 / area, p_amb)
    sim.set_primitive(np.ones_like(R2), 0 * R2, 0 * R2, p)
    E_init = sim.total(3)
    ts, Rs, Rx, Rd = [], [], [], []

    def cb(s):
        if s.t <= 0:
            return
        r, u, v, pp = s.primitive()
        sl = s.interior
        rr = np.sqrt(R2[sl]).ravel()
        dd = r[sl].ravel()
        bins = np.linspace(0, 1.0, 200)
        idx = np.digitize(rr, bins)
        prof = np.array([dd[idx == k].mean() if np.any(idx == k) else 0 for k in range(1, len(bins))])
        Rsh = 0.5 * (bins[1:] + bins[:-1])[np.argmax(prof)]
        # anisotropia: raio do maximo de densidade ao longo do eixo x e da diagonal
        ix = np.argmax(r[sl][n // 2:, n // 2]) + 0.5
        diag = np.array([r[sl][n // 2 + k, n // 2 + k] for k in range(n // 2)])
        idg = (np.argmax(diag) + 0.5) * np.sqrt(2)
        ts.append(s.t); Rs.append(Rsh); Rx.append(ix * s.dx); Rd.append(idg * s.dx)

    sim.run(0.25, callback=cb, every=0.025)
    ts, Rs = np.array(ts), np.array(Rs)
    sel = ts > 0.05
    slope = np.polyfit(np.log(ts[sel]), np.log(Rs[sel]), 1)[0]
    xi0 = np.median(Rs[sel] / (E0 * ts[sel] ** 2) ** 0.25)
    E_end = sim.total(3)
    aniso = np.max(np.abs(np.array(Rx) - np.array(Rd)) / np.array(Rx))
    print(f"Sedov: expoente R~t^a, a = {slope:.4f} (teoria 0.5); xi0 = {xi0:.3f}; "
          f"dE/E = {(E_end - E_init) / E_init:.2e}; anisotropia eixo/diagonal = {aniso:.3f}")
    return dict(slope=slope, xi0=xi0, energy_rel_change=(E_end - E_init) / E_init,
                anisotropy=aniso, t=ts.tolist(), R=Rs.tolist()), sim


def atmosphere(sim, v0=1.0, rc=0.1, cs2=0.5, rho0=1.0):
    """Atmosfera isotermica em potencial Phi = 0.5 v0^2 ln(r^2 + rc^2)."""
    R2 = sim.X**2 + sim.Y**2
    rho = rho0 * ((R2 + rc**2) / rc**2) ** (-0.5 * v0**2 / cs2)
    p = rho * cs2

    def grav(s, t):
        r2 = s.X**2 + s.Y**2 + rc**2
        return -v0**2 * s.X / r2, -v0**2 * s.Y / r2

    return rho, p, grav


def test_hydrostatic():
    n = 192
    sim = Hydro2D(n, n, (-1, 1), (-1, 1), gamma=5 / 3, bc="outflow")
    rho, p, grav = atmosphere(sim)
    sim.gravity = grav
    sim.set_primitive(rho, 0 * rho, 0 * rho, p)
    cs = np.sqrt(0.5)
    t_cross = 1.0 / cs
    machs = []
    def cb(s):
        r, u, v, pp = s.primitive()
        sl = s.interior
        R = np.sqrt(s.X**2 + s.Y**2)[sl]
        m = np.sqrt(u**2 + v**2)[sl] / cs
        machs.append((s.t, float(np.max(m[R < 0.8])), float(np.sqrt(np.average(m[R < 0.8]**2, weights=r[sl][R < 0.8])))))
    sim.run(5 * t_cross, callback=cb, every=0.5 * t_cross)
    print(f"Hidrostatico: Mach maximo espurio (r<0.8) apos 5 t_cross = {machs[-1][1]:.3e}, "
          f"Mach rms ponderado = {machs[-1][2]:.3e}")
    return dict(mach_history=machs)


def main():
    os.makedirs(FIG, exist_ok=True)
    t0 = time.time()
    sod, ords, prof = test_sod()
    sed, sim_sed = test_sedov()
    hs = test_hydrostatic()
    print(f"tempo total {time.time() - t0:.1f} s")

    fig, ax = plt.subplots(1, 3, figsize=(14, 4))
    x, rn, re = prof[400]
    ax[0].plot(x, re, "k-", lw=1.5, label="solucao exata")
    ax[0].plot(x, rn, ".", ms=3, color="#2b6cb0", label="hydro2d (nx=400)")
    ax[0].set_xlabel("x"); ax[0].set_ylabel(r"$\rho$"); ax[0].legend()
    ax[0].set_title(f"Sod: L1 converge com ordem ~{np.mean(ords):.2f}")
    ax[1].loglog(sed["t"], sed["R"], "o", color="#c05621", label="simulacao")
    tt = np.array(sed["t"])
    ax[1].loglog(tt, sed["xi0"] * tt**0.5, "k--", label=r"$R\propto t^{1/2}$ (Sedov)")
    ax[1].set_xlabel("t"); ax[1].set_ylabel(r"$R_{\rm choque}$"); ax[1].legend()
    ax[1].set_title(f"Sedov 2D: expoente = {sed['slope']:.3f}")
    r, u, v, pp = sim_sed.primitive()
    ax[2].imshow(r[sim_sed.interior].T, origin="lower", extent=(-1, 1, -1, 1), cmap="magma")
    ax[2].set_title("Sedov: densidade em t=0.25 (simetria)")
    fig.tight_layout()
    fig.savefig(os.path.join(FIG, "hydro_validation.png"), dpi=130)

    with open(os.path.join(RES, "hydro_validation.json"), "w") as f:
        json.dump(dict(sod=sod, sod_orders=ords, sedov=sed, hydrostatic=hs), f, indent=2)


if __name__ == "__main__":
    main()
