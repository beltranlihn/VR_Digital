"""Analisis de paleta y estructura de luminancia de una imagen (referencia o captura).
Uso: python tools/tunel_mind_v2/analizar_ref.py <imagen> [<imagen2> ...]"""
import sys, colorsys
import numpy as np
from PIL import Image, ImageFilter

def hx(c):
    return '#%02X%02X%02X' % tuple(int(round(float(v))) for v in c)

def analizar(path):
    print('==', path)
    im0 = Image.open(path).convert('RGB')
    im = im0.resize((418, int(418 * im0.height / im0.width)), Image.LANCZOS)
    a = np.asarray(im).astype(float).reshape(-1, 3)
    rng = np.random.default_rng(1)
    k = 8
    c = a[rng.choice(len(a), k, replace=False)]
    for _ in range(40):
        l = ((a[:, None, :] - c[None]) ** 2).sum(2).argmin(1)
        c = np.array([a[l == i].mean(0) if (l == i).any() else c[i] for i in range(k)])
    for i in np.argsort(c.mean(1)):
        h, s, v = colorsys.rgb_to_hsv(*(c[i] / 255))
        print('  %s %5.1f%%  H %3.0f  S %.2f  V %.2f' % (hx(c[i]), 100 * (l == i).mean(), h * 360, s, v))
    A = np.asarray(im0).astype(float)
    lum = A.mean(2)
    bl = np.asarray(im0.convert('L').filter(ImageFilter.GaussianBlur(40))).astype(float)
    y, x = np.unravel_index(bl.argmax(), bl.shape)
    print('  zona mas clara (blur 40): x %d y %d  %s' % (x, y, hx(A[max(y-10,0):y+10, max(x-10,0):x+10].reshape(-1, 3).mean(0))))
    y, x = np.unravel_index(bl.argmin(), bl.shape)
    print('  zona mas oscura (blur 40): x %d y %d  %s' % (x, y, hx(A[max(y-10,0):y+10, max(x-10,0):x+10].reshape(-1, 3).mean(0))))
    flat = A.reshape(-1, 3); o = np.argsort(lum.ravel())
    n = len(o) // 500
    print('  0,2 %% mas claro: %s   0,2 %% mas oscuro: %s' % (hx(flat[o[-n:]].mean(0)), hx(flat[o[:n]].mean(0))))
    print('  luminancia: media %.0f  p1 %.0f  p50 %.0f  p99 %.0f (de 255)' % (lum.mean(), *np.percentile(lum, [1, 50, 99])))
    H, W = lum.shape
    yy, xx = np.mgrid[0:H, 0:W]
    r = np.hypot((xx - W / 2) / (W / 2), (yy - H / 2) / (H / 2))
    for lo, hi in ((0, .25), (.25, .5), (.5, .75), (.75, 1.0), (1.0, 1.5)):
        m = (r >= lo) & (r < hi)
        print('  anillo %.2f-%.2f del centro: lum %.0f  %s' % (lo, hi, lum[m].mean(), hx(A[m].mean(0))))
    for s in (2, 8, 32):
        g = np.asarray(im0.convert('L').filter(ImageFilter.GaussianBlur(s))).astype(float)
        print('  energia de detalle (pasa-alto sigma %d, sobre ancho %d): %.2f' % (s, W, (np.asarray(im0.convert('L')).astype(float) - g).std()))

for p in sys.argv[1:]:
    analizar(p)
