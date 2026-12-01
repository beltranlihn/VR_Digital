import sys, numpy as np
import comps_e5, eleg_model as EM, eleg_check as EC
for name in comps_e5.POSES:
    M = EM.build(name, verbose=False)
    R, N = M["R"], M["N"]
    sl = np.degrees(np.arccos(np.clip(N[..., 2], -1, 1)))
    e_cr, t_cr, e_hz = EC.silueta(M, name)
    print("%s v %d sep %.2fcm | pend max %.1f (r<5 %.1f) | cresta p99 %.3f | horiz p99 %.3f | giro %.2f" % (
        name, 1 + R.size, 100 * np.diff(R, axis=0).min(), sl[R < EM.R_FAR * 1.001].max(), sl[R < 5].max(),
        np.percentile(e_cr, 99), np.percentile(e_hz, 99), t_cr.max()))
