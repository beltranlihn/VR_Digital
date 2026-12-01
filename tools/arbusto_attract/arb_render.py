"""arb_render.py - small z-buffer rasterizer + the bush shading (the one that would go to the Quest material).

Shading = OPAQUE, matte, two-sided, unlit-custom (no engine lights, like the rest of the project):
  albedo by layer (inner warm coral -> outer pale cream) and a per-rosette tint
  + wrap diffuse from a low warm sun + sky/ground ambient
  + FAKE translucency: thin edges glow when the sun is behind them (no real translucency: fill-rate)
  + soft occlusion baked from layer and position along the petal
  + distance haze toward the horizon colour
"""
import math
import numpy as np
from numba import njit


def srgb2lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin2srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def look_at(eye, tgt, fov_deg, W, H):
    eye = np.array(eye, float); tgt = np.array(tgt, float)
    f = tgt - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    fl = 0.5 * H / math.tan(math.radians(fov_deg) / 2)
    return dict(eye=eye, f=f, r=r, u=u, fl=fl, W=W, H=H)


@njit(cache=True)
def _raster(sx, sy, sz, tris, W, H, depth, tid, b1, b2):
    for t in range(tris.shape[0]):
        i0, i1, i2 = tris[t, 0], tris[t, 1], tris[t, 2]
        if sz[i0] <= 0.05 or sz[i1] <= 0.05 or sz[i2] <= 0.05:
            continue
        x0, y0, x1, y1, x2, y2 = sx[i0], sy[i0], sx[i1], sy[i1], sx[i2], sy[i2]
        area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(area) < 1e-9:
            continue
        xmin = max(int(math.floor(min(x0, x1, x2))), 0); xmax = min(int(math.ceil(max(x0, x1, x2))), W - 1)
        ymin = max(int(math.floor(min(y0, y1, y2))), 0); ymax = min(int(math.ceil(max(y0, y1, y2))), H - 1)
        if xmin > xmax or ymin > ymax:
            continue
        iz0, iz1, iz2 = 1.0 / sz[i0], 1.0 / sz[i1], 1.0 / sz[i2]
        for py in range(ymin, ymax + 1):
            fy = py + 0.5
            for px in range(xmin, xmax + 1):
                fx = px + 0.5
                w0 = ((x1 - fx) * (y2 - fy) - (x2 - fx) * (y1 - fy)) / area
                w1 = ((x2 - fx) * (y0 - fy) - (x0 - fx) * (y2 - fy)) / area
                w2 = 1.0 - w0 - w1
                if w0 < 0 or w1 < 0 or w2 < 0:
                    continue
                iz = w0 * iz0 + w1 * iz1 + w2 * iz2
                z = 1.0 / iz
                if z < depth[py, px]:
                    depth[py, px] = z
                    tid[py, px] = t
                    b1[py, px] = w1 * iz1 * z
                    b2[py, px] = w2 * iz2 * z


SUN_DIR = np.array([0.45, -0.75, 0.33]); SUN_DIR = SUN_DIR / np.linalg.norm(SUN_DIR)   # toward the sun (behind, low)
PAL = dict(
    inner=srgb2lin((242, 166, 136)), mid=srgb2lin((249, 202, 176)), outer=srgb2lin((253, 230, 216)),
    lilac=srgb2lin((214, 178, 206)), peach=srgb2lin((250, 196, 150)),
    sun=srgb2lin((255, 214, 170)) * 1.25, sky_top=srgb2lin((186, 160, 190)), sky_hor=srgb2lin((246, 206, 180)),
    ground=srgb2lin((240, 222, 210)), bounce=srgb2lin((240, 196, 176)),
    cavity=srgb2lin((200, 150, 196)), glow=srgb2lin((255, 165, 100)),
)


def sky(dirs):
    h = np.clip(dirs[..., 2], 0, 1)
    c = PAL['sky_hor'] * (1 - h[..., None] ** 0.55) + PAL['sky_top'] * (h[..., None] ** 0.55)
    sd = np.clip((dirs * SUN_DIR).sum(-1), 0, 1)
    return c + PAL['sun'] * 0.35 * sd[..., None] ** 24 + PAL['sky_hor'] * 0.15 * sd[..., None] ** 4


def render(P, N, tris, attr, cam, ss=2, ground=True, haze=140.0, contact=None):
    """attr: dict of per-vertex arrays lf, v, s, rseed. Returns sRGB float image (H, W, 3)."""
    W, H = cam['W'] * ss, cam['H'] * ss; fl = cam['fl'] * ss
    d = P - cam['eye']
    zc = d @ cam['f']; xc = d @ cam['r']; yc = d @ cam['u']
    sx = W / 2 + fl * xc / np.maximum(zc, 1e-6); sy = H / 2 - fl * yc / np.maximum(zc, 1e-6)
    depth = np.full((H, W), 1e9); tid = np.full((H, W), -1, np.int64)
    b1 = np.zeros((H, W)); b2 = np.zeros((H, W))
    _raster(sx, sy, zc, tris, W, H, depth, tid, b1, b2)

    # view rays
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    rays = (cam['f'][None, None] * fl + cam['r'][None, None] * (xx - W / 2)[..., None]
            - cam['u'][None, None] * (yy - H / 2)[..., None])
    rays /= np.linalg.norm(rays, axis=-1, keepdims=True)
    img = sky(rays)

    if ground:
        t = -cam['eye'][2] / np.minimum(rays[..., 2], -1e-6)
        gz = t * (rays @ cam['f'])
        gm = (rays[..., 2] < 0) & (gz < depth)
        gp = cam['eye'] + rays * t[..., None]
        gcol = PAL['ground'] * (0.62 + 0.38 * SUN_DIR[2] * 2.0)
        # long soft sand undulation, very subtle
        und = 0.03 * np.sin(gp[..., 0] * 0.9 + np.sin(gp[..., 1] * 0.7) * 1.5)
        gc = gcol[None, None] * (1 + und[..., None])
        if contact is not None:
            for (cx, cy, rad) in contact:
                dd = np.hypot(gp[..., 0] - cx, gp[..., 1] - cy)
                gc = gc * (1 - 0.30 * np.exp(-((np.maximum(dd - rad * 0.55, 0)) / (0.35 * rad)) ** 2))[..., None]
        fog = 1 - np.exp(-t / haze)
        gc = gc * (1 - fog[..., None]) + sky(rays * np.array([1, 1, 0.0]) + np.array([0, 0, 0.02]))[..., :] * fog[..., None]
        img = np.where(gm[..., None], gc, img)
        depth = np.where(gm, gz, depth)

    m = tid >= 0
    if m.any():
        tt = tid[m]; w1 = b1[m]; w2 = b2[m]; w0 = 1 - w1 - w2
        i0, i1, i2 = tris[tt, 0], tris[tt, 1], tris[tt, 2]
        lerp = lambda a: a[i0] * w0 + a[i1] * w1 + a[i2] * w2
        n = lerp(N[:, 0])[:, None] * [1, 0, 0] + lerp(N[:, 1])[:, None] * [0, 1, 0] + lerp(N[:, 2])[:, None] * [0, 0, 1]
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
        pos = lerp(P[:, 0])[:, None] * [1, 0, 0] + lerp(P[:, 1])[:, None] * [0, 1, 0] + lerp(P[:, 2])[:, None] * [0, 0, 1]
        vd = cam['eye'] - pos; dist = np.linalg.norm(vd, axis=1); vd /= dist[:, None]
        flip = (n * vd).sum(1) < 0
        n[flip] *= -1
        lf = lerp(attr['lf']); v = lerp(attr['v']); rs = lerp(attr['rseed'])
        # albedo: inner warm -> outer pale, plus a per-rosette tint between peach and lilac
        t1 = np.clip(lf * 0.85 + v * 0.35, 0, 1)[:, None]
        alb = np.where(t1 < 0.5, PAL['inner'] * (1 - 2 * t1) + PAL['mid'] * 2 * t1,
                       PAL['mid'] * (2 - 2 * t1) + PAL['outer'] * (2 * t1 - 1))
        tint = np.where((rs < 0.5)[:, None], PAL['peach'], PAL['lilac'])
        alb = alb * 0.78 + tint * 0.22 * (0.4 + 0.6 * lf[:, None])
        ndl = (n * SUN_DIR).sum(1)
        wrap = 0.55
        diff = np.clip((ndl + wrap) / (1 + wrap), 0, 1)
        occ = (0.35 + 0.65 * np.clip(lf, 0, 1) ** 0.8) * (0.30 + 0.70 * np.clip(v, 0, 1) ** 1.2)
        amb = PAL['bounce'] * (1 - (n[:, 2:3] * 0.5 + 0.5)) + PAL['sky_top'] * (n[:, 2:3] * 0.5 + 0.5)
        cav = PAL['cavity'] * (1 - occ)[:, None] * 0.45          # deep gaps go lilac, never brown
        thin = 0.25 + 0.75 * np.clip((v - 0.35) / 0.65, 0, 1)
        back = np.clip(-ndl, 0, 1) * 0.55 + np.clip(-(vd * SUN_DIR).sum(1), 0, 1) ** 3 * 0.75
        trans = (thin * back)[:, None] * PAL['glow'] * (alb ** 1.4) * 1.6
        rim = (np.clip((v - 0.88) / 0.12, 0, 1) ** 2 * 0.18)[:, None] * PAL['outer']
        milk = (np.clip(1 - np.abs((n * vd).sum(1)), 0, 1) ** 3 * 0.20)[:, None] * PAL['outer']
        col = alb * (amb * 0.62 * occ[:, None] + PAL['sun'] * 0.72 * (diff * (0.35 + 0.65 * occ))[:, None]) \
            + trans + rim + milk + cav
        fog = (1 - np.exp(-dist / haze))[:, None]
        hz = sky(np.tile([[0, 0, 0.03]], (len(dist), 1)) + (-vd) * [1, 1, 0])
        col = col * (1 - fog) + hz * fog
        img[m] = col

    img = img / (1 + 0.18 * img)   # soft shoulder
    out = lin2srgb(img * 1.12)
    out = out.reshape(cam['H'], ss, cam['W'], ss, 3).mean((1, 3))
    return out


WRAP = 0.45


def render2(P, N, tris, alb, occ, thin, cam, ss=2, ground=True, haze=140.0, contact=None, pal=None, sun=None):
    """generic version: per-vertex albedo (n,3), occlusion (n), thinness (n). pal/sun override the palette."""
    global PAL, SUN_DIR
    keep = (PAL, SUN_DIR)
    if pal is not None:
        PAL = {**PAL, **pal}
    if sun is not None:
        SUN_DIR = np.array(sun, float) / np.linalg.norm(sun)
    try:
        A = dict(lf=occ, v=thin, s=thin, rseed=thin)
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
        img = sky(rays)
        if ground:
            t = -cam['eye'][2] / np.minimum(rays[..., 2], -1e-6)
            gz = t * (rays @ cam['f'])
            gm = (rays[..., 2] < 0) & (gz < depth)
            gp = cam['eye'] + rays * t[..., None]
            gc = np.broadcast_to(PAL['ground'] * 0.95, gp.shape).copy()
            if contact is not None:
                for (cx, cy, rad) in contact:
                    dd = np.hypot(gp[..., 0] - cx, gp[..., 1] - cy)
                    gc = gc * (1 - 0.32 * np.exp(-((np.maximum(dd - rad * 0.5, 0)) / (0.4 * rad)) ** 2))[..., None]
            fog = 1 - np.exp(-t / haze)
            gc = gc * (1 - fog[..., None]) + sky(rays * np.array([1, 1, 0.0]) + np.array([0, 0, 0.02])) * fog[..., None]
            img = np.where(gm[..., None], gc, img)
        m = tid >= 0
        if m.any():
            tt = tid[m]; w1 = b1[m]; w2 = b2[m]; w0 = 1 - w1 - w2
            i0, i1, i2 = tris[tt, 0], tris[tt, 1], tris[tt, 2]
            li = lambda a: (a[i0].T * w0 + a[i1].T * w1 + a[i2].T * w2).T
            n = li(N); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
            pos = li(P)
            vd = cam['eye'] - pos; dist = np.linalg.norm(vd, axis=1); vd /= dist[:, None]
            n[(n * vd).sum(1) < 0] *= -1
            al = li(alb); oc = li(occ); th = li(thin)
            ndl = (n * SUN_DIR).sum(1)
            diff = np.clip((ndl + WRAP) / (1 + WRAP), 0, 1) ** 1.3
            amb = PAL['bounce'] * (1 - (n[:, 2:3] * 0.5 + 0.5)) + PAL['sky_top'] * (n[:, 2:3] * 0.5 + 0.5)
            back = np.clip(-ndl, 0, 1) * 0.5 + np.clip(-(vd * SUN_DIR).sum(1), 0, 1) ** 3 * 0.6
            trans = (th * back)[:, None] * PAL['glow'] * al ** 1.3 * 1.3
            milk = (np.clip(1 - np.abs((n * vd).sum(1)), 0, 1) ** 3 * 0.15)[:, None] * PAL['outer']
            cav = PAL['cavity'] * (1 - oc)[:, None] * 0.30
            col = al * (amb * 0.60 * oc[:, None] + PAL['sun'] * 0.75 * (diff * (0.25 + 0.75 * oc))[:, None]) \
                + trans * oc[:, None] + milk * oc[:, None] + cav
            fog = (1 - np.exp(-dist / haze))[:, None]
            hz = sky(np.tile([[0, 0, 0.03]], (len(dist), 1)) + (-vd) * [1, 1, 0])
            img[m] = col * (1 - fog) + hz * fog
        img = img / (1 + 0.18 * img)
        out = lin2srgb(img * 1.12)
        return out.reshape(cam['H'], ss, cam['W'], ss, 3).mean((1, 3))
    finally:
        PAL, SUN_DIR = keep
