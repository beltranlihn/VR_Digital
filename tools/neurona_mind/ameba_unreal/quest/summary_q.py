# summary_q.py <mesh dir> <tag> — one line: worst case over the 5 reference cases of the skin / normal error vs the approved port
import numpy as np, sys, os
os.chdir(sys.argv[1]); tag = sys.argv[2]
P99, MX, N99, NMX, F1 = [], [], [], [], []
for c in range(5):
    P = np.fromfile(f'{tag}_surf_{c}.f32', np.float32).reshape(-1, 6); R = np.fromfile(f'port_surf_{c}.f32', np.float32).reshape(-1, 6)
    dp = np.linalg.norm(P[:, :3] - R[:, :3], axis=1) * 140
    ang = np.degrees(np.arccos(np.clip((P[:, 3:] * R[:, 3:]).sum(1), -1, 1)))
    P99.append(np.percentile(dp, 99)); MX.append(dp.max()); N99.append(np.percentile(ang, 99)); NMX.append(ang.max())
    F1.append((dp > 0.5).mean() * 100)
print(f'{tag}: skin p99 {max(P99):.3f} mm, max {max(MX):.2f} mm, >0.5 mm {max(F1):.2f} % · normal p99 {max(N99):.3f} deg, max {max(NMX):.2f} deg')
