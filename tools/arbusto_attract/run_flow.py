"""run_flow.py - sheet of the flow-map bush. Usage: python run_flow.py [seed] [out]  (env LIFT, SWIRL, TTOT)"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arb_flow as M
from arb_model import normals
from arb_render import look_at, render2, srgb2lin

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'flow.png')
P0, tris, lf, rr = M.build_stack()
F = M.make_field(seed)
TT = float(os.environ.get('TTOT', '1.6'))
print('verts', len(P0), 'tris', len(tris))
pal = dict(sky_top=srgb2lin((14, 18, 30)), sky_hor=srgb2lin((22, 28, 44)), ground=srgb2lin((18, 22, 34)),
           bounce=srgb2lin((5, 10, 40)), sun=srgb2lin((225, 235, 255)) * 1.5, glow=srgb2lin((80, 140, 255)),
           cavity=srgb2lin((4, 8, 40)), outer=srgb2lin((110, 160, 255)))
sun = (-0.65, -0.25, 0.70)
W, H = 520, 420
K = 14
cams = {'persp': look_at((-2.4, -1.0, 1.25), (0, 0, 0.45), 40, W, H),
        'side': look_at((0.4, -2.6, 0.7), (0, 0, 0.45), 40, W, H),
        'top': look_at((-0.3, -0.4, 2.9), (0, 0, 0.3), 40, W, H)}
FN = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
stages = [(0.04, 0, 'persp'), (0.12, 0, 'persp'), (0.22, 0, 'persp'), (0.34, 0, 'persp'),
          (0.48, 0, 'persp'), (0.65, 0, 'persp'), (0.82, 0, 'persp'), (1.0, 0, 'persp'),
          (1.0, 6.0, 'persp'), (1.0, 12.0, 'persp'), (1.0, 0, 'side'), (1.0, 0, 'top')]
tiles = []; t0 = time.time()
for G, Td, cn in stages:
    T = Td; cam = cams[cn]
    P = M.flow(P0, F, G, T, Ttot=TT)
    P[:, 2] += 0.02
    N = normals(P, tris)
    # occlusion: a sheet is covered by the next (smaller) one except on its rim margin
    lf1 = np.minimum(lf + 1.0 / (K - 1), 1.0)
    cu = (1 - 0.25 * lf1) / (1 - 0.25 * lf)
    expo = M.smooth(cu - 0.015, cu + 0.05, rr); expo = np.where(lf >= 1, 1.0, expo)
    occ = 0.25 + 0.75 * expo
    edge = M.smooth(0.94, 1.0, rr)
    alb = np.tile(srgb2lin((38, 92, 238)), (len(P), 1)) * (0.85 + 0.25 * rr[:, None] + 0.5 * edge[:, None])
    thin = 0.3 + 0.7 * M.smooth(0.55, 1.0, rr)
    img = render2(P, N, tris, alb, occ, thin, cam, ss=2, contact=[(0, 0, 0.8)], pal=pal, sun=sun)
    im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    lab = f'growth {G:.2f}' if (Td == 0 and cn == 'persp') else (f'alive +{Td:.0f} s' if cn == 'persp' else cn)
    dr.text((10, 6), lab, fill=(150, 150, 170), font=FN)
    tiles.append(np.asarray(im))
rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, 12, 4)]
Image.fromarray(np.concatenate(rows, 0)).save(out)
print('ok', out, round(time.time() - t0, 1), 's')
