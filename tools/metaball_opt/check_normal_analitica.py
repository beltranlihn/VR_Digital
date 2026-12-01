"""check_normal_analitica.py - la normal ANALITICA (grad del smooth-min, 1 evaluacion) contra la normal por diferencias del
material (4 evaluaciones, o = Rad*0.06), con el sombreado completo, sobre los pixeles de la malla. Criterio: p99 <= 2/255."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from mb_field import BlobFieldGrad
from mb_shading import BlobNormalFD, BlobShade, to_srgb
import run_shading as rs
import mb_mesh
from scipy import ndimage

def analytic(p, P, R, k):
    out = np.zeros_like(p)
    for i in range(len(p)):
        f, gx, gy, gz = BlobFieldGrad(p[i, 0], p[i, 1], p[i, 2], P, R, k)
        out[i] = (gx, gy, gz)
    return out / np.linalg.norm(out, axis=1, keepdims=True)

cases = [('reposo', 75.0, 0, 0, 6.0, 0.25), ('inhalar', 75.0, 1, 1, 2.0, 0.25), ('exhalar', 75.0, -1, 1, 11.0, 0.25),
         ('union', 23.95, 0, 0, 4.0, 0.25), ('cuello_exh', 68.84, -0.3, 1, 4.0, 0.95)]
for name, T, S, On, gph, mot in cases:
    P, R, k, br, rad = rs.state(T, S, On)
    dirs, F = mb_mesh.ico(5)
    V = np.zeros((6 * len(dirs), 3)); mb_mesh.build_vertices(dirs, P, R, k, rad * 0.02, 12, 2, True, V)
    W = H = 1200
    zb = np.zeros((H, W)); pb = np.zeros((H, W, 3)); ib = np.zeros((H, W), dtype=np.int64)
    mb_mesh.rasterize(V, F, len(dirs), rs.CAM, rs.TANH, W, H, P, R, k, False, 0.0, zb, pb, ib)
    m = ib >= 0
    p = pb[m]
    a = to_srgb(BlobShade(p, BlobNormalFD(p, P, R, k, rad), gph, mot, br))
    b = to_srgb(BlobShade(p, analytic(p, P, R, k), gph, mot, br))
    d = np.abs(a - b).max(axis=1) * 255
    full = np.zeros((H, W)); full[m] = d
    body = ndimage.binary_erosion(m, iterations=2)
    edge = m & ~body
    print('%-11s cuerpo p50 %.2f p99 %.2f max %.1f | borde p99 %.2f | px %d' % (name, np.percentile(full[body], 50), np.percentile(full[body], 99), full[body].max(), np.percentile(full[edge], 99), m.sum()))
