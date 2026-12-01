# e4_iter.py - medicion rapida de una composicion (sin hornear): vertices, pendientes por pista, silueta, asiento.
import sys, numpy as np
import comps_e4, eleg_model as EM, eleg_check as EC
name = sys.argv[1] if len(sys.argv) > 1 else "E"
M = EM.build(name, verbose=False)
R, H, N, plan, az = M["R"], M["H"], M["N"], M["plan"], M["az"]
print("anillos", R.shape[0], "vertices", 1 + R.size, "sep min cm %.2f" % (100 * np.diff(R, axis=0).min()))
sl = np.degrees(np.arccos(np.clip(N[..., 2], -1, 1)))
from collections import defaultdict
mx = defaultdict(float)
for k, (kind, i, p) in enumerate(plan):
    if R[k].max() < 641:
        mx[kind + str(i)] = max(mx[kind + str(i)], sl[k].max())
print("pendiente max por tramo:", {k: round(v) for k, v in sorted(mx.items(), key=lambda x: -x[1])[:8]})
print("asiento r<5: %.1f" % sl[R < 5].max())
e_cr, t_cr, e_hz = EC.silueta(M, name)
print("silueta crestas p99 %.3f max %.3f | horizonte p99 %.3f max %.3f | giro %.2f" % (np.percentile(e_cr, 99), e_cr.max(), np.percentile(e_hz, 99), e_hz.max(), t_cr.max()))
T = M["T"]; fr = np.abs(np.degrees(az)) < 60
E = np.degrees(np.arctan2(T["Zc"] - EM.EYE, T["Rc"]))
print("elevacion de cresta al frente (+-60): " + " ".join("%d:%.0f..%.0f" % (i, E[i][fr].min(), E[i][fr].max()) for i in range(T["n"])))
print("R al frente:", " ".join("%.0f" % x for x in T["Rc"][:, np.argmin(np.abs(az))]))
a, e, kk = M["_hz_diag"]
o = np.argsort(-e)[:8]
print("peores del horizonte:", [(round(a[j], 1), round(e[j], 3), plan[kk[j]][0] + str(plan[kk[j]][1]) + ":%.2f" % plan[kk[j]][2]) for j in o])
