import numpy as np, comps_e5, eleg_model as EM, e5_build as E5
Ms = {n: EM.build(n, verbose=False) for n in comps_e5.POSES}
A, B, C = (Ms[n] for n in comps_e5.POSES)
az = A["az"]; c, s = np.cos(az)[None, :], np.sin(az)[None, :]
def hsp(R):
    h = np.zeros_like(R); h[1:-1] = 0.5 * (R[2:] - R[:-2]); h[0] = R[1] - R[0]; h[-1] = R[-1] - R[-2]; return h
kind = np.array([kd for (kd, i, p) in A["plan"]])
res = []
for t in (10.0, 40.0, 75.0, 130.0, 200.0):
    w = E5.pesos(t, A["R"], c, s)
    Rm = sum(w[j] * M["R"] for j, M in enumerate((A, B, C))); Hm = sum(w[j] * M["H"] for j, M in enumerate((A, B, C)))
    P = np.stack([Rm * c, Rm * s, Hm], -1)
    du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.zeros_like(P); dv[1:-1] = P[2:] - P[:-2]
    Ng = np.cross(dv, du); Ng /= np.maximum(np.linalg.norm(Ng, axis=-1, keepdims=True), 1e-9); Ng *= np.sign(Ng[..., 2:3])
    # (1) normales promediadas
    Nb = sum(w[j][..., None] * M["N"] for j, M in enumerate((A, B, C))); Nb /= np.linalg.norm(Nb, axis=-1, keepdims=True)
    # (2) normal promediada + el termino de dw/dtheta: g_t += sum_i dw_i/dth (dz_i - g_r dr_i) / r   (como el VS)
    w, dw = E5.pesos(t, A["R"], c, s, deriv=True)
    gA = -Nb[..., :2] / Nb[..., 2:3]
    grA = gA[..., 0] * c + gA[..., 1] * s; gtA = -gA[..., 0] * s + gA[..., 1] * c
    extra = sum(dw[j] * ((M["H"] - A["H"]) - grA * (M["R"] - A["R"])) for j, M in ((1, B), (2, C))) / np.maximum(Rm, 1.0)
    gt = gtA + extra; gr = grA
    gx = gr * c - gt * s; gy = gr * s + gt * c
    N2 = np.stack([-gx, -gy, np.ones_like(gx)], -1); N2 /= np.linalg.norm(N2, axis=-1, keepdims=True)
    ok = (kind != "crest")[:, None] & (np.arange(len(kind)) > 0)[:, None] & (np.arange(len(kind)) < len(kind) - 1)[:, None] & (Rm < EM.R_FAR * 1.001)
    a1 = np.degrees(np.arccos(np.clip((Nb * Ng).sum(-1), -1, 1)))[ok]; a2 = np.degrees(np.arccos(np.clip((N2 * Ng).sum(-1), -1, 1)))[ok]
    # control: con w one-hot (pose A pura) el metodo de malla vs analitica
    res.append("t %5.0f  promediada p99 %.2f max %.1f | por pendientes p99 %.2f max %.1f" % (t, np.percentile(a1, 99), a1.max(), np.percentile(a2, 99), a2.max()))
w = np.zeros((3,) + A["R"].shape); w[0] = 1
P = np.stack([A["R"] * c, A["R"] * s, A["H"]], -1)
du = np.roll(P, -1, 1) - np.roll(P, 1, 1); dv = np.zeros_like(P); dv[1:-1] = P[2:] - P[:-2]
Ng = np.cross(dv, du); Ng /= np.linalg.norm(Ng, axis=-1, keepdims=True); Ng *= np.sign(Ng[..., 2:3])
ok = (kind != "crest")[:, None] & (np.arange(len(kind)) > 0)[:, None] & (np.arange(len(kind)) < len(kind) - 1)[:, None] & (A["R"] < EM.R_FAR * 1.001)
a0 = np.degrees(np.arccos(np.clip((A["N"] * Ng).sum(-1), -1, 1)))[ok]
print("control pose A pura (analitica vs malla): p99 %.2f max %.1f" % (np.percentile(a0, 99), a0.max()))
print("\n".join(res))
