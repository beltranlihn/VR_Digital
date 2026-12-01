import sys, numpy as np, comps_e4, eleg_model as EM
M = EM.build("E", verbose=False); R, N, plan, az, T = M["R"], M["N"], M["plan"], M["az"], M["T"]
sl = np.degrees(np.arccos(np.clip(N[..., 2], -1, 1)))
for i in range(1, T["n"]):
    ks = [k for k, (kind, j, p) in enumerate(plan) if kind == "wind" and j == i]
    if not ks: continue
    s = sl[ks].max(0); a = np.argmax(s)
    rv = T["Rv"][i-1]; L = T["Rc"][i] - rv; dZ = T["Zc"][i] - T["Zv"][i-1]
    print("wind%d max %.0f at az %.0f | L %.1f dZ %.1f R %.0f->%.0f" % (i, s[a], np.degrees(az[a]), L[a], dZ[a], T["Rc"][i-1][a], T["Rc"][i][a]))
for i in range(T["n"]-1):
    ks = [k for k, (kind, j, p) in enumerate(plan) if kind == "lee" and j == i]
    s = sl[ks].max(0); a = np.argmax(s); print("lee%d max %.0f az %.0f" % (i, s[a], np.degrees(az[a])), end=" | ")
print()
