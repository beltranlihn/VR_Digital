"""run_hoja.py - growth sheet of one bush: G = 0 .. 1 then idle. Usage: python run_hoja.py [seed] [out]"""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from arb_model import build_static, deform, normals
from arb_render import look_at, render

seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out', 'hoja.png')
os.makedirs(os.path.dirname(out), exist_ok=True)
A, tris, _ = build_static(seed)
print('verts', len(A['s']), 'tris', len(tris))
W, H = 520, 400
cam = look_at((-3.0, -1.2, 1.20), (0, 0, 0.40), 40, W, H)
F = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 15)
stages = [(0.06, 0), (0.15, 0), (0.25, 0), (0.38, 0), (0.52, 0), (0.68, 0), (0.85, 0), (1.0, 0),
          (1.0, 3.0), (1.0, 6.0), (1.0, 9.0), (1.0, 12.0)]
tiles = []; t0 = time.time()
for G, T in stages:
    P = deform(A, G, 20.0 + T)
    N = normals(P, tris)
    img = render(P, N, tris, A, cam, ss=2, contact=[(0, 0, 0.9)])
    im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((10, 6), f'growth {G:.2f}' if T == 0 else f'alive  +{T:.0f} s', fill=(90, 70, 90), font=F)
    tiles.append(np.asarray(im))
rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, 12, 4)]
Image.fromarray(np.concatenate(rows, 0)).save(out)
print('ok', out, round(time.time() - t0, 1), 's')
