# compare_surf.py — every vertex of the amoeba: the Unreal WPO body (run on the CPU, half the vertices through the V-flip path)
# against the lab's own WGSL surface() run on the GPU (ref_surface.html). Units: skeleton units (1 = 14 cm).
import sys, numpy as np
CAPS = sys.argv[1]
TAG = sys.argv[2] if len(sys.argv) > 2 else 'port'      # 'noarray' = the Quest variant
for c in range(5):
    P = np.fromfile(f'{TAG}_surf_{c}.f32', np.float32).reshape(-1, 6)
    R = np.fromfile(f'{CAPS}/ref_surf_{c}.f32', np.float32).reshape(-1, 8)
    dp = np.linalg.norm(P[:, :3] - R[:, :3], axis=1)
    nd = (P[:, 3:6] * R[:, 4:7]).sum(1)
    ang = np.degrees(np.arccos(np.clip(nd, -1, 1)))
    print(f'case {c}: pos err p50 {np.median(dp)*140:.3f} mm  p99 {np.percentile(dp,99)*140:.3f} mm  max {dp.max()*140:.2f} mm  '
          f'(>1 mm: {(dp*140>1).sum()})  normal p99 {np.percentile(ang,99):.3f} deg max {ang.max():.2f} deg  nan {np.isnan(P).sum()}')
