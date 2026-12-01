# sheet.py NAME TITLE NVIEWS [paletas] -> decodifica <NAME>_P<p>_<k>.txt y arma docs/entorno-lomas/caps/<NAME>.png (filas = paletas)
import json, sys, os, base64
from PIL import Image, ImageDraw
CAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'VR_Test', 'Saved', 'ClaudeScripts', 'EntornoLomas', 'cap')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'docs', 'entorno-lomas', 'caps')
PN = ['P1 Laguna pizarra', 'P2 Amanecer durazno', 'P3 Carbon y oro', 'P4 Hielo azul']
def find(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'data' and isinstance(v, str) and len(v) > 1000:
                return v
            r = find(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
name, title, nv = sys.argv[1], sys.argv[2], int(sys.argv[3])
pals = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else [1, 2, 3, 4]
rows = []
for p in pals:
    row = []
    for k in range(nv):
        f = os.path.join(CAP, '%s_P%d_%d' % (name, p, k))
        open(f + '.png', 'wb').write(base64.b64decode(find(json.load(open(f + '.txt')))))
        row.append(Image.open(f + '.png').convert('RGB'))
    rows.append(row)
w, h = rows[0][0].size
s = Image.new('RGB', (w * nv, h * len(rows)))
for i, row in enumerate(rows):
    for k, im in enumerate(row):
        s.paste(im, (k * w, i * h))
    ImageDraw.Draw(s).text((10, i * h + 10), '%s . %s' % (title, PN[pals[i] - 1]), fill=(0, 0, 0))
s.thumbnail((1600, 4000))
s.save(os.path.join(OUT, name + '.png'))
print(s.size)
