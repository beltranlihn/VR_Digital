"""compare_vars.py - final frame of each variant, unlit shader, perspective + top. Usage: python compare_vars.py out look names..."""
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); os.environ.setdefault('SMOOTH', '10')
from render_tela import Tela, cam_around, label, grid
from arb_model import normals
from arb_unlit import render_unlit, bake_ao
from PIL import Image
out, look, names = sys.argv[1], sys.argv[2], sys.argv[3:]
tiles = []
for nm in names:
    b = Tela(f'out/tela/var_{nm}.npz'); P = b.shape(len(b.frames) - 1); N = normals(P, b.tris); ao = bake_ao(P, b.tris, N, ndir=32)
    for v, az, el in [('persp', 200, 22), ('top', 200, 82)]:
        tiles.append(label(render_unlit(P, N, b.tris, ao, b.rr, cam_around(P, az, el, 400, 340), look), f'{nm} {v}', look))
Image.fromarray(grid(tiles, cols=4)).save(out); print('ok', out)
