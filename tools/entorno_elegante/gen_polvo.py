# gen_polvo.py - E6: la nube de polvo del Entorno Elegante (SM_ElegPolvo_SC). Escribe out/polvo/polvo.npz con los vertices
# (4 por quad, en coordenadas del modelo: X al frente, Y a la izquierda, metros) y los canales UV0..UV6.
#   capa 0 motas finisimas (caja +-5 m), 1 medias (caja +-25 m), 2 bokeh (caja +-2,3 m), 3 velos anclados a crestas.
# Los velos copian los atributos del vertice de cresta del terreno (UV0 Str, UV1 Dz/Ph, UV2 Mv/Tone, UV6 texel de poses) para
# que el material calcule el MISMO desplazamiento que el terreno (ElegWPO5) y el velo siga a la loma cuando cambia de pose.
# La receta de las motas es la de SM_ValleyDust_SC (Breath): cada quad en su lugar, esquina en la U, +-0,2 cm en (Y, Z) de Unreal.
#   python gen_polvo.py   (despues de e5_build.py: usa out/e5/eleg_E5A.npz y out/e5/uv6.npz)
import os
import numpy as np
import comps_e5  # noqa: F401
import eleg_model as EM

N = {0: 4000, 1: 2500, 2: 40, 3: 0}   # E6c: sin velos de cresta
rng = np.random.default_rng(20261122)


def caja(n, H, z0, z1):
    return np.stack([rng.uniform(-H, H, n), rng.uniform(-H, H, n), rng.uniform(z0, z1, n)], 1)


cent = {0: caja(N[0], 5.0, 0.15, 3.2), 1: caja(N[1], 20.0, 0.2, 6.0), 2: caja(N[2], 2.3, 0.6, 2.2)}

# ---- anclas de los velos: vertices de la fila de cresta (p = -1) de las filas 1-6, solo en lomas (G > 0,5), 30-500 m
d = np.load("out/e5/eleg_E5A.npz")
uv6 = np.load("out/e5/uv6.npz")
M = EM.build("E5A", verbose=False)
plan, T = M["plan"], M["T"]
S = d["R"].shape[1]
cand = []
for k, (kind, i, p) in enumerate(plan):
    if kind == "crest" and p == -1.0 and i <= 7:
        for s in range(S):
            R = d["R"][k, s]
            if 30.0 <= R <= 900.0 and T["G"][i][s] > 0.5:
                cand.append((k, s, R))
cand = np.array(cand)
# E6b: velos en TODO el horizonte: el mismo peso para cada tramo de 5 grados de azimut (sumando todas las filas)
azc = np.degrees(d["az"][cand[:, 1].astype(int)])
binc = np.floor((azc + 180.0) / 5.0).astype(int)
cnt = np.bincount(binc, minlength=72).astype(float)
w = 1.0 / cnt[binc]
sel = rng.choice(len(cand), size=N[3], replace=False, p=w / w.sum()) if N[3] > 0 else np.zeros(0, dtype=int)
anc = cand[sel]
cent[3] = np.stack([d["X"][anc[:, 0].astype(int), anc[:, 1].astype(int)], d["Y"][anc[:, 0].astype(int), anc[:, 1].astype(int)],
                    d["H"][anc[:, 0].astype(int), anc[:, 1].astype(int)]], 1)

pos, uv = [], {n: [] for n in ("UV0", "UV1", "UV2", "UV3", "UV4", "UV5", "UV6")}
crn = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], dtype=float)   # (Y de Unreal, Z) por esquina k
for L in range(4):
    C = cent[L]; n = len(C)
    sa, sb, sc, sz, ph = (rng.random(n) for _ in range(5))
    if L == 3:
        kk, ss = anc[:, 0].astype(int), anc[:, 1].astype(int)
        vi = 1 + kk * S + ss
        a0 = np.stack([d["Str"][kk, ss], d["StrMask"][kk, ss]], 1)
        a1 = np.stack([d["Dz"][kk, ss], d["Ph"][kk, ss]], 1)
        a2 = np.stack([d["Mv"][kk, ss], d["Tone"][kk, ss]], 1)
        a6 = np.stack([uv6["u"][vi], uv6["v"][vi]], 1)
    else:
        a0 = a1 = a2 = a6 = np.zeros((n, 2))
    for q in range(n):
        for k in range(4):
            yU, z = crn[k] * 0.002                       # 0,2 cm en (Y, Z) de Unreal; Y del modelo = -Y de Unreal
            pos.append((C[q, 0], C[q, 1] - yU, C[q, 2] + z))
            uv["UV0"].append(a0[q]); uv["UV1"].append(a1[q]); uv["UV2"].append(a2[q]); uv["UV6"].append(a6[q])
            uv["UV3"].append((k + 4 * L, sa[q])); uv["UV4"].append((sb[q], sc[q])); uv["UV5"].append((sz[q], ph[q]))
os.makedirs("out/polvo", exist_ok=True)
np.savez("out/polvo/polvo.npz", pos=np.array(pos), **{k: np.array(v) for k, v in uv.items()})
print("polvo: quads", {k: len(v) for k, v in cent.items()}, "vertices", len(pos))
