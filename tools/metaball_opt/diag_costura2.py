"""diag_costura2.py - referencia IDEAL (isosuperficie exacta F = iso por biseccion sobre el rayo) contra la malla, con el
sombreado completo. La 'linea' se ve como diferencia concentrada en la costura (cambio de gota duena sin salto de profundidad).
Guarda recortes x4 de la malla, la ideal y la diferencia x10 en la peor costura de cada caso."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
import run_shading as rs, mb_mesh
from mb_shading import BlobShade, BlobNormalFD, to_srgb, _field_np
from mb_raymarch import render_raymarch
from diag_costura import mesh, CASES

def ideal(T, S, On, g, m, ss=2):
    P, R, k, br, rad = rs.state(T, S, On); W = 1200 * ss; iso = rad * 0.02
    hit, cov, n, t = render_raymarch(P, R, rad, k, rs.CAM, rs.TANH, W, W)
    hm = hit > 0.5
    ys, xs = np.nonzero(hm)
    u = ((xs + 0.5) / W * 2 - 1) * rs.TANH; v = (1 - (ys + 0.5) / W * 2) * rs.TANH
    d = rs.CAM[3:6][None] + u[:, None] * rs.CAM[6:9][None] + v[:, None] * rs.CAM[9:12][None]
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    tt = t[ys, xs]
    lo = tt - 2.0; hi = tt + 0.5
    for _ in range(30):
        mid = 0.5 * (lo + hi); p = rs.CAM[0:3][None] + d * mid[:, None]
        f = _field_np(p, P, R, k) - iso
        hi = np.where(f < 0, mid, hi); lo = np.where(f < 0, lo, mid)
    p = rs.CAM[0:3][None] + d * (0.5 * (lo + hi))[:, None]
    emi = np.zeros((W, W, 3)); emi[ys, xs] = BlobShade(p, BlobNormalFD(p, P, R, k, rad), g, m, br)
    lin = np.where(hm[..., None], emi, rs.BG).reshape(1200, ss, 1200, ss, 3).mean(axis=(1, 3))
    return to_srgb(lin), hm.reshape(1200, ss, 1200, ss).mean(axis=(1, 3))

if __name__ == '__main__':
    args = sys.argv[1:] or ['0']
    deltas = [float(x.split('p')[0]) for x in args]
    projs = [int(x.split('p')[1]) if 'p' in x else 0 for x in args]
    f = ImageFont.truetype('arial.ttf', 15)
    rows = []
    for name, T, S, On, g, m in CASES:
        a, ca = ideal(T, S, On, g, m)
        out = []
        for di, dl in enumerate(deltas):
            b, cb, sea, zb = mesh(T, S, On, g, m, dl, proj=projs[di])
            body = ndimage.binary_erosion((ca >= 0.999) & (cb >= 0.999), iterations=2)
            seaz = ndimage.binary_dilation(sea, iterations=2) & body
            rest = body & ~seaz
            dif = np.abs(a - b).max(axis=2) * 255
            out.append('d=%.1f%s costura p99 %.1f max %.0f | resto p99 %.2f max %.0f' % (dl, ('+rayo%d' % projs[di]) if projs[di] else '', np.percentile(dif[seaz], 99) if seaz.any() else 0, dif[seaz].max() if seaz.any() else 0, np.percentile(dif[rest], 99), dif[rest].max()))
            if di == 0 and seaz.any():
                sc = ndimage.uniform_filter(np.where(seaz, dif, 0), 25)
                cy, cx = np.unravel_index(np.argmax(sc), sc.shape)
                box = (int(min(max(cx - 50, 0), 1100)), int(min(max(cy - 50, 0), 1100)))
                box = (box[0], box[1], box[0] + 100, box[1] + 100)
            if seaz.any():
                rows.append((name, dl, a, b, np.clip(dif * 10 / 255, 0, 1), sea, box))
        print(name); [print('   ' + l) for l in out]
    sh = Image.new('RGB', (4 * 330 + 10, len(rows) * 360 + 10), (24, 24, 30)); dd = ImageDraw.Draw(sh)
    for r, (name, dl, a, b, dif, sea, box) in enumerate(rows):
        y = 10 + r * 360
        dd.text((10, y), '%s  d=%.1f  (x3; diferencia x10)' % (name, dl), fill=(255, 220, 160), font=f)
        for c, im in enumerate([a, b, np.repeat(dif[..., None], 3, 2), np.repeat(sea[..., None].astype(float), 3, 2)]):
            t = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).crop(box).resize((320, 320), Image.NEAREST)
            sh.paste(t, (10 + c * 330, y + 25))
    sh.save(os.path.join(rs.OUT, 'costura_diag_offline.png'))
