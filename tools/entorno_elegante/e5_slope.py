import sys, numpy as np, comps_e5, eleg_model as EM
for name in sys.argv[1:]:
    M = EM.build(name, verbose=False); R, N, plan, az = M["R"], M["N"], M["plan"], M["az"]
    sl = np.degrees(np.arccos(np.clip(N[..., 2], -1, 1)))
    out = []
    for kind in ("wind", "lee", "crest"):
        for i in range(10):
            ks = [k for k, (kd, j, p) in enumerate(plan) if kd == kind and j == i and R[k].max() < EM.R_FAR * 1.001]
            if not ks: continue
            s = sl[ks].max(0); a = np.argmax(s)
            if s[a] > 56: out.append("%s%d %.0f@%.0f" % (kind, i, s[a], np.degrees(az[a])))
    print(name, out)
