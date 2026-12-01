import math, sys, numpy as np
from numba import njit
from nr_neuron3 import neuron3
from nr_mesh import assemble, project_all
from nr_field import field

@njit(cache=True)
def fvals(Q, V, out):
    flat = np.arange(Q.shape[0])
    for i in range(V.shape[0]):
        out[i] = field(Q, flat, 0, Q.shape[0], V[i, 0], V[i, 1], V[i, 2])[0]

def run(name, **kw):
    Vs, Ns, Fs = [], [], []
    for i in range(60):
        t = 40 + i / 30
        a = 0.5 + 0.33 * math.sin(t * 0.42 + 1.0) + 0.14 * math.sin(t * 0.71 + 2.0)
        Q, G, P, Rc = neuron3(a, t); A = assemble(Q, G, P)
        V, N, _ = project_all(Q, G, A, **kw); f = np.zeros(len(V)); fvals(Q, V, f)
        Vs.append(V); Ns.append(N); Fs.append(f)
    Vs, Ns, Fs = map(np.array, (Vs, Ns, Fs))
    surf = (np.abs(Fs[2:]) < 0.01) & (np.abs(Fs[1:-1]) < 0.01) & (np.abs(Fs[:-2]) < 0.01)
    tube = np.array([P[p]['kind'] == 'tube' for p in A['vpiece']])
    nacc = np.linalg.norm(Ns[2:] - 2 * Ns[1:-1] + Ns[:-2], axis=-1)
    m = surf & tube[None]
    print(f'{name:28s} tubos normal p99 {np.percentile(nacc[m],99):.4f} p99.9 {np.percentile(nacc[m],99.9):.3f}')

run('actual')
run('sin descarte previo', prefilter=False)
run('sin eje fino (propiedad)', own_shaft=False)
run('mas trazos (20) y Newton 4', nTrace=20, nNewton=4)
