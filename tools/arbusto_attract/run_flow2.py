"""run_flow2.py - flow-map bush with real AO + sun shadow, matte.
Usage: python run_flow2.py seed out [blue|peach] [sheet | single G T]"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arb_flow as M
from arb_model import normals
from arb_render import look_at, srgb2lin
from arb_render3 import render3
from arb_light import visibility, ambient_occlusion

seed = int(sys.argv[1]); out = sys.argv[2]; look = sys.argv[3] if len(sys.argv) > 3 else 'blue'
BUD = os.environ.get('BUD') == '1'
if BUD:
    P0, tris, lf, rr = M.build_bud(seed)
else:
    P0, tris, lf, rr = M.build_stack()
F = M.make_field(seed)
L = np.array([-0.55, -0.35, 0.75]); L /= np.linalg.norm(L)
if look == 'blue':
    pal = dict(sky_top=srgb2lin((16, 20, 32)), sky_hor=srgb2lin((24, 30, 46)), ground=srgb2lin((20, 24, 36)),
               key=srgb2lin((235, 240, 255)) * 0.62, fill=srgb2lin((110, 140, 215)) * 0.62,
               bounce=srgb2lin((20, 30, 80)) * 0.5)
else:
    pal = dict(sky_top=srgb2lin((196, 172, 200)), sky_hor=srgb2lin((246, 214, 190)), ground=srgb2lin((236, 214, 200)),
               key=srgb2lin((255, 226, 196)) * 1.0, fill=srgb2lin((200, 180, 215)) * 0.62,
               bounce=srgb2lin((240, 190, 165)) * 0.45)


def albedo():
    if look == 'blue':
        return np.tile(srgb2lin((40, 100, 240)), (len(P0), 1)) * (0.9 + 0.2 * rr[:, None])
    core = srgb2lin((242, 158, 128)); rim = srgb2lin((252, 222, 204)); lil = srgb2lin((226, 186, 210))
    t = np.clip(0.2 + 0.55 * rr + 0.3 * lf, 0, 1)[:, None]
    return (core * (1 - t) + rim * t) * 0.82 + lil * 0.18 * lf[:, None]


def frame(G, T, cam, ss=2):
    P = (M.flow_bud(P0, F, G, T, lf=lf) if BUD else M.flow(P0, F, G, T, lf=lf)); P[:, 2] += 0.02
    Nm = normals(P, tris)
    aoF, aoB = ambient_occlusion(P, tris, Nm, ndir=36)
    shF = visibility(P, tris, L, N=640, bias=0.008, offset=Nm * 0.006)
    shB = visibility(P, tris, L, N=640, bias=0.008, offset=-Nm * 0.006)
    u = P - np.outer(P[:, 2] / L[2], L)                    # where each vertex's shadow falls on the ground
    tr = cKDTree(u[:, :2])

    def gsh(gp):
        q = gp.reshape(-1, 3)
        dd, _ = tr.query(q[:, :2], k=1)
        s = 1 - 0.55 * np.exp(-(dd / 0.05) ** 2)
        c = 1 - 0.35 * np.exp(-(np.hypot(q[:, 0], q[:, 1]) / 0.45) ** 2)
        return (s * c).reshape(gp.shape[:2])
    return render3(P, Nm, tris, albedo(), aoF, aoB, shF, shB, cam, L, pal, ss=ss, gshadow=gsh)


mode = sys.argv[4] if len(sys.argv) > 4 else 'sheet'
FN = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
t0 = time.time()
if mode == 'sheet':
    W, H = 520, 420
    cams = {'persp': look_at((-2.3, -1.0, 1.15), (0, 0, 0.40), 40, W, H),
            'side': look_at((0.4, -2.5, 0.65), (0, 0, 0.40), 40, W, H),
            'top': look_at((-0.3, -0.4, 2.7), (0, 0, 0.3), 40, W, H)}
    stages = [(0.04, 0, 'persp'), (0.12, 0, 'persp'), (0.22, 0, 'persp'), (0.34, 0, 'persp'),
              (0.48, 0, 'persp'), (0.65, 0, 'persp'), (0.82, 0, 'persp'), (1.0, 0, 'persp'),
              (1.0, 6.0, 'persp'), (1.0, 12.0, 'persp'), (1.0, 0, 'side'), (1.0, 0, 'top')]
    tiles = []
    for G, Td, cn in stages:
        img = frame(G, Td, cams[cn])
        im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
        lab = f'growth {G:.2f}' if (Td == 0 and cn == 'persp') else (f'alive +{Td:.0f} s' if cn == 'persp' else cn)
        dr.text((10, 6), lab, fill=(150, 150, 170) if look == 'blue' else (110, 90, 110), font=FN)
        tiles.append(np.asarray(im))
    rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, 12, 4)]
    Image.fromarray(np.concatenate(rows, 0)).save(out)
else:
    G = float(sys.argv[5]); T = float(sys.argv[6])
    cam = look_at((-1.9, -0.8, 0.95), (0, 0, 0.38), 40, 960, 720)
    Image.fromarray((frame(G, T, cam) * 255).astype(np.uint8)).save(out)
print('ok', out, round(time.time() - t0, 1), 's')
