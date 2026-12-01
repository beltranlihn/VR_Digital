# compare_motes.py — the motes Custom (CPU) against the lab's vs_p maths (GPU, ref_motes.html): world position and alpha
import sys, numpy as np
CAPS = sys.argv[1]
TAG = sys.argv[2] if len(sys.argv) > 2 else 'port'      # 'noarray' = the Quest variant
for c in range(5):
    P = np.fromfile(f'{TAG}_motes_{c}.f32', np.float32).reshape(-1, 4)
    R = np.fromfile(f'{CAPS}/ref_motes_{c}.f32', np.float32).reshape(-1, 4)
    dp = np.linalg.norm(P[:, :3] - R[:, :3] * 100.0, axis=1) * 10.0   # mm
    da = np.abs(P[:, 3] - R[:, 3])
    print(f'case {c}: pos err p99 {np.percentile(dp,99):.3f} mm max {dp.max():.2f} mm · alpha err p99 {np.percentile(da,99):.4f} max {da.max():.3f} · visible {(R[:,3]>0.01).mean():.2f}')
