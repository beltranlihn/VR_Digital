"""diag_costura.py - la 'linea' en las uniones de la malla: raymarch contra malla (una cara, 10 pasos, celda con solape
cellDelta), con el sombreado completo, a 1200 px (~1 px del visor) y MSAA ~4x. Mide la diferencia de color en la COSTURA
(pixeles donde cambia la gota duena) y fuera de ella, y guarda recortes x4 de la peor costura."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
import run_shading as rs, mb_mesh
from mb_shading import BlobShade, BlobNormalFD, to_srgb
OUT = os.path.join(rs.OUT)
CASES = [('reposo', 75.0, 0, 0, 6.0, .25), ('union', 23.95, 0, 0, 4.0, .25), ('exhalar', 75.0, -1, 1, 11.0, .25), ('cuello', 68.84, -0.3, 1, 4.0, .95), ('reposo2', 60.0, 0, 0, 3.0, .25)]

def mesh(T, S, On, g, m, delta, ss=2, proj=False):
    P, R, k, br, rad = rs.state(T, S, On); dirs, F = mb_mesh.ico(5)
    V = np.zeros((6 * len(dirs), 3)); mb_mesh.build_vertices(dirs, P, R, k, rad * 0.02, 10, 2, True, V, delta)
    W = 1200 * ss
    zb = np.zeros((W, W)); pb = np.zeros((W, W, 3)); ib = np.zeros((W, W), dtype=np.int64)
    mb_mesh.rasterize(V, F, len(dirs), rs.CAM, rs.TANH, W, W, P, R, k, False, 0.0, zb, pb, ib, 1)
    msk = ib >= 0
    pp = pb[msk]
    if proj:
        # PS: Newton sobre el campo GLOBAL a lo largo del RAYO DE VISTA (camara -> fragmento): el punto que veria el raymarch
        from mb_shading import _field_np
        vd = pp - rs.CAM[0:3][None]; vd /= np.linalg.norm(vd, axis=1, keepdims=True)
        for _ in range(int(proj)):
            f0 = _field_np(pp, P, R, k) - rad * 0.02
            e = 0.01
            gx = (_field_np(pp + [e, 0, 0], P, R, k) - _field_np(pp - [e, 0, 0], P, R, k)) / (2 * e)
            gy = (_field_np(pp + [0, e, 0], P, R, k) - _field_np(pp - [0, e, 0], P, R, k)) / (2 * e)
            gz = (_field_np(pp + [0, 0, e], P, R, k) - _field_np(pp - [0, 0, e], P, R, k)) / (2 * e)
            gv = gx * vd[:, 0] + gy * vd[:, 1] + gz * vd[:, 2]
            gv = np.where(np.abs(gv) < 0.2, np.sign(gv + 1e-9) * 0.2, gv)
            st = np.clip(-f0 / gv, -1.0, 1.0)
            pp = pp + vd * st[:, None]
    emi = np.zeros((W, W, 3)); emi[msk] = BlobShade(pp, BlobNormalFD(pp, P, R, k, rad), g, m, br)
    lin = np.where(msk[..., None], emi, rs.BG).reshape(1200, ss, 1200, ss, 3).mean(axis=(1, 3))
    # costura: pixeles donde el id de la malla cambia entre vecinos (en la resolucion de muestras)
    # costura VERDADERA = cambia la gota duena SIN salto de profundidad (los contornos de oclusion tienen salto)
    sea = np.zeros((W, W), bool)
    zt = 0.6
    sea[:, 1:] |= (ib[:, 1:] != ib[:, :-1]) & (ib[:, 1:] >= 0) & (ib[:, :-1] >= 0) & (np.abs(zb[:, 1:] - zb[:, :-1]) < zt)
    sea[1:, :] |= (ib[1:, :] != ib[:-1, :]) & (ib[1:, :] >= 0) & (ib[:-1, :] >= 0) & (np.abs(zb[1:, :] - zb[:-1, :]) < zt)
    sea = sea.reshape(1200, ss, 1200, ss).any(axis=(1, 3))
    return to_srgb(lin), msk.reshape(1200, ss, 1200, ss).mean(axis=(1, 3)), sea, zb

if __name__ == '__main__':
    deltas = [float(x) for x in (sys.argv[1:] or ['0', '0.5', '1', '2'])]
    crops = []
    for name, T, S, On, g, m in CASES:
        a, ca, ha = rs.rm_image(T, S, On, g, m)
        line = []
        for d in deltas:
            b, cb, sea, zb = mesh(T, S, On, g, m, d)
            body = ndimage.binary_erosion((ca >= 0.999) & (cb >= 0.999), iterations=2)
            seaz = ndimage.binary_dilation(sea, iterations=2) & body
            rest = body & ~seaz
            dif = np.abs(a - b).max(axis=2) * 255
            line.append('d=%.1f costura p99 %.1f max %.0f (px %d) | resto p99 %.2f' % (d, np.percentile(dif[seaz], 99) if seaz.any() else 0, dif[seaz].max() if seaz.any() else 0, seaz.sum(), np.percentile(dif[rest], 99)))
            if name == 'union':
                ys, xs = np.nonzero(seaz & (dif > 6)) if (seaz & (dif > 6)).any() else np.nonzero(seaz)
                if len(ys):
                    cy, cx = int(np.median(ys)), int(np.median(xs))
                    if d == deltas[0]:
                        box = (max(cx - 50, 0), max(cy - 50, 0), max(cx - 50, 0) + 100, max(cy - 50, 0) + 100)
                    crops.append(('malla d=%.1f' % d, b, box))
        if name == 'union':
            crops.insert(0, ('raymarch', a, box))
        print(name); [print('   ' + l) for l in line]
    f = ImageFont.truetype('arial.ttf', 16)
    sh = Image.new('RGB', (len(crops) * 410 + 10, 450), (24, 24, 30)); dd = ImageDraw.Draw(sh)
    for i, (lab, im, box) in enumerate(crops):
        t = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).crop(box).resize((400, 400), Image.NEAREST)
        sh.paste(t, (10 + i * 410, 40)); dd.text((10 + i * 410, 12), lab + '  (x4)', fill=(255, 220, 160), font=f)
    sh.save(os.path.join(OUT, 'costura_x4_offline.png'))
