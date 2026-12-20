"""
Modulo 02 - Codigo hidrodinamico 2D de volumes finitos (Euler, cartesiano).

Esquema
-------
* variaveis conservadas U = (rho, rho*u, rho*v, E)
* reconstrucao linear por partes nas variaveis primitivas, limitador MC
* solver de Riemann HLLC (adiabatico) ou HLL (isotermico)
* integracao temporal SSP-RK2 (Heun), passo limitado por CFL
* termos-fonte: gravidade externa (aceleracao g(x,y,t)) e injecao de
  energia/momento por funcao de usuario (usada no modulo 04)
* contornos: 'outflow' (gradiente nulo), 'periodic' ou 'reflect'

Validacao em test_hydro.py (tubo de choque de Sod contra solucao exata de
Riemann; explosao de Sedov-Taylor contra a lei de similaridade R ~ t^{1/2};
equilibrio hidrostatico).
"""
import numpy as np
from numba import njit, prange

NG = 2  # celulas fantasma


@njit(cache=True, inline="always")
def _mc(dl, dr):
    if dl * dr <= 0.0:
        return 0.0
    s = 1.0 if dl > 0 else -1.0
    return s * min(2.0 * abs(dl), 2.0 * abs(dr), 0.5 * abs(dl + dr))


@njit(cache=True, inline="always")
def _hllc(rL, uL, vL, pL, rR, uR, vR, pR, gamma):
    cL = np.sqrt(gamma * pL / rL)
    cR = np.sqrt(gamma * pR / rR)
    EL = pL / (gamma - 1) + 0.5 * rL * (uL * uL + vL * vL)
    ER = pR / (gamma - 1) + 0.5 * rR * (uR * uR + vR * vR)
    SL = min(uL - cL, uR - cR)
    SR = max(uL + cL, uR + cR)
    # fluxos fisicos
    FL0 = rL * uL; FL1 = rL * uL * uL + pL; FL2 = rL * uL * vL; FL3 = (EL + pL) * uL
    FR0 = rR * uR; FR1 = rR * uR * uR + pR; FR2 = rR * uR * vR; FR3 = (ER + pR) * uR
    if SL >= 0.0:
        return FL0, FL1, FL2, FL3
    if SR <= 0.0:
        return FR0, FR1, FR2, FR3
    Sm = (pR - pL + rL * uL * (SL - uL) - rR * uR * (SR - uR)) / (rL * (SL - uL) - rR * (SR - uR))
    if Sm >= 0.0:
        f = rL * (SL - uL) / (SL - Sm)
        U0 = f; U1 = f * Sm; U2 = f * vL
        U3 = f * (EL / rL + (Sm - uL) * (Sm + pL / (rL * (SL - uL))))
        return (FL0 + SL * (U0 - rL), FL1 + SL * (U1 - rL * uL),
                FL2 + SL * (U2 - rL * vL), FL3 + SL * (U3 - EL))
    else:
        f = rR * (SR - uR) / (SR - Sm)
        U0 = f; U1 = f * Sm; U2 = f * vR
        U3 = f * (ER / rR + (Sm - uR) * (Sm + pR / (rR * (SR - uR))))
        return (FR0 + SR * (U0 - rR), FR1 + SR * (U1 - rR * uR),
                FR2 + SR * (U2 - rR * vR), FR3 + SR * (U3 - ER))


@njit(cache=True, inline="always")
def _hll_iso(rL, uL, vL, rR, uR, vR, cs2):
    cs = np.sqrt(cs2)
    SL = min(uL - cs, uR - cs)
    SR = max(uL + cs, uR + cs)
    FL0 = rL * uL; FL1 = rL * uL * uL + rL * cs2; FL2 = rL * uL * vL
    FR0 = rR * uR; FR1 = rR * uR * uR + rR * cs2; FR2 = rR * uR * vR
    if SL >= 0.0:
        return FL0, FL1, FL2, 0.0
    if SR <= 0.0:
        return FR0, FR1, FR2, 0.0
    k = 1.0 / (SR - SL)
    return ((SR * FL0 - SL * FR0 + SL * SR * (rR - rL)) * k,
            (SR * FL1 - SL * FR1 + SL * SR * (rR * uR - rL * uL)) * k,
            (SR * FL2 - SL * FR2 + SL * SR * (rR * vR - rL * vL)) * k, 0.0)


@njit(parallel=True, cache=True)
def _flux_x(rho, u, v, p, gamma, iso, cs2, F):
    """Fluxos nas interfaces i+1/2 ao longo do eixo 0. F[k, i, j] e o fluxo na
    face entre as celulas i e i+1."""
    nx, ny = rho.shape
    for j in prange(ny):
        for i in range(NG - 1, nx - NG):
            # estado esquerdo: celula i, face direita
            sr = _mc(rho[i, j] - rho[i - 1, j], rho[i + 1, j] - rho[i, j])
            su = _mc(u[i, j] - u[i - 1, j], u[i + 1, j] - u[i, j])
            sv = _mc(v[i, j] - v[i - 1, j], v[i + 1, j] - v[i, j])
            sp = _mc(p[i, j] - p[i - 1, j], p[i + 1, j] - p[i, j])
            rL = rho[i, j] + 0.5 * sr; uL = u[i, j] + 0.5 * su
            vL = v[i, j] + 0.5 * sv; pL = p[i, j] + 0.5 * sp
            # estado direito: celula i+1, face esquerda
            sr = _mc(rho[i + 1, j] - rho[i, j], rho[i + 2, j] - rho[i + 1, j])
            su = _mc(u[i + 1, j] - u[i, j], u[i + 2, j] - u[i + 1, j])
            sv = _mc(v[i + 1, j] - v[i, j], v[i + 2, j] - v[i + 1, j])
            sp = _mc(p[i + 1, j] - p[i, j], p[i + 2, j] - p[i + 1, j])
            rR = rho[i + 1, j] - 0.5 * sr; uR = u[i + 1, j] - 0.5 * su
            vR = v[i + 1, j] - 0.5 * sv; pR = p[i + 1, j] - 0.5 * sp
            # positividade: se a reconstrucao gerar estado nao fisico, volta a 1a ordem
            if rL <= 0 or pL <= 0 or rR <= 0 or pR <= 0:
                rL = rho[i, j]; uL = u[i, j]; vL = v[i, j]; pL = p[i, j]
                rR = rho[i + 1, j]; uR = u[i + 1, j]; vR = v[i + 1, j]; pR = p[i + 1, j]
            if iso:
                f0, f1, f2, f3 = _hll_iso(rL, uL, vL, rR, uR, vR, cs2)
            else:
                f0, f1, f2, f3 = _hllc(rL, uL, vL, pL, rR, uR, vR, pR, gamma)
            F[0, i, j] = f0; F[1, i, j] = f1; F[2, i, j] = f2; F[3, i, j] = f3


class Hydro2D:
    def __init__(self, nx, ny, xlim, ylim, gamma=5.0 / 3.0, isothermal=False, cs2=1.0,
                 bc="outflow", cfl=0.4, rho_floor=1e-8, p_floor=1e-10):
        self.nx, self.ny = nx, ny
        self.x0, self.x1 = xlim
        self.y0, self.y1 = ylim
        self.dx = (self.x1 - self.x0) / nx
        self.dy = (self.y1 - self.y0) / ny
        self.gamma = gamma
        self.iso = isothermal
        self.cs2 = cs2
        self.bc = bc
        self.cfl = cfl
        self.rho_floor = rho_floor
        self.p_floor = p_floor
        xc = self.x0 + (np.arange(nx + 2 * NG) - NG + 0.5) * self.dx
        yc = self.y0 + (np.arange(ny + 2 * NG) - NG + 0.5) * self.dy
        self.X, self.Y = np.meshgrid(xc, yc, indexing="ij")
        self.U = np.zeros((4, nx + 2 * NG, ny + 2 * NG))
        self.t = 0.0
        self.gravity = None  # funcao (sim, t) -> (gx, gy)
        self.source = None   # funcao (sim, U, t, dt) -> modifica U in-place
        self.e_source_total = 0.0  # energia injetada acumulada (diagnostico)
        self.e_flux_out = 0.0      # energia que saiu pelos contornos (diagnostico)
        self.phi = None            # potencial nas celulas (opcional): contabiliza rho*Phi que sai
        self.phi_flux_out = 0.0    # energia potencial levada pela massa que sai do dominio
        self.e_floor_added = 0.0   # energia criada pelos pisos de pressao (diagnostico)
        self.flux_observer = None  # diagnóstico opcional somente leitura (Fx,Fy,rho,gx,gy)

    # ---------- utilitarios ----------
    @property
    def interior(self):
        return (slice(NG, NG + self.nx), slice(NG, NG + self.ny))

    def set_primitive(self, rho, u, v, p):
        g = self.gamma
        self.U[0] = rho
        self.U[1] = rho * u
        self.U[2] = rho * v
        if self.iso:
            p = rho * self.cs2
        self.U[3] = p / (g - 1) + 0.5 * rho * (u**2 + v**2)
        self.apply_bc(self.U)

    def primitive(self, U=None):
        U = self.U if U is None else U
        rho = np.maximum(U[0], self.rho_floor)
        u = U[1] / rho
        v = U[2] / rho
        if self.iso:
            p = rho * self.cs2
        else:
            p = (self.gamma - 1) * (U[3] - 0.5 * rho * (u**2 + v**2))
            p = np.maximum(p, self.p_floor)
        return rho, u, v, p

    def apply_bc(self, U):
        n = NG
        if self.bc == "periodic":
            U[:, :n, :] = U[:, -2 * n:-n, :]
            U[:, -n:, :] = U[:, n:2 * n, :]
            U[:, :, :n] = U[:, :, -2 * n:-n]
            U[:, :, -n:] = U[:, :, n:2 * n]
        else:
            for k in range(n):
                U[:, k, :] = U[:, n, :]
                U[:, -1 - k, :] = U[:, -n - 1, :]
                U[:, :, k] = U[:, :, n]
                U[:, :, -1 - k] = U[:, :, -n - 1]
            if self.bc == "reflect":
                for k in range(n):
                    U[1, k, :] = -U[1, 2 * n - 1 - k, :]
                    U[1, -1 - k, :] = -U[1, -2 * n + k, :]
                    U[2, :, k] = -U[2, :, 2 * n - 1 - k]
                    U[2, :, -1 - k] = -U[2, :, -2 * n + k]
            elif self.bc == "outflow":
                # impede inflow artificial pelas bordas
                U[1, :n, :] = np.minimum(U[1, :n, :], 0.0)
                U[1, -n:, :] = np.maximum(U[1, -n:, :], 0.0)
                U[2, :, :n] = np.minimum(U[2, :, :n], 0.0)
                U[2, :, -n:] = np.maximum(U[2, :, -n:], 0.0)

    def timestep(self):
        rho, u, v, p = self.primitive()
        c = np.sqrt(self.cs2) if self.iso else np.sqrt(self.gamma * p / rho)
        s = self.interior
        dtx = self.dx / np.max((np.abs(u) + c)[s])
        dty = self.dy / np.max((np.abs(v) + c)[s])
        return self.cfl * min(dtx, dty)

    # ---------- operador espacial ----------
    def rhs(self, U, t):
        self.apply_bc(U)
        rho, u, v, p = self.primitive(U)
        nxg, nyg = rho.shape
        Fx = np.zeros((4, nxg, nyg))
        _flux_x(rho, u, v, p, self.gamma, self.iso, self.cs2, Fx)
        # direcao y: transpoe e troca u<->v
        Fy_t = np.zeros((4, nyg, nxg))
        _flux_x(np.ascontiguousarray(rho.T), np.ascontiguousarray(v.T),
                np.ascontiguousarray(u.T), np.ascontiguousarray(p.T),
                self.gamma, self.iso, self.cs2, Fy_t)
        Fy = np.empty((4, nxg, nyg))
        Fy[0] = Fy_t[0].T
        Fy[1] = Fy_t[2].T  # fluxo de rho*u na direcao y
        Fy[2] = Fy_t[1].T  # fluxo de rho*v na direcao y
        Fy[3] = Fy_t[3].T
        L = np.zeros_like(U)
        s0, s1 = self.interior
        L[:, s0, s1] = -(Fx[:, s0, s1] - Fx[:, NG - 1:NG - 1 + self.nx, s1]) / self.dx \
                       - (Fy[:, s0, s1] - Fy[:, s0, NG - 1:NG - 1 + self.ny]) / self.dy
        # energia que atravessa o contorno do dominio (diagnostico de conservacao)
        eflux = (np.sum(Fx[3, NG + self.nx - 1, s1]) - np.sum(Fx[3, NG - 1, s1])) * self.dy \
              + (np.sum(Fy[3, s0, NG + self.ny - 1]) - np.sum(Fy[3, s0, NG - 1])) * self.dx
        if self.phi is not None:
            ph = self.phi
            ia, ib = NG - 1, NG + self.nx - 1
            ja, jb = NG - 1, NG + self.ny - 1
            pflux = (np.sum(Fx[0, ib, s1] * 0.5 * (ph[ib, s1] + ph[ib + 1, s1]))
                     - np.sum(Fx[0, ia, s1] * 0.5 * (ph[ia, s1] + ph[ia + 1, s1]))) * self.dy \
                  + (np.sum(Fy[0, s0, jb] * 0.5 * (ph[s0, jb] + ph[s0, jb + 1]))
                     - np.sum(Fy[0, s0, ja] * 0.5 * (ph[s0, ja] + ph[s0, ja + 1]))) * self.dx
            eflux = (eflux, pflux)
        else:
            eflux = (eflux, 0.0)
        gx = gy = None
        if self.gravity is not None:
            gx, gy = self.gravity(self, t)
            L[1] += rho * gx
            L[2] += rho * gy
            L[3] += rho * (u * gx + v * gy)
        if self.flux_observer is not None:
            self.flux_observer(Fx, Fy, rho, gx, gy)
        return L, eflux

    def step(self, dt=None, t_max=None):
        if dt is None:
            dt = self.timestep()
        if t_max is not None:
            dt = min(dt, t_max - self.t)
        U0 = self.U
        L0, f0 = self.rhs(U0, self.t)
        U1 = U0 + dt * L0
        self._fix(U1, weight=0.5)  # U1 entra em U2 com peso 1/2
        L1, f1 = self.rhs(U1, self.t + dt)
        U2 = 0.5 * U0 + 0.5 * (U1 + dt * L1)
        self._fix(U2)
        self.e_flux_out += 0.5 * dt * (f0[0] + f1[0])
        self.phi_flux_out += 0.5 * dt * (f0[1] + f1[1])
        if self.source is not None:
            self.source(self, U2, self.t, dt)
            self._fix(U2)
        self.U = U2
        self.apply_bc(self.U)
        self.t += dt
        return dt

    def _fix(self, U, weight=1.0):
        U[0] = np.maximum(U[0], self.rho_floor)
        if self.iso:
            U[3] = U[0] * self.cs2 / (self.gamma - 1) + 0.5 * (U[1]**2 + U[2]**2) / U[0]
        else:
            ekin = 0.5 * (U[1]**2 + U[2]**2) / U[0]
            emin = self.p_floor / (self.gamma - 1)
            add = np.maximum(ekin + emin - U[3], 0.0)
            s = self.interior
            self.e_floor_added += weight * np.sum(add[s]) * self.dx * self.dy
            U[3] = U[3] + add

    def run(self, t_end, callback=None, every=None, verbose=False, max_steps=None):
        n = 0
        next_cb = 0.0
        while self.t < t_end - 1e-14:
            if callback is not None and every is not None and self.t >= next_cb - 1e-14:
                callback(self)
                next_cb += every
            dt = self.step(t_max=t_end)
            n += 1
            if max_steps is not None and n > max_steps:
                raise RuntimeError(f"passo de tempo colapsou: dt={dt:.2e} em t={self.t:.4f}")
            if verbose and n % 200 == 0:
                print(f"  passo {n}  t={self.t:.4f}")
        if callback is not None:
            callback(self)
        return n

    def total(self, k):
        s = self.interior
        return np.sum(self.U[k][s]) * self.dx * self.dy
