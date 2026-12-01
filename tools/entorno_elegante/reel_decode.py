# reel_decode.py - pasa los cuadros f####.txt (base64 de CaptureViewport) a PNG 1920x1080 y borra el .txt.
# El viewport mide 1070x862: se recorta al centro 16:9 (1070x602) y se escala x1,79 con Lanczos.
import base64, glob, json, os, sys
from PIL import Image
D = sys.argv[1]
def find(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "data" and isinstance(v, str) and len(v) > 1000: return v
            r = find(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find(v)
            if r: return r
n = 0
for t in sorted(glob.glob(os.path.join(D, "f*.txt"))):
    p = t[:-4] + ".png"
    raw = base64.b64decode(find(json.load(open(t))))
    open(p + ".raw.png", "wb").write(raw)
    im = Image.open(p + ".raw.png").convert("RGB"); W, H = im.size
    h = int(round(W * 9 / 16)); y0 = (H - h) // 2
    im.crop((0, y0, W, y0 + h)).resize((1920, 1080), Image.LANCZOS).save(p)
    os.remove(p + ".raw.png"); os.remove(t); n += 1
print(n, "cuadros")
