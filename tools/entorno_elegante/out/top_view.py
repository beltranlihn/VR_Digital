import sys, os, numpy as np, comps_e5, eleg_model as EM
if os.environ.get("NOGAPS"):
    [EM.BM.COMPS[n].pop("gaps", None) for n in comps_e5.POSES]
from PIL import Image
L = float(sys.argv[1]) if len(sys.argv) > 1 else 150.0
ims = []
for nm in comps_e5.POSES:
    C = EM.Campo(nm, NAZ=8192)
    x = np.linspace(-L, L, 500); X, Y = np.meshgrid(x, -x)
    H = C.h_xy(X, Y)
    gy, gx = np.gradient(H, x[1] - x[0])
    nx, ny, nz = -gx, gy, np.ones_like(H); n = np.sqrt(nx**2 + ny**2 + nz**2)
    l = np.array([-0.5, 0.5, 0.7]); l /= np.linalg.norm(l)
    sh = np.clip((nx * l[0] + ny * l[1] + nz * l[2]) / n, 0, 1)
    hh = (H - H.min()) / (np.percentile(H, 99) - H.min() + 1e-6)
    img = np.stack([sh * 200 + 40 * hh, sh * 200 + 30 * hh, sh * 220 + 20 * hh], -1).clip(0, 255).astype(np.uint8)
    ims.append(Image.fromarray(img))
W = Image.new("RGB", (1500, 500))
for i, im in enumerate(ims): W.paste(im, (500 * i, 0))
W.save("out/top_view_%d%s.png" % (int(L), os.environ.get("NOGAPS", "")))
