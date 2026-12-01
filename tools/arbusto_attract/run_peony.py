"""run_peony.py - sheet of the bush v4 (nested ruffled caps). Usage: python run_peony.py [seed] [out] [blue|peach]"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arb_peony as M
from arb_model import normals
from arb_render import look_at, render2, srgb2lin

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'peony.png')
look = sys.argv[3] if len(sys.argv) > 3 else 'peach'
A, tris, L = M.build_static(seed)
print('verts', len(A['rho']), 'tris', len(tris))

# nesting check: along random directions, radius must increase with o for every time / growth
rng = np.random.default_rng(1); dd = rng.normal(size=(4000, 3)); dd /= np.linalg.norm(dd, axis=1, keepdims=True)
os_ = np.array(sorted(s['o'] for s in L['sheets'])); worst = 1e9
for G in (0.3, 0.6, 1.0):
    for T in (0, 7, 31):
        F = M.field(dd, L, T, G)
        amp = 0.30 * L['R'] * (0.25 + 0.75 * M.ease(G)) * 1.07 + 0 * os_[:, None]
        r = os_[:, None] + amp * F[None]
        worst = min(worst, np.diff(r, axis=0).min())
print('min gap between neighbour sheets (m):', round(float(worst), 4))


def shade(P, d, eye, G, T):
    expo = M.exposure(L, A, d, G)
    Pn, _ = M.deform(L, A, G, T, extra_o=0.01)
    outer = ((Pn - P) * (eye - P)).sum(1) > 0
    occ = np.where(outer, expo, 0.45 * expo)
    occ = 0.20 + 0.80 * occ
    rim = M.smooth(0.75, 1.0, A['rho'])
    thin = 0.3 + 0.7 * rim
    if look == 'blue':
        alb = np.tile(srgb2lin((38, 92, 238)), (len(occ), 1)) * (0.85 + 0.25 * A['s_t'][:, None])
    else:
        core = srgb2lin((236, 150, 120)); outc = srgb2lin((252, 224, 206)); lil = srgb2lin((222, 180, 206))
        t = np.clip(0.15 + 0.6 * A['s_t'] + 0.25 * rim, 0, 1)[:, None]
        alb = core * (1 - t) + outc * t
        alb = np.where((A['sid'] % 4 == 1)[:, None], alb * 0.8 + lil * 0.2, alb)
    return alb, occ, thin


W, H = 520, 420
if look == 'blue':
    pal = dict(sky_top=srgb2lin((14, 18, 30)), sky_hor=srgb2lin((22, 28, 44)), ground=srgb2lin((18, 22, 34)),
               bounce=srgb2lin((8, 16, 60)), sun=srgb2lin((225, 235, 255)) * 1.3, glow=srgb2lin((80, 140, 255)),
               cavity=srgb2lin((4, 8, 40)), outer=srgb2lin((110, 160, 255)))
    sun = (-0.45, -0.30, 0.85)
else:
    pal = None; sun = None
cams = {'persp': look_at((-2.6, -1.1, 1.30), (0, 0, 0.40), 40, W, H),
        'side': look_at((0.5, -2.8, 0.80), (0, 0, 0.40), 40, W, H),
        'top': look_at((-0.3, -0.4, 3.0), (0, 0, 0.3), 40, W, H)}
F_ = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
stages = [(0.05, 0, 'persp'), (0.12, 0, 'persp'), (0.22, 0, 'persp'), (0.34, 0, 'persp'),
          (0.48, 0, 'persp'), (0.65, 0, 'persp'), (0.82, 0, 'persp'), (1.0, 0, 'persp'),
          (1.0, 5.0, 'persp'), (1.0, 10.0, 'persp'), (1.0, 0, 'side'), (1.0, 0, 'top')]
tiles = []; t0 = time.time()
for G, Td, cn in stages:
    T = 20.0 + Td; cam = cams[cn]
    P, d = M.deform(L, A, G, T)
    N = normals(P, tris)
    alb, occ, thin = shade(P, d, cam['eye'], G, T)
    img = render2(P, N, tris, alb, occ, thin, cam, ss=2, contact=[(0, 0, 0.9)], pal=pal, sun=sun)
    im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    lab = f'growth {G:.2f}' if (Td == 0 and cn == 'persp') else (f'alive +{Td:.0f} s' if cn == 'persp' else cn)
    dr.text((10, 6), lab, fill=(150, 150, 170) if look == 'blue' else (90, 70, 90), font=F_)
    tiles.append(np.asarray(im))
rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, 12, 4)]
Image.fromarray(np.concatenate(rows, 0)).save(out)
print('ok', out, round(time.time() - t0, 1), 's')
