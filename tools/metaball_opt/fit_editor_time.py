"""fit_editor_time.py - halla el T (reloj del material) de las capturas reales del editor, para poner el raymarch
offline al lado de la captura en el MISMO instante. Capturas: VR_Test/Saved/ClaudeScripts/metaball_opt/cap_*.png
(camara en (0,0,157.18) mirando +X, FOV horizontal 90, medido con WorldPosToScreenCoords)."""
import json, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from mb_field import BlobCenters, BreathMap, PAR
from mb_raymarch import make_cam, render_raymarch
CAPD = os.path.join(os.path.dirname(__file__), '..', '..', 'VR_Test', 'Saved', 'ClaudeScripts', 'metaball_opt')
W0, H0 = 1070, 862
TANV = H0 / W0          # tan vertical (horizontal = 1.0)
CAM = make_cam((-380 / 2.2, 0, 0), (0, 0, 0))

def load():
    ims = np.stack([np.asarray(Image.open(os.path.join(CAPD, 'cap_%d.png' % k)).convert('RGB')).astype(float) for k in range(6)])
    med = np.median(ims, axis=0)
    ts = [t[0] for t in json.load(open(os.path.join(CAPD, 'cap_meta.json')))['ts']]
    return ims, med, np.array(ts) - ts[0]

def blobmask(im, med):
    d = np.abs(im - med).max(axis=2)
    bluish = im[..., 2] > im[..., 0] + 25
    return (d > 18) & bluish

def sil(T, w, h):
    P, R, k, br = BlobCenters(T, 0, 0)
    hit, cov, n, t = render_raymarch(P, R, PAR['BlobRadius'], k, CAM, TANV, w, h)
    return hit > 0.5

if __name__ == '__main__':
    ims, med, dts = load()
    s = 4; w, h = W0 // s, H0 // s
    masks = [np.asarray(Image.fromarray(blobmask(ims[k], med).astype(np.uint8) * 255).resize((w, h))) > 127 for k in range(6)]
    valid = [np.ones_like(m) for m in masks]
    best = []
    for T0 in np.arange(0, 600, 0.2):
        m = sil(T0, w, h)
        inter = (m & masks[0]).sum(); uni = (m | masks[0]).sum()
        best.append((inter / max(uni, 1), T0))
    best.sort(reverse=True)
    cands = [b[1] for b in best[:40]]
    res = []
    for T0 in cands:
        for rate in [0.98, 1.0, 1.02]:
            sc = 0
            for k in range(6):
                m = sil(T0 + dts[k] * rate, w, h)
                sc += (m & masks[k]).sum() / max((m | masks[k]).sum(), 1)
            res.append((sc / 6, T0, rate))
    res.sort(reverse=True)
    print('mejores', res[:5])
    # refinar
    sc0, T0, rate = res[0]
    fine = []
    for dT in np.arange(-0.3, 0.31, 0.02):
        sc = 0
        for k in range(6):
            m = sil(T0 + dT + dts[k] * rate, w, h)
            sc += (m & masks[k]).sum() / max((m | masks[k]).sum(), 1)
        fine.append((sc / 6, T0 + dT))
    fine.sort(reverse=True)
    print('fino', fine[:3])
    json.dump(dict(T0=fine[0][1], rate=rate, iou=fine[0][0], dts=dts.tolist()), open(os.path.join(CAPD, 'fit_T.json'), 'w'))
