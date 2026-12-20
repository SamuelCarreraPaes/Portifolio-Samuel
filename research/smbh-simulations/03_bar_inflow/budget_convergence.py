"""
Diagnostico do balanco de momento angular (modulo 03).

Na bateria principal, o balanco dJ(<R)/dt = torque - fluxo - J_acretado
fechou com residuo de 40-85%. Duas explicacoes possiveis:
  (a) erro do METODO de medida (fluxo estimado num anel de largura finita);
  (b) nao-conservacao NUMERICA do momento angular: esquemas de volumes finitos
      cartesianos conservam exatamente massa e momento linear, mas nao L_z.
Teste: o mesmo metodo de anel e aplicado a MASSA, que o esquema conserva
exatamente. Se o balanco de massa fecha e o de L_z nao, vale (b); nesse
caso o residuo de L_z deve cair com a resolucao.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bar_inflow as B  # noqa: E402

R0 = 0.3


def budgets(n, a_m=0.04, t_end=None, w_phys=0.06):
    t_end = t_end if t_end is not None else 2.5 * B.T_RAMP
    rec = dict(t=[], M=[], Mflux=[], Macc=[], J=[], Jflux=[], Jacc=[], tq=[])
    s_holder = {}

    # reaproveita run() mas com callback proprio: reimplementa o laco
    s = B.Hydro2D(n, n, (-2, 2), (-2, 2), isothermal=True, cs2=B.CS**2, bc="outflow",
                  cfl=0.4, rho_floor=1e-6)
    R = np.sqrt(s.X**2 + s.Y**2)
    sigma = np.exp(-(R / 1.6) ** 8) + 1e-3
    vc = B.V0 * R / np.sqrt(R**2 + B.RC**2)
    dlnS = -8 * (R / 1.6) ** 8 * np.exp(-(R / 1.6) ** 8) / sigma
    vphi = np.sqrt(np.maximum(vc**2 + B.CS**2 * dlnS, 0))
    phi = np.arctan2(s.Y, s.X)
    s.set_primitive(sigma, -vphi * np.sin(phi), vphi * np.cos(phi), sigma * B.CS**2)
    s.gravity = B.make_gravity(a_m)
    state = dict(M_acc=0.0, J_acc=0.0)
    s.source = B.make_sink(state)

    def cb(sim):
        rho, u, v, p = sim.primitive()
        sl = sim.interior
        x, y = sim.X[sl], sim.Y[sl]
        Rr = np.sqrt(x**2 + y**2)
        dA = sim.dx * sim.dy
        ins = Rr < R0
        w = w_phys if w_phys else 1.5 * sim.dx
        ring = np.abs(Rr - R0) < w / 2
        vR = (x * u[sl] + y * v[sl]) / np.maximum(Rr, 1e-12)
        lz = x * v[sl] - y * u[sl]
        gx, gy = B.make_gravity(a_m)(sim, sim.t)
        rec["t"].append(sim.t)
        rec["M"].append(np.sum(rho[sl][ins]) * dA)
        rec["Mflux"].append(np.sum((rho[sl] * vR)[ring]) * dA / w)
        rec["Macc"].append(state["M_acc"])
        rec["J"].append(np.sum((rho[sl] * lz)[ins]) * dA)
        rec["Jflux"].append(np.sum((rho[sl] * vR * lz)[ring]) * dA / w)
        rec["Jacc"].append(state["J_acc"])
        rec["tq"].append(np.sum((rho[sl] * (x * gy[sl] - y * gx[sl]))[ins]) * dA)

    s.run(t_end, callback=cb, every=0.02)
    t = np.array(rec["t"])
    late = t > 1.5 * B.T_RAMP
    T = t[late][-1] - t[late][0]

    def integ(a):
        a = np.array(a)[late]
        return np.trapezoid(a, t[late])

    # balancos integrados no tempo (menos ruidosos que derivadas)
    dM = rec["M"][-1] - np.array(rec["M"])[late][0]
    M_out = integ(rec["Mflux"]) + (rec["Macc"][-1] - np.array(rec["Macc"])[late][0])
    dJ = rec["J"][-1] - np.array(rec["J"])[late][0]
    J_terms = integ(rec["tq"]) - integ(rec["Jflux"]) - (rec["Jacc"][-1] - np.array(rec["Jacc"])[late][0])
    scaleM = abs(integ(rec["Mflux"])) + abs(rec["Macc"][-1] - np.array(rec["Macc"])[late][0])
    scaleJ = abs(integ(rec["tq"])) + abs(integ(rec["Jflux"]))
    out = dict(n=n, a_m=a_m, w_phys=w_phys, window=T,
               mass_residual_rel=float((dM + M_out) / scaleM),
               J_residual_rel=float((dJ - J_terms) / scaleJ),
               J_numerical_torque_over_grav_torque=float((dJ - J_terms) / integ(rec["tq"])))
    print(json.dumps(out))
    return out


if __name__ == "__main__":
    res = [budgets(n, w_phys=None) for n in (128, 256, 384)]  # anel de 1.5 celula
    res += [budgets(n, w_phys=0.06) for n in (128, 256, 384)]  # anel de largura fisica fixa
    res += [budgets(256, a_m=0.0, w_phys=0.06)]  # controle sem barra
    with open(os.path.join(ROOT, "results", "bar_budget_convergence.json"), "w") as f:
        json.dump(res, f, indent=2)
