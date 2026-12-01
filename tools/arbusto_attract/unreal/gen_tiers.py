"""gen_tiers.py - the distance tiers of each bush form for the field (TK-71): sub-grids of the FULL sim mesh (<form>_mesh.npz).
Every tier vertex keeps its UV1 = texel of the same full-mesh vertex, so all tiers read the SAME VAT textures (identical
animation at any distance). Writes <form>_<T>_mesh.npz next to the full mesh; then gen_fbx.py makes SM_Arb<Tag><T>_SC.fbx.
  T1 = rows/2, cols/4, all layers   (near ring)
  T2 = rows/2, cols/4, 1 layer      (mid ring)
  T3 = rows/4, cols/8, 1 layer      (far ring)
"""
import os, sys, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'VR_Test', 'Saved', 'ClaudeScripts', 'Arbustos'))
BL = r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe'
GRID = {'flor_monticulo': ('Monticulo', 9, 4), 'flor_ola': ('Ola', 6, 4), 'flor_abanico': ('Abanico', 12, 3)}
NR, NT = 16, 56
TIERS = {'T1': (2, 4, None), 'T2': (2, 4, [0]), 'T3': (4, 8, [0])}


def sub_grid(nd, nl, row_step, col_step, layers_keep):
    idx = []; quads = []; base = 0
    rows = list(range(0, NR, row_step))
    if rows[-1] != NR - 1:
        rows.append(NR - 1)
    cols = list(range(0, NT, col_step)); nc = len(cols)
    for d in range(nd):
        for l in (layers_keep if layers_keep is not None else range(nl)):
            for r in rows:
                for cc in cols:
                    idx.append(((d * nl + l) * NR + r) * NT + cc)
            for i in range(len(rows) - 1):
                for j in range(nc):
                    a = base + i * nc + j; bb = base + i * nc + (j + 1) % nc; c2 = a + nc; d2 = bb + nc
                    quads.append((a, bb, d2)); quads.append((a, d2, c2))
            base += len(rows) * nc
    return np.array(idx), np.array(quads, np.int32)


for form, (tag, nd, nl) in GRID.items():
    d = np.load(os.path.join(OUT, form + '_mesh.npz'))
    assert len(d['pos']) == nd * nl * NR * NT, (form, len(d['pos']))
    for tn, (rs, cs, lk) in TIERS.items():
        idx, tris = sub_grid(nd, nl, rs, cs, lk)
        npz = os.path.join(OUT, '%s_%s_mesh.npz' % (form, tn))
        np.savez(npz, pos=d['pos'][idx], tris=tris, nrm=d['nrm'][idx], uv0=d['uv0'][idx], uv1=d['uv1'][idx])
        name = 'SM_Arb%s%s_SC' % (tag, tn)
        r = subprocess.run([BL, '-b', '--factory-startup', '--python', os.path.join(HERE, 'gen_fbx.py'), '--', npz,
                            os.path.join(OUT, name + '.fbx'), name], capture_output=True, text=True)
        ok = os.path.exists(os.path.join(OUT, name + '.fbx'))
        print(name, len(idx), 'verts', len(tris), 'tris', 'OK' if ok else 'FAIL ' + r.stderr[-300:])
