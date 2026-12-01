"""export_web.py - bush for the WebGPU lab: 3 LODs (grid subsampling of the same cloth sim), 32 growth keyframes
(smoothed in time and space), normals (snorm8), baked AO + rim parameter. Output: web/arbusto-lab/data/<name>_*.bin + .json

Usage: python export_web.py out/tela/flor14L2.npz flor14 [NDISC LAYERS NR NT]
The sim mesh is a set of polar grids: vertex = ((disc*layers + layer)*NR + row)*NT + col.
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.environ.setdefault('SMOOTH', '10')
from render_tela import Tela
from arb_model import normals
from arb_unlit import bake_ao

src, name = sys.argv[1], sys.argv[2]
NDISC, LAYERS, NR, NT = (int(x) for x in sys.argv[3:7]) if len(sys.argv) > 6 else (14, 2, 18, 64)
OUT = os.path.join(HERE, '..', '..', 'web', 'arbusto-lab', 'data'); os.makedirs(OUT, exist_ok=True)
NK = 32

b = Tela(src)
nF = len(b.frames)
raw = np.array([b.shape(i) for i in range(nF)])
sig = 3.0; k = np.arange(-9, 10); g = np.exp(-0.5 * (k / sig) ** 2); g /= g.sum()
pad = np.concatenate([np.repeat(raw[:1], 9, 0), raw, np.repeat(raw[-1:], 9, 0)])
sm = np.array([np.tensordot(g, pad[i:i + 19], axes=(0, 0)) for i in range(nF)])
# keyframes evenly spaced in VISUAL PROGRESS (how open the shape is), not in sim time: the sim opens almost all
# in its first second, so time-spaced keys would make any easing in the shader look wrong. Openness = mean distance
# of the vertices to the final centroid (monotone), normalised 0..1; key k sits where openness = k/(NK-1).
cf = sm[-1].mean(0)
op = np.array([np.linalg.norm(sm[i] - cf, axis=1).mean() for i in range(nF)])
op = np.maximum.accumulate(op); op = (op - op[0]) / max(op[-1] - op[0], 1e-9)
fk = np.interp(np.linspace(0, 1, NK), op + np.arange(nF) * 1e-7, np.arange(nF, dtype=float))
# 2026-11-24 (Beltran: "the entry changes speed too abruptly"): openness plateaus near the end while the cloth keeps
# moving, so the last 2-3 keys spanned 40-65 sim frames (a key 5-20x longer than the others = a speed jump). Now the
# keys sit evenly along the ARC LENGTH of the motion (mean vertex path), ending at the same last frame as before
# (same final shape, same AO). KEYING=openness restores the old spacing.
if os.environ.get('KEYING', 'arc') == 'arc':
    fend = fk[-1]
    dmv = np.r_[0.0, np.cumsum(np.linalg.norm(sm[1:] - sm[:-1], axis=2).mean(1))]
    arc_end = np.interp(fend, np.arange(nF, dtype=float), dmv)
    fk = np.interp(np.linspace(0, arc_end, NK), dmv + np.arange(nF) * 1e-9, np.arange(nF, dtype=float))
    fk[-1] = fend
K = np.array([sm[int(np.floor(f))] * (1 - (f - np.floor(f))) + sm[min(int(np.floor(f)) + 1, nF - 1)] * (f - np.floor(f)) for f in fk])
# centre on the final shape, base on the soil (z=0 at the lowest point of the final frame), metres
c = K[-1].mean(0); c[2] = K[-1][:, 2].min()
K = K - c
Nfull = [normals(K[i], b.tris) for i in range(NK)]
ao = bake_ao(K[-1], b.tris, Nfull[-1], ndir=48)
rr = b.rr


def sub_grid(row_step, col_step, layers_keep):
    idx = []; quads = []; base = 0
    rows = list(range(0, NR, row_step))
    if rows[-1] != NR - 1:
        rows.append(NR - 1)                       # always keep the rim
    cols = list(range(0, NT, col_step)); nc = len(cols)
    for d in range(NDISC):
        for l in layers_keep:
            for r in rows:
                for cc in cols:
                    idx.append(((d * LAYERS + l) * NR + r) * NT + cc)
            for i in range(len(rows) - 1):
                for j in range(nc):
                    a = base + i * nc + j; bb = base + i * nc + (j + 1) % nc; c2 = a + nc; d2 = bb + nc
                    quads.append((a, bb, d2)); quads.append((a, d2, c2))
            base += len(rows) * nc
    return np.array(idx), np.array(quads, np.uint32)


lods = [sub_grid(1, 1, list(range(LAYERS))), sub_grid(1, 2, list(range(LAYERS))), sub_grid(2, 4, [0])]
meta = dict(name=name, nk=NK, frames=nF, fps=24, key_exp=1.0, lods=[],
            extent=[float(v) for v in (K[-1].max(0) - K[-1].min(0))])
for li, (idx, tris) in enumerate(lods):
    nv = len(idx)
    pos = K[:, idx, :].astype(np.float32)                                # (NK, nv, 3)
    # normals of the sub-mesh itself (consistent with what is drawn)
    nrm = np.array([normals(K[i][idx], tris.astype(np.int64)) for i in range(NK)])
    nrm8 = np.clip(np.round(nrm * 127), -127, 127).astype(np.int8)
    nrm8 = np.concatenate([nrm8, np.zeros((NK, nv, 1), np.int8)], 2)   # snorm8x4
    attr = np.stack([ao[idx], rr[idx]], 1).astype(np.float32)
    pre = os.path.join(OUT, f'{name}_lod{li}')
    pos.tofile(pre + '_pos.bin'); nrm8.tofile(pre + '_nrm.bin'); attr.tofile(pre + '_attr.bin'); tris.tofile(pre + '_idx.bin')
    meta['lods'].append(dict(verts=int(nv), tris=int(len(tris)),
                             bytes=int(pos.nbytes + nrm8.nbytes + attr.nbytes + tris.nbytes)))
    print(f'LOD{li}: {nv} verts, {len(tris)} tris, {(pos.nbytes + nrm8.nbytes) / 1e6:.1f} MB VAT')
json.dump(meta, open(os.path.join(OUT, f'{name}.json'), 'w'), indent=1)
print('ok', OUT)
