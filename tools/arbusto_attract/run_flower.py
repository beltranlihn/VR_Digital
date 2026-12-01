"""run_flower.py - the flower bush: views sheet / seeds sheet / growth sheet.
Usage:
  python run_flower.py views  out seed [blue|peach]      # perspective, front, side, back, top, bottom (like the ref sheet)
  python run_flower.py seeds  out look seed1 seed2 ...  # one perspective per seed
  python run_flower.py growth out seed look             # growth 0..1 + life
"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arb_flower as FL
from arb_refine import refine
from run_seeds import shade
from arb_render import look_at

CENTRE = np.array([0, 0, 0.38])


class FlowerBush:
    def __init__(self, seed, h=0.03, n=36):
        P0, tris, lf, rr = FL.build_flower(seed, n=n, centre=CENTRE)
        self.F = FL.make_ruffle(seed)
        fn = lambda P, A: FL.flow(P, self.F, 1.0, 0.0, A['lf'], centre=CENTRE)
        self.P0, self.tris, A = refine(P0, tris, {'lf': lf, 'rr': rr}, fn, h=h, max_verts=170000, verbose=False)
        self.lf = A['lf']; self.rr = A['rr']

    def shape(self, G, T):
        return FL.flow(self.P0, self.F, G, T, self.lf, centre=CENTRE)


def cam_around(P, az_deg, el_deg, W, H, dist=1.55, fov=36):
    c = P.mean(0); ext = np.linalg.norm(P.max(0) - P.min(0))
    a = np.radians(az_deg); e = np.radians(el_deg)
    eye = c + np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]) * ext * dist
    return look_at(eye, c, fov, W, H)


import math
FN = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 16)


def label(img, text, look):
    im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
    dr.text((10, 8), text, fill=(160, 160, 180) if look == 'blue' else (110, 90, 110), font=FN)
    return np.asarray(im)


def grid(tiles, cols=4):
    while len(tiles) % cols:
        tiles.append(np.zeros_like(tiles[0]))
    return np.concatenate([np.concatenate(tiles[i:i + cols], 1) for i in range(0, len(tiles), cols)], 0)


if __name__ == '__main__':
    mode, out = sys.argv[1], sys.argv[2]
    t0 = time.time(); W, H = 480, 400
    if mode == 'views':
        seed = int(sys.argv[3]); look = sys.argv[4] if len(sys.argv) > 4 else 'blue'
        b = FlowerBush(seed); P = b.shape(1.0, 0.0)
        print('verts', len(b.P0), round(time.time() - t0, 1), flush=True)
        views = [('perspective', 200, 22), ('front', 180, 8), ('side', 270, 8), ('back', 0, 8),
                 ('top', 200, 80), ('bottom', 200, -60), ('three-quarter', 135, 30), ('low', 240, 2)]
        tiles = [label(shade(b, P, cam_around(P, az, el, W, H), look), f'{name}   seed {seed}', look)
                 for name, az, el in views]
        Image.fromarray(grid(tiles)).save(out)
    elif mode == 'seeds':
        look = sys.argv[3]; tiles = []
        for sd in [int(x) for x in sys.argv[4:]]:
            b = FlowerBush(sd); P = b.shape(1.0, 0.0)
            tiles.append(label(shade(b, P, cam_around(P, 200, 22, W, H), look), f'seed {sd}   {len(b.P0) // 1000}k verts', look))
            print('seed', sd, len(b.P0), round(time.time() - t0, 1), flush=True)
        Image.fromarray(grid(tiles)).save(out)
    elif mode == 'growth':
        seed = int(sys.argv[3]); look = sys.argv[4]
        b = FlowerBush(seed); Pf = b.shape(1.0, 0.0)
        cam = cam_around(Pf, 200, 22, W, H)
        tiles = []
        for G, T in [(0.03, 0), (0.10, 0), (0.18, 0), (0.28, 0), (0.40, 0), (0.55, 0), (0.75, 0), (1.0, 0),
                     (1.0, 3.0), (1.0, 6.0), (1.0, 9.0), (1.0, 12.0)]:
            tiles.append(label(shade(b, b.shape(G, T), cam, look), f'growth {G:.2f}' if T == 0 else f'alive +{T:.0f} s', look))
        Image.fromarray(grid(tiles)).save(out)
    print('ok', out, round(time.time() - t0, 1), 's')
