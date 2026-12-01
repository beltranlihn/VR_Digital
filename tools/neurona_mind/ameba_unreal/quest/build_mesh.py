# build_mesh.py — buildMesh() of web/neurona-lab/neuron.js in Python, with the densities as parameters (the lab fixes them).
#   python build_mesh.py check                 -> rebuilds the lab's default mesh and compares it with ../mesh_attr.f32 / idx
#   python build_mesh.py lite <out dir>        -> the LITE mesh for the Quest (bodies L3, tubes 12 x 28, tips L3 / L2)
# Per vertex (x, y, z, piece): sphere pieces x,y,z = unit direction; tube pieces x = u along the arm, (y, z) = (cos, sin).
import sys, os, math
import numpy as np
NB, NA = 5, 7
LAB_TIP = None


def tip_levels_lab():
    # TIP_LEVEL = GAINS.map(g => g > 1 ? 4 : 3): read GAINS from neuron.js so this never drifts from the lab
    src = open(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'web', 'neurona-lab', 'neuron.js'), encoding='utf-8').read()
    import re
    g = re.search(r'GAINS\s*=\s*\[([^\]]*)\]', src).group(1)
    gains = [float(x) for x in g.split(',') if x.strip()]
    return [4 if x > 1.0 else 3 for x in gains]


def ico(level, cache={}):
    if level in cache: return cache[level]
    t = (1 + math.sqrt(5)) / 2
    def norm(v):
        l = math.sqrt(v[0] ** 2 + v[1] ** 2 + v[2] ** 2); return [v[0] / l, v[1] / l, v[2] / l]
    V = [norm(v) for v in [[-1, t, 0], [1, t, 0], [-1, -t, 0], [1, -t, 0], [0, -1, t], [0, 1, t], [0, -1, -t], [0, 1, -t], [t, 0, -1], [t, 0, 1], [-t, 0, -1], [-t, 0, 1]]]
    F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
         [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
    for _ in range(level):
        mc, NF = {}, []
        def mid(a, b):
            key = (a, b) if a < b else (b, a)
            if key not in mc:
                va, vb = V[a], V[b]
                V.append(norm([va[0] + vb[0], va[1] + vb[1], va[2] + vb[2]])); mc[key] = len(V) - 1
            return mc[key]
        for a, b, c in F:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            NF += [[a, ab, ca], [b, bc, ab], [c, ca, bc], [ab, bc, ca]]
        F = NF
    cache[level] = (V, F)
    return V, F


def build(body_level=4, tube_m=16, tube_k=40, tips=None):
    tips = tips or tip_levels_lab()
    verts, idx = [], []
    def push_ico(level, piece):
        V, F = ico(level); base = len(verts)
        verts.extend([[v[0], v[1], v[2], piece] for v in V]); idx.extend([[base + f[0], base + f[1], base + f[2]] for f in F])
    def push_tube(piece):
        base = len(verts)
        for k in range(tube_k):
            for j in range(tube_m):
                th = 2 * math.pi * j / tube_m; verts.append([k / (tube_k - 1), math.cos(th), math.sin(th), piece])
        for k in range(tube_k - 1):
            for j in range(tube_m):
                a0 = base + k * tube_m + j; a1 = base + k * tube_m + (j + 1) % tube_m; b0 = a0 + tube_m; b1 = a1 + tube_m
                idx.extend([[a0, b0, a1], [a1, b0, b1]])
    for j in range(NB): push_ico(body_level, j)
    for i in range(NA): push_tube(NB + 2 * i); push_ico(tips[i], NB + 2 * i + 1)
    return np.array(verts, np.float32), np.array(idx, np.uint32)


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    if sys.argv[1] == 'check':
        A, I = build()
        R = np.fromfile(os.path.join(here, '..', 'mesh_attr.f32'), np.float32).reshape(-1, 4)
        RI = np.fromfile(os.path.join(here, '..', 'mesh_idx.u32'), np.uint32).reshape(-1, 3)
        print('verts', len(A), len(R), 'max attr diff', float(np.abs(A - R).max()), 'idx equal', bool((I == RI).all()))
    else:
        out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        tl = [3 if l == 4 else 2 for l in tip_levels_lab()]
        A, I = build(3, 12, 28, tl)
        A.tofile(os.path.join(out, 'mesh_attr.f32')); I.tofile(os.path.join(out, 'mesh_idx.u32'))
        print('lite: verts', len(A), 'tris', len(I), 'tips', tl)
