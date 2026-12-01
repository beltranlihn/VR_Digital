"""hoja_costura.py - recortes x4 de la costura: ideal (isosuperficie exacta) / malla Opt actual / malla Opt2 (solape 2 u en el VS
+ 2 pasos de Newton por el rayo de vista en el PS) y las diferencias x10 contra la ideal."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
sys.path.insert(0, os.path.dirname(__file__))
import run_shading as rs
from diag_costura import mesh, CASES
from diag_costura2 import ideal
f = ImageFont.truetype('arial.ttf', 15)
rows = []
for name, T, S, On, g, m in [c for c in CASES if c[0] in ('reposo', 'cuello', 'union')]:
    a, ca = ideal(T, S, On, g, m)
    b0, cb0, sea, zb = mesh(T, S, On, g, m, 0.0, proj=0)
    b1, cb1, _, _ = mesh(T, S, On, g, m, 2.0, proj=2)
    body = ndimage.binary_erosion((ca >= 0.999) & (cb0 >= 0.999), iterations=2)
    seaz = ndimage.binary_dilation(sea, iterations=2) & body
    d0 = np.abs(a - b0).max(axis=2); d1 = np.abs(a - b1).max(axis=2)
    sc = ndimage.uniform_filter(np.where(seaz, d0, 0), 25); cy, cx = np.unravel_index(np.argmax(sc), sc.shape)
    x0 = int(min(max(cx - 50, 0), 1100)); y0 = int(min(max(cy - 50, 0), 1100)); box = (x0, y0, x0 + 100, y0 + 100)
    dd = np.abs(b0 - b1).max(axis=2) * 255
    rest = body & ~ndimage.binary_dilation(sea, iterations=4)
    print('%-8s Opt->Opt2 fuera de la costura p99 %.2f max %.1f | costura vs ideal: Opt p99 %.1f -> Opt2 p99 %.1f' % (name, np.percentile(dd[rest], 99), dd[rest].max(), np.percentile(d0[seaz] * 255, 99), np.percentile(d1[seaz] * 255, 99)))
    rows.append((name, [a, b0, b1, np.repeat(np.clip(d0 * 10, 0, 1)[..., None], 3, 2), np.repeat(np.clip(d1 * 10, 0, 1)[..., None], 3, 2)], box))
labs = ['ideal (exacta)', 'malla Opt (hoy)', 'malla Opt2 (arreglo)', 'Opt - ideal x10', 'Opt2 - ideal x10']
sh = Image.new('RGB', (5 * 310 + 10, len(rows) * 345 + 10), (24, 24, 30)); d = ImageDraw.Draw(sh)
for r, (name, ims, box) in enumerate(rows):
    y = 10 + r * 345
    for c, im in enumerate(ims):
        t = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).crop(box).resize((300, 300), Image.NEAREST)
        sh.paste(t, (10 + c * 310, y + 25)); d.text((10 + c * 310, y + 4), name + ': ' + labs[c] + ' (x3)', fill=(255, 220, 160), font=f)
sh.save(os.path.join(rs.OUT, 'costura_antes_despues_offline.png'))
