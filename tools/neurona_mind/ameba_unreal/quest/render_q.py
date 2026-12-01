# render_q.py — renders the amoeba as the visor sees it (camera at the head, amoeba at (230, 0, -12) cm, 14 cm per unit) with the
# approved shading of AmebaPS.hlsl, to compare meshes by EYE: the approved full mesh vs the Quest lite mesh.
#   python render_q.py <out.png>          (reads ../port_surf_<c>.f32 + ../mesh_idx.u32 and lite/q_surf_<c>.f32 + lite/mesh_idx.u32)
import sys, os
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FOC = 620, 560, 1650.0                          # ~21 deg across: the amoeba as big as in the visor, magnified for the eye
SS = 2                                                # supersampling
CL = np.array([0.9173, 0.8867, 1.0]); CS = np.array([0.0533, 0.0615, 0.2917]); BR = 1.12
yaw, pit = np.radians(-54.0), np.radians(45.0)
LD = np.array([np.cos(pit) * np.cos(yaw), np.cos(pit) * np.sin(yaw), np.sin(pit)])
BG = np.array([0.012, 0.010, 0.030])


def render(P, N, I):
    w, h, f = W * SS, H * SS, FOC * SS
    X = np.array([230.0, 0.0, -12.0]) + P * 14.0                          # cm, Unreal axes (X ahead, Y right, Z up)
    sx = X[:, 1] / X[:, 0] * f + w / 2; sy = -X[:, 2] / X[:, 0] * f + h / 2; z = X[:, 0]
    img = np.tile(BG, (h, w, 1)); zb = np.full((h, w), 1e9)
    for t in I:
        a, b, c = t
        xs, ys = sx[[a, b, c]], sy[[a, b, c]]
        x0, x1 = int(max(np.floor(xs.min()), 0)), int(min(np.ceil(xs.max()), w - 1))
        y0, y1 = int(max(np.floor(ys.min()), 0)), int(min(np.ceil(ys.max()), h - 1))
        if x1 < x0 or y1 < y0: continue
        den = (ys[1] - ys[2]) * (xs[0] - xs[2]) + (xs[2] - xs[1]) * (ys[0] - ys[2])
        if abs(den) < 1e-12: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        l0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / den
        l1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / den
        l2 = 1 - l0 - l1
        m = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
        if not m.any(): continue
        zz = l0 * z[a] + l1 * z[b] + l2 * z[c]
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        m &= zz < sub
        if not m.any(): continue
        sub[m] = zz[m]
        n = l0[m][:, None] * N[a] + l1[m][:, None] * N[b] + l2[m][:, None] * N[c]
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        tt = np.clip(n @ LD * 0.5 + 0.5, 0, 1)[:, None]
        img[y0:y1 + 1, x0:x1 + 1][m] = (CS + (CL - CS) * tt) * BR
    img = img.reshape(H, SS, W, SS, 3).mean((1, 3))
    srgb = np.where(img <= 0.0031308, img * 12.92, 1.055 * np.power(np.clip(img, 0, None), 1 / 2.4) - 0.055)
    return (np.clip(srgb, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    out = sys.argv[1]
    cases = [(1, 'activity 0.35'), (2, 'activity 0.7'), (3, 'activity 1.0')]
    rows = []
    for tag, d, idxf, title in (('port', '..', '../mesh_idx.u32', 'APPROVED (27,544 vertices, per-vertex VS)'),
                                ('q', 'lite', 'lite/mesh_idx.u32', 'QUEST: bake + LITE mesh (8,136 vertices)')):
        I = np.fromfile(os.path.join(HERE, idxf), np.uint32).reshape(-1, 3).astype(np.int64)
        tiles = []
        for c, lab in cases:
            S = np.fromfile(os.path.join(HERE, d, f'{tag}_surf_{c}.f32'), np.float32).reshape(-1, 6).astype(np.float64)
            im = Image.fromarray(render(S[:, :3], S[:, 3:], I))
            ImageDraw.Draw(im).text((10, 8), f'{title} · {lab}', fill=(150, 150, 170))
            tiles.append(np.asarray(im))
        rows.append(np.concatenate(tiles, 1))
    Image.fromarray(np.concatenate(rows, 0)).save(out)
    print('saved', out)
