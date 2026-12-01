"""run_curl.py - sheet of the bush v2 (stacked curls). Usage: python run_curl.py [seed] [out] [blue]"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from arb_curl import build_static, deform, smooth
from arb_model import normals
from arb_render import look_at, render2, srgb2lin

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'curl.png')
blue = len(sys.argv) > 3 and sys.argv[3] == 'blue'
A, tris, C = build_static(seed)
print('verts', len(A['u']), 'tris', len(tris))
K = A['K']


def shade_attrs(P, cam_eye, G):
    """occlusion: a sheet is covered by the next one except on its edge margin (stepped lines, dark gaps)."""
    S = deform(A, G, Tcur, dk=0.5) - P                     # stack direction (toward k+1)
    lf = A['lf']; u = A['u']; w = np.abs(A['w'])
    lf1 = np.minimum(lf + 1.0 / (K - 1), 1.0)
    cu = (1 - 0.20 * lf1) / (1 - 0.20 * lf); cw = (1 - 0.28 * lf1) / (1 - 0.28 * lf)
    expo = np.maximum(smooth(cu - 0.015, cu + 0.05, u), smooth(cw - 0.02, cw + 0.09, w))
    expo = np.where(A['k'] >= K - 1, 1.0, expo)
    v = cam_eye - P
    outer_face = (S * v).sum(1) > 0
    expo = np.where(outer_face, expo, np.where(A['k'] <= 0, 1.0, 0.25))
    occ = 0.28 + 0.72 * expo
    thin = 0.3 + 0.7 * np.maximum(smooth(0.6, 1.0, u), smooth(0.6, 1.0, w))
    if blue:
        alb = np.tile(srgb2lin((40, 95, 235)), (len(u), 1)) * (0.9 + 0.2 * lf[:, None])
    else:
        inner = srgb2lin((243, 172, 140)); outer = srgb2lin((251, 222, 204)); lil = srgb2lin((222, 184, 206))
        t = np.clip(0.25 + 0.75 * expo * (0.4 + 0.6 * np.maximum(u, w)), 0, 1)[:, None]
        alb = inner * (1 - t) + outer * t
        cid = A['cid'] % 3
        alb = np.where((cid == 1)[:, None], alb * 0.8 + lil * 0.2, alb)
    return alb, occ, thin


W, H = 520, 400
if blue:
    cam = look_at((-2.9, 0.0, 0.75), (0, 0, 0.62), 40, W, H)
    pal = dict(sky_top=srgb2lin((120, 160, 190)), sky_hor=srgb2lin((200, 220, 236)), ground=srgb2lin((150, 180, 205)),
               bounce=srgb2lin((70, 110, 170)), sun=srgb2lin((235, 242, 255)) * 1.3, glow=srgb2lin((90, 150, 255)),
               cavity=srgb2lin((10, 20, 80)), outer=srgb2lin((120, 170, 255)))
    sun = (-0.6, 0.5, 0.65)
else:
    cam = look_at((-3.2, -1.0, 1.20), (0, 0, 0.55), 40, W, H)
    pal = None; sun = None
F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
stages = [(0.04, 0), (0.10, 0), (0.18, 0), (0.28, 0), (0.40, 0), (0.55, 0), (0.75, 0), (1.0, 0),
          (1.0, 3.0), (1.0, 6.0), (1.0, 9.0), (1.0, 12.0)]
tiles = []; t0 = time.time()
for G, T in stages:
    Tcur = 20.0 + T
    P = deform(A, G, Tcur)
    N = normals(P, tris)
    alb, occ, thin = shade_attrs(P, cam['eye'], G)
    img = render2(P, N, tris, alb, occ, thin, cam, ss=2, contact=[(0, 0, 1.1)], pal=pal, sun=sun)
    im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((10, 6), f'growth {G:.2f}' if T == 0 else f'alive  +{T:.0f} s', fill=(60, 60, 80), font=F)
    tiles.append(np.asarray(im))
rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, 12, 4)]
Image.fromarray(np.concatenate(rows, 0)).save(out)
print('ok', out, round(time.time() - t0, 1), 's')
