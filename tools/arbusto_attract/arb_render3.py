"""arb_render3.py - matte, two-sided shading with per-face AO and sun shadow (what a baked VAT + simple material gives).

col = albedo * ( sky_fill(normal) * AO  +  key * soft_lambert * shadow )  + faint velvet at grazing angles
No specular (matte). Normals = the deformed surface's own normals, flipped toward the viewer on each face.
"""
import numpy as np
from arb_render import _raster, lin2srgb


def render3(P, Nrm, tris, alb, aoF, aoB, shF, shB, cam, L, pal, ss=2, ground=True, haze=160.0, gshadow=None):
    L = np.asarray(L, float); L = L / np.linalg.norm(L)
    W, H = cam['W'] * ss, cam['H'] * ss; fl = cam['fl'] * ss
    d = P - cam['eye']
    zc = d @ cam['f']; xc = d @ cam['r']; yc = d @ cam['u']
    sx = W / 2 + fl * xc / np.maximum(zc, 1e-6); sy = H / 2 - fl * yc / np.maximum(zc, 1e-6)
    depth = np.full((H, W), 1e9); tid = np.full((H, W), -1, np.int64)
    b1 = np.zeros((H, W)); b2 = np.zeros((H, W))
    _raster(sx, sy, zc, tris, W, H, depth, tid, b1, b2)
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    rays = (cam['f'][None, None] * fl + cam['r'][None, None] * (xx - W / 2)[..., None]
            - cam['u'][None, None] * (yy - H / 2)[..., None])
    rays /= np.linalg.norm(rays, axis=-1, keepdims=True)
    hz = np.clip(rays[..., 2], 0, 1)[..., None] ** 0.6
    img = pal['sky_hor'] * (1 - hz) + pal['sky_top'] * hz
    if ground:
        t = -cam['eye'][2] / np.minimum(rays[..., 2], -1e-6)
        gz = t * (rays @ cam['f'])
        gm = (rays[..., 2] < 0) & (gz < depth)
        gp = cam['eye'] + rays * t[..., None]
        gc = np.broadcast_to(pal['ground'], gp.shape).copy()
        if gshadow is not None:
            gc = gc * gshadow(gp)[..., None]
        fog = 1 - np.exp(-t / haze)
        gc = gc * (1 - fog[..., None]) + pal['sky_hor'] * fog[..., None]
        img = np.where(gm[..., None], gc, img)
    m = tid >= 0
    if m.any():
        tt = tid[m]; w1 = b1[m]; w2 = b2[m]; w0 = 1 - w1 - w2
        i0, i1, i2 = tris[tt, 0], tris[tt, 1], tris[tt, 2]
        li = lambda a: (a[i0].T * w0 + a[i1].T * w1 + a[i2].T * w2).T
        n = li(Nrm); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        pos = li(P); vd = cam['eye'] - pos; dist = np.linalg.norm(vd, axis=1); vd /= dist[:, None]
        back = (n * vd).sum(1) < 0
        n[back] *= -1
        ao = np.where(back, li(aoB), li(aoF)); sh = np.where(back, li(shB), li(shF))
        al = li(alb)
        ao = np.clip(ao, 0, 1) ** 1.25
        ndl = (n * L).sum(1)
        key = np.clip((ndl + 0.15) / 1.15, 0, 1) ** 1.5 * sh
        up = n[:, 2:3] * 0.5 + 0.5
        sky = pal['fill'] * up + pal['bounce'] * (1 - up)
        sheen = (np.clip(1 - np.abs((n * vd).sum(1)), 0, 1) ** 4 * 0.10)[:, None] * pal['fill']
        col = al * (sky * ao[:, None] + pal['key'] * key[:, None]) + sheen * ao[:, None]
        fog = (1 - np.exp(-dist / haze))[:, None]
        img[m] = col * (1 - fog) + pal['sky_hor'] * fog
    img = img / (1 + 0.15 * img)
    out = lin2srgb(img * 1.05)
    return out.reshape(cam['H'], ss, cam['W'], ss, 3).mean((1, 3))
