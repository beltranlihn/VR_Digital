"""render_tela.py - matte AO renders of a Blender cloth result (.npz from blender/flor_tela.py).
Usage:
  python render_tela.py views  in.npz out.png [blue|peach] [frame]    # 8 angles of one frame (default last)
  python render_tela.py growth in.npz out.png [blue|peach]            # 12 frames of the growth, one camera
  python render_tela.py video  in.npz outdir [blue|peach] part nparts W H   # every frame, split among processes
"""
import os, sys, math, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from run_seeds import shade
from arb_render import look_at


class Tela:
    def __init__(self, path, lift=0.0, smooth_iters=int(os.environ.get('SMOOTH', '8'))):
        d = np.load(path)
        self.frames = d['frames'].astype(np.float64); self.tris = d['tris'].astype(np.int64)
        self.lf = d['lf'].astype(np.float64); self.rr = d['rr'].astype(np.float64)
        self.smooth_iters = smooth_iters
        if smooth_iters:
            import scipy.sparse as sp
            n = len(self.frames[0]); t = self.tris
            r = np.concatenate([t[:, 0], t[:, 1], t[:, 2], t[:, 1], t[:, 2], t[:, 0]])
            c = np.concatenate([t[:, 1], t[:, 2], t[:, 0], t[:, 0], t[:, 1], t[:, 2]])
            A = sp.coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n)).tocsr()
            A.data[:] = 1.0
            deg = np.asarray(A.sum(1)).ravel()
            self.Wn = sp.diags(1.0 / np.maximum(deg, 1)) @ A          # neighbour average
        # sit on the soil: lowest point of the LAST frame at z = lift
        last = self._smooth(self.frames[-1])
        self.off = np.array([0, 0, lift - last[:, 2].min()])
        self.off[:2] = -last[:, :2].mean(0)

    def _smooth(self, P):
        """Taubin smoothing (shrink-free): removes the small wrinkles of the cloth, keeps the big folds."""
        if not self.smooth_iters:
            return P
        for _ in range(self.smooth_iters):
            P = P + 0.50 * (self.Wn @ P - P)
            P = P - 0.53 * (self.Wn @ P - P)
        return P

    def shape(self, i):
        return self._smooth(self.frames[i]) + self.off


def cam_around(P, az_deg, el_deg, W, H, dist=1.6, fov=36):
    c = P.mean(0); ext = np.linalg.norm(P.max(0) - P.min(0))
    a = math.radians(az_deg); e = math.radians(el_deg)
    eye = c + np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)]) * ext * dist
    return look_at(eye, c, fov, W, H)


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
    mode, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
    look = sys.argv[4] if len(sys.argv) > 4 else 'blue'
    b = Tela(src); nF = len(b.frames); W, H = 480, 400; t0 = time.time()
    if mode == 'views':
        fi = int(sys.argv[5]) if len(sys.argv) > 5 else nF - 1
        P = b.shape(fi)
        views = [('perspective', 200, 22), ('front', 180, 8), ('side', 270, 8), ('back', 0, 8),
                 ('top', 200, 82), ('bottom', 200, -55), ('three-quarter', 135, 30), ('low', 240, 3)]
        tiles = [label(shade(b, P, cam_around(P, az, el, W, H), look), f'{name}   frame {fi + 1}', look) for name, az, el in views]
        Image.fromarray(grid(tiles)).save(out)
    elif mode == 'growth':
        Pf = b.shape(nF - 1); cam = cam_around(Pf, 200, 22, W, H)
        idx = np.unique(np.round(np.linspace(0, nF - 1, 12)).astype(int))
        tiles = [label(shade(b, b.shape(i), cam, look), f'frame {i + 1}/{nF}', look) for i in idx]
        Image.fromarray(grid(tiles)).save(out)
    elif mode == 'video':
        part, nparts = int(sys.argv[5]), int(sys.argv[6]); W, H = int(sys.argv[7]), int(sys.argv[8])
        os.makedirs(out, exist_ok=True)
        Pf = b.shape(nF - 1)
        for i in range(part, nF, nparts):
            fn = os.path.join(out, f'f{i:04d}.png')
            if os.path.exists(fn):
                continue
            t = i / max(nF - 1, 1)
            cam = cam_around(Pf, 200 + 14 * t, 20, W, H, dist=1.5)       # slow orbit for depth
            Image.fromarray((shade(b, b.shape(i), cam, look, ndir=20) * 255).astype(np.uint8)).save(fn)
            print(part, i, round(time.time() - t0, 1), flush=True)
    print('ok', out, round(time.time() - t0, 1), 's')
