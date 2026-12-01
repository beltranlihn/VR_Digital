"""run_ruffle.py - sheet of the bush v3 (ball of ruffled stacks). Usage: python run_ruffle.py [seed] [out] [blue|peach]"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arb_ruffle as M
from arb_model import normals
from arb_render import look_at, render2, srgb2lin

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'ruffle.png')
look = sys.argv[3] if len(sys.argv) > 3 else 'peach'
SINGLE = os.environ.get('SINGLE') == '1'
if SINGLE:
    A, tris, S = M.build_static(seed, K=16, NR=22, NT=144, single=True, R=0.72, off=0.0, m=6.0, a0=0.30, bowl=0.42,
                                sw=1.5, start=0.0)
    A['floor'] = -0.29
    A['fan'] = float(os.environ.get('FAN', '7'))
    A['lagph'] = float(os.environ.get('LAGPH', '0.9'))
    M.SHRINK = float(os.environ.get('SHRINK', '0.22'))
    M.SHRINK = 0.38
else:
    A, tris, S = M.build_static(seed)
K = A['K']
print('verts', len(A['rho']), 'tris', len(tris))


def shade_attrs(P, eye, G, T):
    St = M.deform(A, G, T, dk=0.5) - P
    lf = A['lf']; rho = A['rho']
    lf1 = np.minimum(lf + 1.0 / (K - 1), 1.0)
    cu = (1 - M.SHRINK * lf1) / (1 - M.SHRINK * lf)
    expo = smooth_np(cu - 0.012, cu + 0.05, rho)
    expo = np.where(A['k'] >= K - 1, 1.0, expo)
    outer = (St * (eye - P)).sum(1) > 0
    expo = np.where(outer, expo, np.where(A['k'] <= 0, 0.85, 0.2))
    occ = 0.22 + 0.78 * expo * (0.55 + 0.45 * rho)
    thin = 0.3 + 0.7 * M.smooth(0.55, 1.0, rho)
    edge = M.smooth(0.93, 1.0, rho)
    if look == 'blue':
        alb = np.tile(srgb2lin((38, 92, 238)), (len(rho), 1)) * (0.85 + 0.3 * rho[:, None] + 0.6 * edge[:, None])
    else:
        inner = srgb2lin((240, 160, 128)); outer_c = srgb2lin((252, 224, 206)); lil = srgb2lin((224, 182, 208))
        t = np.clip(0.2 + 0.8 * expo * rho, 0, 1)[:, None]
        alb = inner * (1 - t) + outer_c * t
        alb = alb * (1 + 0.25 * edge[:, None])
        alb = np.where((A['sid'] % 3 == 1)[:, None], alb * 0.78 + lil * 0.22, alb)
    return alb, occ, thin


smooth_np = M.smooth
W, H = 520, 420
if look == 'blue':
    pal = dict(sky_top=srgb2lin((14, 18, 30)), sky_hor=srgb2lin((22, 28, 44)), ground=srgb2lin((18, 22, 34)),
               bounce=srgb2lin((5, 10, 40)), sun=srgb2lin((225, 235, 255)) * 1.5, glow=srgb2lin((80, 140, 255)),
               cavity=srgb2lin((4, 8, 40)), outer=srgb2lin((110, 160, 255)))
    sun = (-0.65, -0.25, 0.70)
else:
    pal = None; sun = None
cams = {'persp': look_at((-2.7, -1.1, 1.25), (0, 0, 0.42), 40, W, H),
        'side': look_at((0.4, -2.9, 0.75), (0, 0, 0.42), 40, W, H),
        'top': look_at((-0.3, -0.4, 3.1), (0, 0, 0.3), 40, W, H)}
F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
stages = [(0.05, 0, 'persp'), (0.12, 0, 'persp'), (0.22, 0, 'persp'), (0.34, 0, 'persp'),
          (0.48, 0, 'persp'), (0.65, 0, 'persp'), (0.82, 0, 'persp'), (1.0, 0, 'persp'),
          (1.0, 5.0, 'persp'), (1.0, 10.0, 'persp'), (1.0, 0, 'side'), (1.0, 0, 'top')]
tiles = []; t0 = time.time()
for G, Td, cn in stages:
    T = 20.0 + Td; cam = cams[cn]
    P = M.deform(A, G, T)
    N = normals(P, tris)
    alb, occ, thin = shade_attrs(P, cam['eye'], G, T)
    img = render2(P, N, tris, alb, occ, thin, cam, ss=2, contact=[(0, 0, 1.0)], pal=pal, sun=sun)
    im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    lab = f'growth {G:.2f}' if (Td == 0 and cn == 'persp') else (f'alive +{Td:.0f} s' if cn == 'persp' else cn)
    d.text((10, 6), lab, fill=(150, 150, 170) if look == 'blue' else (90, 70, 90), font=F)
    tiles.append(np.asarray(im))
rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, 12, 4)]
Image.fromarray(np.concatenate(rows, 0)).save(out)
print('ok', out, round(time.time() - t0, 1), 's')
