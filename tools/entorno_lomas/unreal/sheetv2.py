# sheetv2.py NAME COLS [titulo] -> decodifica cap/<NAME>_*.txt (orden alfabetico salvo el orden std de poses) y arma
# docs/entorno-lomas/caps/<NAME>.png en COLS columnas, con el rotulo de cada captura
import json, sys, os, base64, glob
from PIL import Image, ImageDraw
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
CAP = os.path.join(B, 'VR_Test', 'Saved', 'ClaudeScripts', 'EntornoLomas', 'cap')
OUT = os.path.join(B, 'docs', 'entorno-lomas', 'caps')
ORD = ['frente', 'izquierda', 'derecha', 'atras', 'abajo']
def find(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == 'data' and isinstance(v, str) and len(v) > 1000: return v
            r = find(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
name, cols = sys.argv[1], int(sys.argv[2])
title = sys.argv[3] if len(sys.argv) > 3 else name
fs = glob.glob(os.path.join(CAP, name + '_*.txt'))
def key(f):
    s = os.path.basename(f)[len(name) + 1:-4]
    pal = s.split('_P')[-1] if '_P' in s else '0'
    pose = s.split('_P')[0]
    return (pal, ORD.index(pose) if pose in ORD else 9, pose)
fs.sort(key=key)
ims = []
for f in fs:
    png = f[:-4] + '.png'
    open(png, 'wb').write(base64.b64decode(find(json.load(open(f)))))
    ims.append((os.path.basename(f)[len(name) + 1:-4], Image.open(png).convert('RGB')))
w, h = ims[0][1].size
rows = (len(ims) + cols - 1) // cols
s = Image.new('RGB', (w * cols, h * rows), (30, 30, 30))
for i, (lab, im) in enumerate(ims):
    s.paste(im, ((i % cols) * w, (i // cols) * h))
    ImageDraw.Draw(s).text(((i % cols) * w + 10, (i // cols) * h + 10), '%s . %s' % (title, lab), fill=(0, 0, 0))
s.thumbnail((1600, 4000))
s.save(os.path.join(OUT, name + '.png'))
print(name, len(ims), s.size)
