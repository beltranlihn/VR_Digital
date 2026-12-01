# compare_q.py <mesh dir> [tags] — the Quest chain (run_bake) against the approved port (run_port / run_motes = the lab,
# p99 0.002 mm) on the SAME mesh
import numpy as np, sys, os
os.chdir(sys.argv[1])            # the mesh dir: .. (full) or lite
for tag in sys.argv[2:] or ['q', 'qh']:
    for c in range(5):
        P = np.fromfile(f'{tag}_surf_{c}.f32', np.float32).reshape(-1, 6); R = np.fromfile(f'port_surf_{c}.f32', np.float32).reshape(-1, 6)
        dp = np.linalg.norm(P[:, :3] - R[:, :3], axis=1) * 140
        ang = np.degrees(np.arccos(np.clip((P[:, 3:] * R[:, 3:]).sum(1), -1, 1)))
        M = np.fromfile(f'{tag}_motes_{c}.f32', np.float32).reshape(-1, 4); Mr = np.fromfile(f'port_motes_{c}.f32', np.float32).reshape(-1, 4)
        vis = Mr[:, 3] > 0.002                       # buried / back-facing motes (alpha 0) do not count
        dm = np.linalg.norm(M[vis, :3] - Mr[vis, :3], axis=1) * 10; da = np.abs(M[:, 3] - Mr[:, 3])
        print(f'{tag} case {c}: skin p99 {np.percentile(dp,99):.3f} max {dp.max():.3f} mm · normal p99 {np.percentile(ang,99):.3f} max {ang.max():.3f} deg'
              f' · visible motes p99 {np.percentile(dm,99):.3f} max {dm.max():.3f} mm, alpha max err {da.max():.4f} · NaN {int(np.isnan(P).sum() + np.isnan(M).sum())}')
