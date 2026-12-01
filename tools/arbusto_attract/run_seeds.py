"""run_seeds.py - bloom of many seeds (refined mesh, matte AO + sun shadow). Usage: python run_seeds.py out look seeds..."""
import os, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arb_flow as M
from arb_refine import refine
from arb_model import normals
from arb_render import look_at, srgb2lin
from arb_render3 import render3
from arb_light import visibility, ambient_occlusion

L = np.array([-0.55, -0.35, 0.75]); L /= np.linalg.norm(L)
PAL = {
    'blue': dict(sky_top=srgb2lin((16, 20, 32)), sky_hor=srgb2lin((24, 30, 46)), ground=srgb2lin((20, 24, 36)),
                 key=srgb2lin((235, 240, 255)) * 0.78, fill=srgb2lin((120, 150, 225)) * 0.85,
                 bounce=srgb2lin((20, 30, 80)) * 0.5),
    'peach': dict(sky_top=srgb2lin((196, 172, 200)), sky_hor=srgb2lin((246, 214, 190)), ground=srgb2lin((236, 214, 200)),
                  key=srgb2lin((255, 226, 196)) * 0.75, fill=srgb2lin((205, 182, 218)) * 0.60,
                  bounce=srgb2lin((240, 190, 165)) * 0.40),
}


def albedo(look, lf, rr):
    if look == 'blue':
        return np.tile(srgb2lin((40, 100, 240)), (len(lf), 1)) * (0.9 + 0.2 * rr[:, None])
    core = srgb2lin((240, 160, 132)); rim = srgb2lin((250, 220, 202)); lil = srgb2lin((222, 184, 210))
    t = np.clip(0.15 + 0.55 * rr + 0.3 * lf, 0, 1)[:, None]
    return (core * (1 - t) + rim * t) * 0.84 + lil * 0.16 * lf[:, None]


CLUSTER = os.environ.get('CLUSTER', '1') == '1'


class Bush:
    def __init__(self, seed, h=0.035):
        self.F = M.make_field(seed)
        if CLUSTER:
            self.C = M.cluster_layout(seed)
            P0, tris, lf, rr, bid = M.build_cluster(seed)
            self.flowf = lambda P, G, T, lf: M.flow_cluster(P, self.F, G, T, self.C, lf=lf)
        else:
            P0, tris, lf, rr = M.build_bud(seed)
            self.flowf = lambda P, G, T, lf: M.flow_bud(P, self.F, G, T, lf=lf)
        fn = lambda P, A: self.flowf(P, 1.0, 0.0, A['lf'])
        self.P0, self.tris, A = refine(P0, tris, {'lf': lf, 'rr': rr}, fn, h=h, max_verts=160000, verbose=False)
        self.lf = A['lf']; self.rr = A['rr']

    def shape(self, G, T):
        P = self.flowf(self.P0, G, T, self.lf); P[:, 2] += 0.02
        return P


def shade(b, P, cam, look, ndir=28, ss=2):
    tris = b.tris
    Nm = normals(P, tris)
    aoF, aoB = ambient_occlusion(P, tris, Nm, ndir=ndir)
    shF = visibility(P, tris, L, N=700, bias=0.008, offset=Nm * 0.006)
    shB = visibility(P, tris, L, N=700, bias=0.008, offset=-Nm * 0.006)
    u = P - np.outer(P[:, 2] / L[2], L)
    tr = cKDTree(u[:, :2])

    def gsh(gp):
        q = gp.reshape(-1, 3)
        dd, _ = tr.query(q[:, :2], k=1)
        s = 1 - 0.55 * np.exp(-(dd / 0.05) ** 2)
        c = 1 - 0.35 * np.exp(-(np.hypot(q[:, 0], q[:, 1]) / 0.5) ** 2)
        return (s * c).reshape(gp.shape[:2])
    return render3(P, Nm, tris, albedo(look, b.lf, b.rr), aoF, aoB, shF, shB, cam, L, PAL[look], ss=ss, gshadow=gsh)


if __name__ == '__main__':
    out = sys.argv[1]; look = sys.argv[2]; seeds = [int(x) for x in sys.argv[3:]]
    W, H = 480, 400
    FN = ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf', 16)
    tiles = []; t0 = time.time()
    for sd in seeds:
        b = Bush(sd)
        P = b.shape(1.0, 0.0)
        c = P.mean(0); ext = np.linalg.norm(P.max(0) - P.min(0))
        cam = look_at(c + np.array([-1.45, -0.62, 0.55]) * ext, c, 38, W, H)
        img = shade(b, P, cam, look)
        im = Image.fromarray((img * 255).astype(np.uint8)); dr = ImageDraw.Draw(im)
        dr.text((10, 8), f'seed {sd}   {len(b.P0) // 1000}k verts', fill=(160, 160, 180) if look == 'blue' else (110, 90, 110), font=FN)
        tiles.append(np.asarray(im)); print('seed', sd, len(b.P0), round(time.time() - t0, 1), 's', flush=True)
    while len(tiles) % 4:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.concatenate(tiles[i:i + 4], 1) for i in range(0, len(tiles), 4)]
    Image.fromarray(np.concatenate(rows, 0)).save(out)
    print('ok', out, round(time.time() - t0, 1), 's')
