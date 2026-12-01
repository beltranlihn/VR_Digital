"""verificar_texts_v6.py - comprueba el atlas de P3: cada clave de gen_texts_v6.TEXTS tiene rectangulo, las celdas no se
pisan, ningun texto toca el borde de su celda (= no se corta) y no hay tinta fuera de las celdas.

  python tools/obra_v6/verificar_texts_v6.py
"""
import json, os, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_texts_v6 as g  # noqa: E402


def check(png, rects_name, keys):
    im = Image.open(os.path.join(g.OUT, png)).convert('L')
    N = im.size[0]
    rects = json.load(open(os.path.join(g.OUT, rects_name), encoding='utf-8'))
    bad = []
    for k in keys:
        if k not in rects:
            bad.append('sin rectangulo: ' + k)
    boxes = {}
    for k, (u, v, us, vs, a) in rects.items():
        x0, y0 = int(round(u * N)), int(round(v * N))
        x1, y1 = x0 + int(round(us * N)), y0 + int(round(vs * N))
        if k == 'white':  # el rect de 'white' es el centro del bloque de 64
            x0, y0, x1, y1 = x0 - 16, y0 - 16, x1 + 16, y1 + 16
        if x1 > N or y1 > N:
            bad.append('fuera del atlas: ' + k)
        boxes[k] = (x0, y0, x1, y1)
        if k in ('dot', 'white'):
            continue
        cell = im.crop((x0, y0, x1, y1))
        bb = cell.getbbox()
        if bb is None:
            bad.append('celda vacia: ' + k)
            continue
        if bb[0] <= 1 or bb[1] <= 1 or bb[2] >= cell.size[0] - 1 or bb[3] >= cell.size[1] - 1:
            bad.append('toca el borde (se corta): %s bbox=%s celda=%s' % (k, bb, cell.size))
    ks = list(boxes)
    for i in range(len(ks)):
        for j in range(i + 1, len(ks)):
            a, b = boxes[ks[i]], boxes[ks[j]]
            if a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]:
                bad.append('se pisan: %s y %s' % (ks[i], ks[j]))
    mask = Image.new('L', im.size, 0)
    for b in boxes.values():
        mask.paste(255, b)
    outside = Image.composite(Image.new('L', im.size, 0), im, mask).getbbox()
    if outside:
        bad.append('tinta fuera de las celdas en %s' % (outside,))
    print('%s: %d rectangulos, %s' % (png, len(rects), 'OK' if not bad else 'FALLA'))
    for b in bad:
        print('  ' + b)
    return not bad


ok = check('T_V6Texts.png', 'texts_rects_v6.json', [t[0] for t in g.TEXTS if not t[0].startswith('res_')] + ['dot', 'white'])
ok &= check('T_V6TextsRes.png', 'texts_rects_v6_res.json', [t[0] for t in g.TEXTS if t[0].startswith('res_')])
sys.exit(0 if ok else 1)
