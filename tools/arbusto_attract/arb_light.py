"""arb_light.py - matte lighting with REAL occlusion for the prototype.

  - sun shadow: depth map from the sun direction (orthographic), per vertex;
  - ambient occlusion: visibility over ~40 directions of the upper hemisphere, weighted by the normal, computed for
    BOTH faces of each sheet (two-sided sheets);
In the engine the AO can be baked per growth frame next to the vertex animation (one channel), and the sun shadow
comes from the same bake or from a cheap per-vertex term.
"""
import math
import numpy as np
from numba import njit, prange


@njit(cache=True)
def _depth_ortho(u, v, z, tris, N, umin, vmin, cell, depth):
    for t in range(tris.shape[0]):
        i0, i1, i2 = tris[t, 0], tris[t, 1], tris[t, 2]
        x0 = (u[i0] - umin) / cell; y0 = (v[i0] - vmin) / cell
        x1 = (u[i1] - umin) / cell; y1 = (v[i1] - vmin) / cell
        x2 = (u[i2] - umin) / cell; y2 = (v[i2] - vmin) / cell
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-12:
            continue
        xa = max(int(min(x0, x1, x2)), 0); xb = min(int(max(x0, x1, x2)) + 1, N - 1)
        ya = max(int(min(y0, y1, y2)), 0); yb = min(int(max(y0, y1, y2)) + 1, N - 1)
        for py in range(ya, yb + 1):
            fy = py + 0.5
            for px in range(xa, xb + 1):
                fx = px + 0.5
                w0 = ((x1 - fx) * (y2 - fy) - (x2 - fx) * (y1 - fy)) / area
                w1 = ((x2 - fx) * (y0 - fy) - (x0 - fx) * (y2 - fy)) / area
                w2 = 1.0 - w0 - w1
                if w0 < -1e-4 or w1 < -1e-4 or w2 < -1e-4:
                    continue
                zz = w0 * z[i0] + w1 * z[i1] + w2 * z[i2]
                if zz < depth[py, px]:
                    depth[py, px] = zz


@njit(cache=True, parallel=True)
def _lookup(u, v, z, umin, vmin, cell, N, depth, bias, out):
    for i in prange(u.shape[0]):
        fx = (u[i] - umin) / cell; fy = (v[i] - vmin) / cell
        # 3x3 PCF for soft results
        acc = 0.0
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                px = int(fx) + dx; py = int(fy) + dy
                if px < 0 or py < 0 or px >= N or py >= N:
                    acc += 1.0
                elif z[i] <= depth[py, px] + bias:
                    acc += 1.0
        out[i] = acc / 9.0


def visibility(P, tris, d, N=320, bias=0.012, offset=None):
    """1 where the vertex is lit from direction d (unit, pointing TOWARD the light)."""
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    a = np.array([1.0, 0, 0]) if abs(d[0]) < 0.9 else np.array([0, 1.0, 0])
    e1 = np.cross(d, a); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    Q = P if offset is None else P + offset
    u = P @ e1; v = P @ e2; z = -(P @ d)                 # depth: smaller = closer to the light
    uq = Q @ e1; vq = Q @ e2; zq = -(Q @ d)
    umin, umax = u.min() - 0.05, u.max() + 0.05; vmin, vmax = v.min() - 0.05, v.max() + 0.05
    cell = max(umax - umin, vmax - vmin) / N
    depth = np.full((N, N), 1e9)
    _depth_ortho(u, v, z, tris, N, umin, vmin, cell, depth)
    out = np.zeros(len(P))
    _lookup(uq, vq, zq, umin, vmin, cell, N, depth, bias, out)
    return out


def hemi_dirs(n=40, seed=0):
    rng = np.random.default_rng(seed)
    D = []
    i = 0
    while len(D) < n:
        # fibonacci-ish over the upper hemisphere (plus a little below the horizon for bounce)
        z = 1.0 - (i + 0.5) / n * 1.15
        r = math.sqrt(max(0.0, 1 - z * z)); ph = i * 2.39996
        D.append([r * math.cos(ph), r * math.sin(ph), z]); i += 1
    return np.array(D)


def ambient_occlusion(P, tris, Nrm, ndir=40, eps=0.004, N=420, bias=0.004):
    """AO for both faces: returns (ao_front, ao_back) where front = side the vertex normal points to."""
    D = hemi_dirs(ndir)
    accf = np.zeros(len(P)); wf = np.zeros(len(P)); accb = np.zeros(len(P)); wb = np.zeros(len(P))
    for d in D:
        cf = Nrm @ d
        # lift the sample point a hair off the surface on the side being tested
        visf = visibility(P, tris, d, N=N, bias=bias, offset=Nrm * eps)
        visb = visibility(P, tris, d, N=N, bias=bias, offset=-Nrm * eps)
        wpos = np.clip(cf, 0, 1); wneg = np.clip(-cf, 0, 1)
        accf += visf * wpos; wf += wpos
        accb += visb * wneg; wb += wneg
    return accf / np.maximum(wf, 1e-6), accb / np.maximum(wb, 1e-6)
