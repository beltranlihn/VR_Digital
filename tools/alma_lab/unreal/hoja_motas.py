# hoja_motas.py - compara la cascara de motas antes (circular) y despues (contorno) en reposo, voz y Glide.
# Uso: python hoja_motas.py <primer HighresScreenshot nuevo> -> docs/alma-lab/caps/motas_contorno.jpg
import sys, os
from PIL import Image, ImageDraw
R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
D = os.path.join(R, "VR_Test", "Saved", "Screenshots", "WindowsEditor")
n0 = int(sys.argv[1])
cols = [("reposo", 0), ("voz +2 s", 1), ("voz +3,6 s", 2), ("Glide +1,2 s", 5), ("Glide 2 +1,2 s", 6)]
rows = [("antes (cascara circular)", 1129), ("ahora (contorno de la ameba)", n0)]
W, H = 360, 300
out = Image.new("RGB", (W * len(cols), (H + 20) * len(rows) + 20), (18, 18, 22))
d = ImageDraw.Draw(out)
for r, (rn, base) in enumerate(rows):
    y = 20 + r * (H + 20)
    d.text((6, y - 16), rn, fill=(220, 220, 255))
    for c, (cn, k) in enumerate(cols):
        im = Image.open(os.path.join(D, "HighresScreenshot%05d.png" % (base + k))).convert("RGB")
        box = (250, 200, 1350, 1120) if k < 5 else (0, 200, 1600, 1200)
        t = im.crop(box); t.thumbnail((W, H)); out.paste(t, (c * W, y)); d.text((c * W + 6, y + 4), cn, fill=(255, 255, 255))
out.save(os.path.join(R, "docs", "alma-lab", "caps", "motas_contorno.jpg"), quality=88)
print(out.size)
