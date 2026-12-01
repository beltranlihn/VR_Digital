"""mb_raymarch.py - el raymarch de M_BreathBlob_SC (Custom_0), portado linea por linea, en numba.
Solo forma + cobertura de borde + normal (lo que pide el veredicto). El sombreado se reduce al lerp
ColorShadow->ColorLight por dot(n, L) (sin el giro de GradPhase ni el campo de flujo: FlowAmt = 0 en la instancia).
"""
import math
import numpy as np
from numba import njit, prange


@njit(cache=True)
def _field(px, py, pz, P, R, k):
    res = 100000.0
    for j in range(P.shape[0]):
        dx = px - P[j, 0]; dy = py - P[j, 1]; dz = pz - P[j, 2]
        ds = math.sqrt(dx * dx + dy * dy + dz * dz) - R[j]
        h = min(max(0.5 + 0.5 * (res - ds) / k, 0.0), 1.0)
        res = res + (ds - res) * h - k * h * (1.0 - h)
    return res


@njit(cache=True)
def _dir(cam, tanh, W, H, x, y):
    u = ((x + 0.5) / W * 2.0 - 1.0) * tanh * W / H
    v = (1.0 - (y + 0.5) / H * 2.0) * tanh
    fx, fy, fz = cam[3], cam[4], cam[5]
    rx, ry, rz = cam[6], cam[7], cam[8]
    ux, uy, uz = cam[9], cam[10], cam[11]
    dx = fx + u * rx + v * ux; dy = fy + u * ry + v * uy; dz = fz + u * rz + v * uz
    l = math.sqrt(dx * dx + dy * dy + dz * dz)
    return dx / l, dy / l, dz / l


@njit(parallel=True, cache=True)
def raymarch(cam, tanh, W, H, P, R, Rad, Smth, NSteps, EdgeW, out_hit, out_cov, out_n, out_t, out_p):
    N = P.shape[0]
    bR = 0.0
    for j in range(N):
        bR = max(bR, math.sqrt(P[j, 0] ** 2 + P[j, 1] ** 2 + P[j, 2] ** 2) + R[j])
    eps = Rad * 0.02
    bRad = bR + Smth
    ox, oy, oz = cam[0], cam[1], cam[2]
    for y in prange(H):
        for x in range(W):
            rdx, rdy, rdz = _dir(cam, tanh, W, H, x, y)
            # fwidth(rd): |ddx| + |ddy| por componente
            ax, ay, az = _dir(cam, tanh, W, H, x + 1, y)
            bx, by, bz = _dir(cam, tanh, W, H, x, y + 1)
            fwx = abs(ax - rdx) + abs(bx - rdx); fwy = abs(ay - rdy) + abs(by - rdy); fwz = abs(az - rdz) + abs(bz - rdz)
            pixA = max(math.sqrt(fwx * fwx + fwy * fwy + fwz * fwz), 1e-5)
            out_hit[y, x] = 0.0; out_cov[y, x] = 0.0; out_t[y, x] = 1e9
            bb = ox * rdx + oy * rdy + oz * rdz
            cc = ox * ox + oy * oy + oz * oz - bRad * bRad
            disc = bb * bb - cc
            if disc < 0.0:
                continue
            sq = math.sqrt(disc)
            t = max(-bb - sq, 0.0)
            maxT = -bb + sq
            hit = 0.0
            px = ox; py = oy; pz = oz
            minR = 100000.0
            bpx = ox; bpy = oy; bpz = oz
            for i in range(NSteps):
                px = ox + rdx * t; py = oy + rdy * t; pz = oz + rdz * t
                res = _field(px, py, pz, P, R, Smth)
                rr = (res - eps) / max(t * pixA, 0.0001)
                if rr < minR:
                    minR = rr; bpx = px; bpy = py; bpz = pz
                if res < eps:
                    hit = 1.0
                    break
                t += max(res, eps)
                if t > maxT:
                    break
            if hit > 0.5:
                cov = 1.0
            else:
                e = min(max(minR / EdgeW, 0.0), 1.0)
                cov = 1.0 - e * e * (3.0 - 2.0 * e)
            out_hit[y, x] = hit
            out_cov[y, x] = cov
            if hit > 0.5:
                out_t[y, x] = t
            if cov > 0.002:
                if hit > 0.5:
                    nx, ny, nz = px, py, pz
                else:
                    nx, ny, nz = bpx, bpy, bpz
                out_p[y, x, 0] = nx; out_p[y, x, 1] = ny; out_p[y, x, 2] = nz
                o = Rad * 0.06
                dc = _field(nx, ny, nz, P, R, Smth)
                gx = _field(nx + o, ny, nz, P, R, Smth) - dc
                gy = _field(nx, ny + o, nz, P, R, Smth) - dc
                gz = _field(nx, ny, nz + o, P, R, Smth) - dc
                l = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-5
                out_n[y, x, 0] = gx / l; out_n[y, x, 1] = gy / l; out_n[y, x, 2] = gz / l


def make_cam(eye, target, up=(0, 0, 1)):
    eye = np.asarray(eye, float); f = np.asarray(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(up, f); r /= np.linalg.norm(r)      # UE (mano izquierda): mirando +X, la derecha es +Y
    u = np.cross(f, r); u /= np.linalg.norm(u)
    return np.concatenate([eye, f, r, u])


def render_raymarch(P, R, Rad, Smth, cam, tanh, W, H, NSteps=64, EdgeW=1.5):
    hit = np.zeros((H, W)); cov = np.zeros((H, W)); n = np.zeros((H, W, 3)); t = np.zeros((H, W))
    p = np.zeros((H, W, 3))
    raymarch(cam, tanh, W, H, P, R, Rad, Smth, NSteps, EdgeW, hit, cov, n, t, p)
    render_raymarch.last_p = p
    return hit, cov, n, t


def shade(n, cov, bright, par, bg=(0.50, 0.56, 0.82)):
    L = np.array(par['L'])
    a = np.clip((n @ L) * 0.5 + 0.5, 0, 1)[..., None]
    col = (np.array(par['ColorShadow']) * (1 - a) + np.array(par['ColorLight']) * a) * bright
    out = col * cov[..., None] + np.array(bg) * (1 - cov[..., None])
    return np.clip(out, 0, 1) ** (1 / 2.2)
