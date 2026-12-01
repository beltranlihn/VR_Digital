"""arb_unlit.py - the bush's OWN shader (no scene lights, like the rest of the work: unlit material).

Per pixel (what the Unreal material would do):
  hemi   = lerp(BottomColor, TopColor, N.z*0.5+0.5)             sky/ground gradient
  key    = smoothstep wrap of dot(N, VirtualLightDir)            a light that lives in the material
  ao     = vertex colour, baked ONCE on the final shape          no flicker, no cast shadows
  edge   = rim of each sheet a bit lighter (UV: distance to rim)
  col    = Albedo * (hemi*ao + KeyColor*key*ao^0.5) + soft fresnel milk
Two-sided: back faces use the flipped normal (TwoSidedSign). No ground shadow, no directional light.
WPO life (material): P += N0 * Amp * rimW * sum of 2 slow travelling sines over the rest position.
"""
import numpy as np
from arb_render import _raster, lin2srgb, srgb2lin, look_at

LOOKS = {
    'blue': dict(bg_top=(14, 18, 30), bg_bot=(8, 10, 18), top=(120, 165, 255), bottom=(10, 22, 90),
                 key=(200, 215, 255), alb=(46, 104, 245), rim=(150, 185, 255), cav=(8, 16, 70)),
    'peach': dict(bg_top=(214, 186, 206), bg_bot=(240, 212, 196), top=(255, 236, 222), bottom=(214, 176, 200),
                  key=(255, 222, 190), alb=(246, 186, 158), rim=(255, 234, 218), cav=(196, 150, 186)),
}


def render_unlit(P, Nrm, tris, ao, rr, cam, look='blue', L=(-0.45, -0.55, 0.70), ss=2):
    S = {k: srgb2lin(v) for k, v in LOOKS[look].items()}
    L = np.asarray(L, float); L /= np.linalg.norm(L)
    W, H = cam['W'] * ss, cam['H'] * ss; fl = cam['fl'] * ss
    d = P - cam['eye']
    zc = d @ cam['f']; xc = d @ cam['r']; yc = d @ cam['u']
    sx = W / 2 + fl * xc / np.maximum(zc, 1e-6); sy = H / 2 - fl * yc / np.maximum(zc, 1e-6)
    depth = np.full((H, W), 1e9); tid = np.full((H, W), -1, np.int64)
    b1 = np.zeros((H, W)); b2 = np.zeros((H, W))
    _raster(sx, sy, zc, tris, W, H, depth, tid, b1, b2)
    yy = (np.arange(H) + 0.5)[:, None] / H
    img = np.broadcast_to((S['bg_top'] * (1 - yy) + S['bg_bot'] * yy)[:, None, :], (H, W, 3)).copy()
    m = tid >= 0
    if m.any():
        tt = tid[m]; w1 = b1[m]; w2 = b2[m]; w0 = 1 - w1 - w2
        i0, i1, i2 = tris[tt, 0], tris[tt, 1], tris[tt, 2]
        li = lambda a: (a[i0].T * w0 + a[i1].T * w1 + a[i2].T * w2).T
        n = li(Nrm); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        pos = li(P); vd = cam['eye'] - pos; vd /= np.linalg.norm(vd, axis=1, keepdims=True)
        back = (n * vd).sum(1) < 0
        n[back] *= -1
        a = np.clip(li(ao), 0, 1); r = li(rr)
        hemi = S['bottom'] * (1 - (n[:, 2:3] * 0.5 + 0.5)) + S['top'] * (n[:, 2:3] * 0.5 + 0.5)
        ndl = (n * L).sum(1)
        key = np.clip((ndl + 0.35) / 1.35, 0, 1) ** 1.6
        edge = np.clip((r - 0.86) / 0.14, 0, 1) ** 2
        alb = S['alb'] * (1 - 0.35 * edge[:, None]) + S['rim'] * 0.35 * edge[:, None]
        fres = np.clip(1 - np.abs((n * vd).sum(1)), 0, 1) ** 3
        lit = alb * (hemi * 0.55 + S['key'] * 0.65 * key[:, None]) + S['top'] * (0.10 * fres)[:, None]
        # occlusion goes toward a light cavity tint (lilac / deep blue), never toward black or brown
        col = S['cav'] * (1 - a[:, None]) + lit * a[:, None]
        img[m] = col
    img = img / (1 + 0.12 * img)
    return lin2srgb(img).reshape(cam['H'], ss, cam['W'], ss, 3).mean((1, 3))


def bake_ao(P, tris, Nrm, ndir=48):
    """AO baked once (vertex colour): max of both faces' visibility, so each side reads its own cavities."""
    from arb_light import ambient_occlusion
    aoF, aoB = ambient_occlusion(P, tris, Nrm, ndir=ndir)
    return np.clip(0.5 * (aoF + aoB) * 1.25, 0, 1) ** 1.2


def wpo_life(P0, N0, rr, t, amp=0.018, k1=(4.0, 2.5, 3.0), k2=(-2.5, 3.5, -2.0), w1=0.9, w2=0.6):
    """material World Position Offset: slow travelling sines along the rest normal, strongest at the rims."""
    rim = np.clip((rr - 0.35) / 0.65, 0, 1) ** 1.5
    s = np.sin(P0 @ np.array(k1) - w1 * t) + 0.6 * np.sin(P0 @ np.array(k2) - w2 * t + 1.3)
    return P0 + N0 * (amp * rim * s / 1.6)[:, None]
