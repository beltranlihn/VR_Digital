# mv_fields.py — las juntas del mando v2 como campos con signo (mm) sobre la forma del Touch Plus calculada.
# Todas las juntas son PLANOS: así el corte es exacto (bisect) y la línea sale limpia, sin dientes.
import numpy as np

MM = 0.001


def nrm(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def frames(P):
    """P: vértices (m). Devuelve los planos de diseño del mando derecho (marco del Touch Plus, metros)."""
    F = {}
    # tapa: plano ajustado a la línea de la tapa del original (rms 1,4 mm), centro y normal medidos
    n_cap = nrm((0.059, 0.194, 0.979))
    c_cap = np.array((5.3, 2.35, -1.29)) * MM
    F['cap'] = (n_cap, c_cap)
    h = (P - c_cap) @ n_cap
    # eje del mango: PCA de lo que está > 22 mm bajo la tapa
    H = P[h < -0.022]
    cH = H.mean(0)
    u, s, vt = np.linalg.svd(H - cH)
    a = vt[0]
    if a[2] > 0:
        a = -a                                   # hacia la punta del mango (abajo)
    t = (P - cH) @ a
    F['axis'] = (a, cH, float(t.max()))
    # adelante = hacia donde apunta (−y), en el plano de la tapa
    fwd = nrm(np.array((0, -1.0, 0)) - np.dot((0, -1.0, 0), n_cap) * n_cap)
    F['fwd'] = fwd
    side = nrm(np.cross(a, fwd))                 # costado del mango
    F['side'] = side
    return F


def plane_from(n, c):
    n = nrm(n)
    return n, np.asarray(c, dtype=float)


def rot(v, axis, deg):
    """Rodrigues."""
    axis = nrm(axis)
    th = np.radians(deg)
    v = np.asarray(v, dtype=float)
    return v * np.cos(th) + np.cross(axis, v) * np.sin(th) + axis * np.dot(axis, v) * (1 - np.cos(th))
