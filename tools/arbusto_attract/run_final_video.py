"""run_final_video.py - growth (cloth sim, smoothed in time) + life (material WPO), own unlit shader, fixed camera.
Usage: python run_final_video.py in.npz outdir look part nparts [life_s] [W] [H]
Frames: the sim frames (smoothed with a gaussian in time) then life_s seconds of WPO at 24 fps.
The AO is baked ONCE on the final shape and used for every frame (as a vertex colour would be)."""
import os, sys, time
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SMOOTH', '10')
from render_tela import Tela, cam_around
from arb_model import normals
from arb_unlit import render_unlit, bake_ao, wpo_life

src, outdir, look, part, nparts = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
life_s = float(sys.argv[6]) if len(sys.argv) > 6 else 5.0
W = int(sys.argv[7]) if len(sys.argv) > 7 else 960
H = int(sys.argv[8]) if len(sys.argv) > 8 else 720
FPS = 24
os.makedirs(outdir, exist_ok=True)
b = Tela(src)
nF = len(b.frames)
raw = np.array([b.shape(i) for i in range(nF)])
# temporal gaussian (sigma 3 frames): removes the collision jitter of the sim
sig = 3.0; k = np.arange(-9, 10); g = np.exp(-0.5 * (k / sig) ** 2); g /= g.sum()
pad = np.concatenate([np.repeat(raw[:1], 9, 0), raw, np.repeat(raw[-1:], 9, 0)])
sm = np.array([np.tensordot(g, pad[i:i + 19], axes=(0, 0)) for i in range(nF)])
P0 = sm[-1]; N0 = normals(P0, b.tris)
ao = bake_ao(P0, b.tris, N0)
cam = cam_around(P0, 200, 20, W, H, dist=1.25)
n_life = int(life_s * FPS)
total = nF + n_life
t0 = time.time()
for i in range(part, total, nparts):
    fn = os.path.join(outdir, f'f{i:04d}.png')
    if os.path.exists(fn):
        continue
    if i < nF:
        P = sm[i]
    else:
        t = (i - nF) / FPS
        ramp = min(1.0, t / 1.5)                      # life fades in after the growth settles
        P = P0 + (wpo_life(P0, N0, b.rr, t) - P0) * ramp
    N = normals(P, b.tris)
    Image.fromarray((render_unlit(P, N, b.tris, ao, b.rr, cam, look) * 255).astype(np.uint8)).save(fn)
print('done', part, round(time.time() - t0, 1), flush=True)
