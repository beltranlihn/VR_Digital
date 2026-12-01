"""run_shading.py - raymarch contra malla con el SOMBREADO COMPLETO del material (mb_shading.BlobShade), a 1200 px,
mas la validacion contra la captura real del editor. Escribe docs/metaball-optimizado/hoja_sombreado.png y
metrics_sombreado.json.   Uso: python tools/metaball_opt/run_shading.py"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
from mb_field import PAR, BlobCenters, BreathMap
from mb_raymarch import make_cam, render_raymarch
from mb_mesh import render_mesh
from mb_shading import BlobNormalFD, BlobShade, to_srgb
import run_analysis as ra
import fit_editor_time as fe

OUT = ra.OUT
W = H = 1200
TANH = 0.636            # 1 px = 0,00106 rad ~ 1 px del visor (eye buffer 1680x1760)
CAM = make_cam((-380 / 2.2, 0, 0), (0, 0, 0))
BG = np.array([0.41, 0.44, 0.73])   # lila lineal del cielo de Test_Breath detras del blob (aprox.)


def state(T, S, On):
    P, R, k, br = BlobCenters(T, S, On)
    rad = max(BreathMap(T % 600, S, On)[2], 0.5)
    return P, R, k, br, rad


def rm_image(T, S, On, GPh, Mot, cam=CAM, tanh=TANH, w=W, h=H, bg=None):
    P, R, k, br, rad = state(T, S, On)
    hit, cov, n, t = render_raymarch(P, R, rad, k, cam, tanh, w, h)
    p = render_raymarch.last_p
    m = cov > 0.002
    emi = np.zeros((h, w, 3))
    emi[m] = BlobShade(p[m], BlobNormalFD(p[m], P, R, k, rad), GPh, Mot, br)
    bgl = BG if bg is None else bg
    lin = emi * cov[..., None] + bgl * (1 - cov[..., None])
    return to_srgb(lin), cov, hit > 0.5


def mesh_image(T, S, On, GPh, Mot, level=5, ss=2):
    """Malla (variante celda) con el MISMO sombreado por muestra; ss x ss muestras por pixel ~ MSAA 4x."""
    P, R, k, br, rad = state(T, S, On)
    m, nb, ib, fb, zb = render_mesh(P, R, k, CAM, TANH, W * ss, H * ss, level, 'cell', nTrace=12, iso=rad * 0.02)
    # posiciones por muestra
    from mb_mesh import rasterize  # noqa
    pb = render_mesh.last_pb
    emi = np.zeros((H * ss, W * ss, 3))
    emi[m] = BlobShade(pb[m], BlobNormalFD(pb[m], P, R, k, rad), GPh, Mot, br)
    lin = np.where(m[..., None], emi, BG)
    lin = lin.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    cov = m.reshape(H, ss, W, ss).mean(axis=(1, 3))
    return to_srgb(lin), cov


def color_metrics(a, b, cov_a, cov_b):
    d = np.abs(a - b).max(axis=2) * 255
    body = ndimage.binary_erosion((cov_a >= 0.999) & (cov_b >= 0.999), iterations=2)
    sil = (cov_a > 0.5)
    band = ndimage.binary_dilation(sil ^ ndimage.binary_erosion(sil), iterations=2)
    out = {}
    for name, msk in [('cuerpo', body), ('borde', band)]:
        v = d[msk]
        out[name] = dict(p50=float(np.percentile(v, 50)), p99=float(np.percentile(v, 99)), px=int(msk.sum()))
    return out


def up(img, box, f):
    t = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).crop(box)
    return t.resize((t.width * f, t.height * f), Image.NEAREST)


def tile(img, size):
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.LANCZOS)


def thinnest(fun, i, j, span):
    best = None
    for t in np.linspace(-span, span, 61):
        T, S, On = fun(t)
        P, R, k, br, rad = state(T, S, On)
        c = -ra.pair_necks(P, R, k, rad * 0.02, 96)[i, j]
        if 0.05 < c < 1.5 and (best is None or c < best[0]):
            best = (c, t)
    return best


if __name__ == '__main__':
    # render_mesh no devuelve las posiciones: envolverlo para guardarlas
    import mb_mesh
    _orig = mb_mesh.render_mesh

    def _rm(P, R, k, cam, tanh, w, h, level=5, variant='cell', nTrace=24, nNewton=2, delta=0.0, iso=0.0):
        dirs, F = mb_mesh.ico(level)
        V = np.zeros((P.shape[0] * dirs.shape[0], 3))
        mb_mesh.build_vertices(dirs, P, R, k, iso, nTrace, nNewton, variant == 'cell', V)
        zb = np.zeros((h, w)); pb = np.zeros((h, w, 3)); ib = np.zeros((h, w), dtype=np.int64)
        mb_mesh.rasterize(V, F, dirs.shape[0], cam, tanh, w, h, P, R, k, variant == 'own', delta, zb, pb, ib)
        render_mesh.last_pb = pb
        return ib >= 0, None, ib, None, zb
    render_mesh = _rm
    globals()['render_mesh'] = _rm

    f1 = ra.font(24); f2 = ra.font(17)
    metrics = {}
    rows = []

    # ---- validacion: captura real del editor contra el raymarch offline en el MISMO instante (T ajustado)
    ims, med, dts = fe.load()
    fit = json.load(open(os.path.join(fe.CAPD, 'fit_T.json')))
    k = 0
    T = fit['T0'] + dts[k] * fit['rate']
    medl = (med / 255.0) ** 2.2
    off, cov_o, hit_o = rm_image(T, 0, 0, 0.0, 0.0, fe.CAM, fe.TANV, fe.W0, fe.H0, bg=medl)
    real = ims[k] / 255.0
    alma = ndimage.binary_dilation(real[..., 0] > real[..., 2] - 0.02, iterations=6)   # Alma (melocoton) y los iconos tapan
    icons = ndimage.binary_dilation((np.abs(real - real.mean(2, keepdims=True)).max(2) < 0.04) & (real.mean(2) < 0.6), iterations=4)
    msk = ndimage.binary_erosion(cov_o >= 0.999, iterations=3) & ~alma & ~icons
    d = np.abs(real - off).max(axis=2)[msk] * 255
    dl = (real.mean(2) - off.mean(2))[msk] * 255
    metrics['validacion_editor'] = dict(T=T, px=int(msk.sum()), dif_p50=float(np.percentile(d, 50)), dif_p99=float(np.percentile(d, 99)),
                                        sesgo_luminancia=float(np.median(dl)))
    print('validacion', metrics['validacion_editor'], flush=True)
    box = (250, 120, 830, 700)
    rows.append(('VALIDACION: captura REAL del editor (izq.) / raymarch offline en el mismo instante (der.)  -  dif. en el cuerpo p50 %.0f / p99 %.0f sobre 255 (el editor suma tonemapper y niebla)' % (metrics['validacion_editor']['dif_p50'], metrics['validacion_editor']['dif_p99']),
                 [Image.fromarray((real * 255).astype(np.uint8)).crop(box).resize((600, 600), Image.LANCZOS),
                  Image.fromarray((np.clip(off, 0, 1) * 255).astype(np.uint8)).crop(box).resize((600, 600), Image.LANCZOS)], None))

    # ---- estados + union + desprendimiento
    seqs = ra.pick_sequences({})
    byname = {s[0]: s for s in seqs}
    une = byname['REPOSO - se UNEN']; des = byname['EXHALAR (rampa de 4 s) - se DESPRENDEN']
    cases = [('REPOSO  (On 0, Motion 0,25 = idle, GradPhase 6)', (75.0, 0.0, 0.0), 6.0, 0.25, None),
             ('INHALAR sostenido  (Signed +1, Motion 0,25, GradPhase 2)', (75.0, 1.0, 1.0), 2.0, 0.25, None),
             ('EXHALAR sostenido  (Signed -1, Motion 0,25, GradPhase 11)', (75.0, -1.0, 1.0), 11.0, 0.25, None)]
    for lab, s, mot in [('UNION en reposo', une, 0.25), ('DESPRENDIMIENTO al exhalar (rampa, Motion 0,95)', des, 0.95)]:
        title, e, fun, span = s
        i, j = e['pair']
        b = thinnest(fun, i, j, span)
        tt = b[1] if b else 0.0
        cases.append(('%s  (cuello al limite, t=%+.2f s)' % (lab, tt), fun(tt), 4.0, mot, (i, j)))
    for lab, (T, S, On), gph, mot, pair in cases:
        a, cov_a, hit_a = rm_image(T, S, On, gph, mot)
        b, cov_b = mesh_image(T, S, On, gph, mot)
        cm = color_metrics(a, b, cov_a, cov_b)
        metrics[lab] = cm
        print(lab, cm, flush=True)
        P, R, kk, br, rad = state(T, S, On)
        if pair:
            c = ra.project(ra.neck_point(P, R, kk, pair[0], pair[1], rad * 0.02), CAM, TANH, W, H)
        else:
            j0 = int(np.argmax(R)); c = ra.project(P[j0], CAM, TANH, W, H)
        cx = int(min(max(c[0], 113), W - 113)); cy = int(min(max(c[1], 113), H - 113))
        bx = (cx - 112, cy - 112, cx + 113, cy + 113)
        rows.append(('%s  -  dif. cuerpo p50 %.1f / p99 %.1f, borde p50 %.1f / p99 %.1f (sobre 255)' % (lab, cm['cuerpo']['p50'], cm['cuerpo']['p99'], cm['borde']['p50'], cm['borde']['p99']),
                     [tile(a, 600), tile(b, 600), up(a, bx, 2), up(b, bx, 2)], None))
        Image.fromarray((np.concatenate([a, b], 1) * 255).astype(np.uint8)).save(os.path.join(OUT, 'sombreado_1200_%d.png' % len(rows)))

    # ---- hoja
    gap = 10
    Wt = 20 + 600 * 2 + 450 * 2 + gap * 3 + 20
    Ht = 60 + len(rows) * (600 + 50)
    sh = Image.new('RGB', (Wt, Ht), (24, 24, 30))
    d = ImageDraw.Draw(sh)
    d.text((20, 15), 'Sombreado COMPLETO de M_BreathBlob_SC (luz que se balancea, flujo, GradPhase, Motion; valores de la instancia)  -  raymarch | malla L5 (MSAA ~4x) | x2 raymarch | x2 malla',
           fill=(230, 230, 240), font=f2)
    y = 60
    for lab, tiles, _ in rows:
        d.text((20, y), lab, fill=(255, 220, 160), font=f2)
        x = 20
        for n, t in enumerate(tiles):
            sh.paste(t, (x, y + 28))
            if len(tiles) == 4:
                d.text((x + 6, y + 32), ['raymarch', 'malla', 'raymarch x2', 'malla x2'][n], fill=(20, 20, 40), font=f2)
            else:
                d.text((x + 6, y + 32), ['captura real (editor)', 'raymarch offline'][n], fill=(20, 20, 40), font=f2)
            x += t.width + gap
        y += 600 + 50
    sh.save(os.path.join(OUT, 'hoja_sombreado.png'))
    json.dump(metrics, open(os.path.join(OUT, 'metrics_sombreado.json'), 'w'), indent=1, default=str)
    print('listo')
