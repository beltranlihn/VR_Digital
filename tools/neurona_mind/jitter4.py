import math, numpy as np
from numba import njit
from nr_neuron3 import neuron3
from nr_mesh import assemble, project_all
from nr_field import field

@njit(cache=True)
def fvals(Q, V, out):
    flat = np.arange(Q.shape[0])
    for i in range(V.shape[0]):
        out[i] = field(Q, flat, 0, Q.shape[0], V[i, 0], V[i, 1], V[i, 2])[0]

Vs, Ns, Fs = [], [], []
for i in range(90):
    t = 40 + i / 30
    a = 0.5 + 0.33 * math.sin(t * 0.42 + 1.0) + 0.14 * math.sin(t * 0.71 + 2.0)
    Q, G, P, Rc = neuron3(a, t); A = assemble(Q, G, P)
    V, N, _ = project_all(Q, G, A); f = np.zeros(len(V)); fvals(Q, V, f)
    Vs.append(V); Ns.append(N); Fs.append(f)
Vs, Ns, Fs = map(np.array, (Vs, Ns, Fs))
surf = (np.abs(Fs[2:]) < 0.01) & (np.abs(Fs[1:-1]) < 0.01) & (np.abs(Fs[:-2]) < 0.01)
acc = Vs[2:] - 2 * Vs[1:-1] + Vs[:-2]
an = np.abs((acc * Ns[1:-1]).sum(-1))
nacc = np.linalg.norm(Ns[2:] - 2 * Ns[1:-1] + Ns[:-2], axis=-1)
vp = A['vpiece']
print('en superficie: %.1f %% de los vertices' % (surf.mean() * 100))
for kind in ('ico-body', 'tube', 'ico-bulb'):
    sel = np.array([(P[p]['kind'] == 'tube') if kind == 'tube' else (P[p]['kind'] == 'ico' and bool(P[p].get('body')) == (kind == 'ico-body')) for p in vp])
    m = surf & sel[None]
    print(f'{kind:9s} temblor p99 {np.percentile(an[m],99):.5f} p99.9 {np.percentile(an[m],99.9):.4f} | normal p99 {np.percentile(nacc[m],99):.4f} p99.9 {np.percentile(nacc[m],99.9):.3f}')
np.savez('out/jit4.npz', an=an, nacc=nacc, surf=surf)
