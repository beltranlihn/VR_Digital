"""make_sheets.py - comparison sheets of the study (reference / today / mock-ups) + luminance and palette numbers.
Run:  python tools/arbusto_attract/estudio/make_sheets.py <folder with the reference images 7.png 8.webp 9.webp>
"""
import sys, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ROOT = pathlib.Path(__file__).resolve().parents[3]
E = ROOT / 'docs/arbusto-attract/estudio'
I = pathlib.Path(sys.argv[1])
W, H = 960, 540


def cell(path, label, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    r = max(W / im.width, H / im.height); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    l = (im.width - W) // 2; t = (im.height - H) // 2; im = im.crop((l, t, l + W, t + H))
    d = ImageDraw.Draw(im); f = ImageFont.truetype('arial.ttf', 22)
    tw = d.textlength(label, font=f); d.rectangle((0, 0, tw + 24, 36), fill=(20, 20, 20)); d.text((12, 6), label, fill=(235, 235, 235), font=f)
    return im


def sheet(cells, cols, out):
    rows = (len(cells) + cols - 1) // cols; S = Image.new('RGB', (cols * W + (cols + 1) * 8, rows * H + (rows + 1) * 8), (17, 17, 17))
    for k, c in enumerate(cells): S.paste(c, (8 + (k % cols) * (W + 8), 8 + (k // cols) * (H + 8)))
    S.save(E / out, quality=90); print(out, S.size)


def stats(p, crop=None):
    im = Image.open(p).convert('RGB')
    if crop: im = im.crop(crop)
    a = np.asarray(im).astype(float); L = a @ np.array([.2126, .7152, .0722]); h = a.shape[0] // 2
    return 'lum p5/p50/p95 %3.0f %3.0f %3.0f | lower half RGB (%3.0f,%3.0f,%3.0f)' % (*np.percentile(L, [5, 50, 95]), *a[h:].reshape(-1, 3).mean(0))


HOY = (346, 0, 1799, 799)
sheet([cell(I / '8.webp', 'Referencia 1 (dunas + racimos)'), cell(I / '9.webp', 'Referencia 2 (mar continuo)'),
       cell(I / '7.png', 'Hoy (laboratorio)', HOY), cell(E / 'C_yaw-8.png', 'Maqueta camino C, hacia el sol'),
       cell(E / 'C_yaw75.png', 'Maqueta camino C, de costado'), cell(E / 'C_yaw165.png', 'Maqueta camino C, de espaldas al sol')], 2, 'comparacion_refe_hoy_maqueta.jpg')
sheet([cell(E / 'A_yaw-8.png', 'Camino A: solo racimos instanciados (908)'), cell(E / 'A_yaw75.png', 'Camino A, de costado'),
       cell(E / 'C_creciendo_22s.png', 'Camino C creciendo, 22 s'), cell(E / 'C_creciendo_40s.png', 'Camino C creciendo, 40 s')], 2, 'caminos_A_y_crecimiento.jpg')
print('ref 1   ', stats(I / '8.webp')); print('ref 2   ', stats(I / '9.webp')); print('hoy     ', stats(I / '7.png', HOY))
for f in ('C_yaw-8', 'C_yaw75', 'C_yaw165', 'A_yaw-8'): print('%-8s' % f, stats(E / (f + '.png')))
