"""bake_carpet.py - the "sea of ruffles" for the far field, baked from the REAL cloth-simulated bushes.

A periodic tile (L x L metres) is packed with the existing forms (squashed, half buried, overlapping) and rendered
TOP-DOWN into textures, so the far terrain can be the sea itself (opaque, one mesh, no instances):
  carpet_height.png   128x128  R = smooth height (for the vertex displacement)        / hmax in carpet.json
  carpet_detail.png  1024x1024 RG = normal xy (world, z up), B = rim (distance to the sheet edge)
  carpet_ao.png      1024x1024 R = baked AO of the bushes x occlusion between mounds, G = sharp height
Reads web/arbusto-lab/data (not modified). Writes web/arbusto-lab-estudio/data/.
Run:  python tools/arbusto_attract/estudio/bake_carpet.py
"""
import json, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom, grey_closing

ROOT = pathlib.Path(__file__).resolve().parents[3]
SRC = ROOT / 'web/arbusto-lab/data'
OUT = ROOT / 'web/arbusto-lab-estudio/data'; OUT.mkdir(parents=True, exist_ok=True)
L, RES = 24.0, 1024
rng = np.random.default_rng(5)


def load(name):
    meta = json.loads((SRC / f'{name}.json').read_text())
    nv = meta['lods'][0]['verts']; nk = meta['nk']
    pos = np.fromfile(SRC / f'{name}_lod0_pos.bin', np.float32).reshape(nk, nv, 3)[-1].astype(np.float64)
    attr = np.fromfile(SRC / f'{name}_lod0_attr.bin', np.float32).reshape(nv, 2)
    idx = np.fromfile(SRC / f'{name}_lod0_idx.bin', np.uint32).reshape(-1, 3)
    return dict(pos=pos, attr=attr, idx=idx, ext=meta['extent'])


forms = [load(n) for n in ('flor_chica', 'flor14', 'flor_grande')]

# pack the tile: dart throwing with periodic distance, big ones first
items = []
for sc_lo, sc_hi, tries in ((3.6, 5.2, 600), (2.3, 3.6, 1500), (1.5, 2.3, 1500)):
    for _ in range(tries):
        f = int(rng.integers(0, 3)); sc = rng.uniform(sc_lo, sc_hi)
        rad = 0.5 * max(forms[f]['ext'][0], forms[f]['ext'][1]) * sc
        x, y = rng.uniform(0, L, 2)
        ok = True
        for it in items:
            dx = abs(x - it['x']); dx = min(dx, L - dx); dy = abs(y - it['y']); dy = min(dy, L - dy)
            if np.hypot(dx, dy) < (rad + it['rad']) * 0.62: ok = False; break
        if ok:
            items.append(dict(f=f, x=x, y=y, sc=sc, rad=rad, yaw=rng.uniform(0, 6.283), sq=rng.uniform(0.62, 0.86),
                              bury=rng.uniform(0.28, 0.45)))
print('bushes in the tile:', len(items))


def points(it):
    F = forms[it['f']]; p = F['pos']; a = F['attr']; t = F['idx']
    n = int(np.ceil(it['sc'] * 2.8))
    P = [p]; A = [a]
    for i in range(n + 1):
        for j in range(n + 1 - i):
            k = n - i - j
            if max(i, j, k) == n: continue
            w = np.array([i, j, k], np.float64) / n
            P.append(w[0] * p[t[:, 0]] + w[1] * p[t[:, 1]] + w[2] * p[t[:, 2]])
            A.append(w[0] * a[t[:, 0]] + w[1] * a[t[:, 1]] + w[2] * a[t[:, 2]])
    P = np.concatenate(P); A = np.concatenate(A)
    c, s = np.cos(it['yaw']), np.sin(it['yaw'])
    x = (c * P[:, 0] - s * P[:, 1]) * it['sc'] + it['x']; y = (s * P[:, 0] + c * P[:, 1]) * it['sc'] + it['y']
    z = P[:, 2] * it['sc'] * it['sq'] - it['bury'] * F['ext'][2] * it['sc'] * it['sq']
    ix = np.floor(x / L * RES).astype(np.int64) % RES; iy = np.floor(y / L * RES).astype(np.int64) % RES
    return iy * RES + ix, z, A


H = np.zeros(RES * RES)
for it in items:
    pix, z, _ = points(it); np.maximum.at(H, pix, z)
S = np.zeros((RES * RES, 2)); C = np.zeros(RES * RES)
for it in items:
    pix, z, A = points(it)
    m = z > H[pix] - 0.02
    np.add.at(S, pix[m], A[m]); np.add.at(C, pix[m], 1)
ao = np.where(C > 0, S[:, 0] / np.maximum(C, 1), 0.55).reshape(RES, RES)
rim = np.where(C > 0, S[:, 1] / np.maximum(C, 1), 0.0).reshape(RES, RES)
H = grey_closing(H.reshape(RES, RES), size=3, mode='wrap')
hmax = float(np.percentile(H, 99.9)); H = np.clip(H, 0, hmax)
Hs = gaussian_filter(H, 0.8, mode='wrap')
# occlusion between mounds: how far below the local skyline a point is (cheap sky visibility from the smooth height)
sky = np.maximum(gaussian_filter(H, 30, mode='wrap'), gaussian_filter(H, 12, mode='wrap'))
vis = np.clip(1.0 - (sky - Hs) / (0.55 * hmax), 0.25, 1.0)
ao2 = np.clip(gaussian_filter(ao, 0.6, mode='wrap') * vis, 0, 1)
px = L / RES
gx = (np.roll(Hs, -1, 1) - np.roll(Hs, 1, 1)) / (2 * px); gy = (np.roll(Hs, -1, 0) - np.roll(Hs, 1, 0)) / (2 * px)
n = np.stack([-gx, -gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
u8 = lambda a: np.clip(a * 255 + 0.5, 0, 255).astype(np.uint8)
Image.fromarray(np.dstack([u8(n[..., 0] * 0.5 + 0.5), u8(n[..., 1] * 0.5 + 0.5), u8(gaussian_filter(rim, 0.6, mode='wrap'))])).save(OUT / 'carpet_detail.png')
Image.fromarray(np.dstack([u8(ao2), u8(Hs / hmax), u8(vis)])).save(OUT / 'carpet_ao.png')
Hl = zoom(gaussian_filter(H, 0.45 / px, mode='wrap'), 128 / RES, order=1, mode='wrap')
Image.fromarray(np.dstack([u8(Hl / hmax)] * 3)).save(OUT / 'carpet_height.png')
(OUT / 'carpet.json').write_text(json.dumps(dict(L=L, hmax=hmax, bushes=len(items))))
# preview for the study (top-down, simple light)
lit = np.clip(n @ np.array([0.5, -0.35, 0.79]), 0, 1)
prev = (0.35 + 0.65 * lit) * (0.4 + 0.6 * ao2)
Image.fromarray(u8(prev)).save(ROOT / 'docs/arbusto-attract/estudio/carpet_tile_preview.png')
print('hmax', hmax, 'coverage', float((C.reshape(RES, RES) > 0).mean()))
