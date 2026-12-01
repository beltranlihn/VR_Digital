"""run_video.py - growth + life video of one bush. Frames are split among processes.
Usage: python run_video.py seed look outdir part nparts [fps] [grow_s] [life_s] [W] [H]
Then: ffmpeg -framerate fps -i outdir/f%04d.png ... (see make_video.sh)"""
import os, sys, time
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from run_seeds import Bush, shade
from arb_render import look_at

seed = int(sys.argv[1]); look = sys.argv[2]; outdir = sys.argv[3]; part = int(sys.argv[4]); nparts = int(sys.argv[5])
fps = int(sys.argv[6]) if len(sys.argv) > 6 else 24
grow_s = float(sys.argv[7]) if len(sys.argv) > 7 else 4.0
life_s = float(sys.argv[8]) if len(sys.argv) > 8 else 4.0
W = int(sys.argv[9]) if len(sys.argv) > 9 else 800
H = int(sys.argv[10]) if len(sys.argv) > 10 else 560
os.makedirs(outdir, exist_ok=True)
b = Bush(seed)
Pf = b.shape(1.0, 0.0)
c = Pf.mean(0); c[2] = max(c[2] * 0.8, 0.25); ext = np.linalg.norm(Pf.max(0) - Pf.min(0))
n = int(round((grow_s + life_s) * fps))
t0 = time.time()
for i in range(part, n, nparts):
    fn = os.path.join(outdir, f'f{i:04d}.png')
    if os.path.exists(fn):
        continue
    t = i / fps
    G = min(t / grow_s, 1.0)
    # very slow orbit (8 degrees over the clip) so the depth reads
    a = np.radians(-22 + 8 * t / (grow_s + life_s))
    off = np.array([np.cos(a + np.pi) * 1.55, np.sin(a + np.pi) * 1.55 * 0.0 - 0.62, 0.0])
    eye = c + np.array([-1.40 * np.cos(a), -1.40 * np.sin(a) - 0.0, 0.50]) * ext
    cam = look_at(eye, c, 38, W, H)
    P = b.shape(G, t)
    img = shade(b, P, cam, look, ndir=20)
    Image.fromarray((img * 255).astype(np.uint8)).save(fn)
    print(part, i, round(time.time() - t0, 1), flush=True)
print('done part', part)
