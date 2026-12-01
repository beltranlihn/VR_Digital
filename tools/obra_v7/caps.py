"""caps.py (2026-11-23, QA) - capturas de la V7: de base64 a PNG, recorte x2 del elemento y hoja de contactos. Sin editor.

Las capturas salen del editor como base64 en .txt (CaptureEditorImage + AssetTools.write_file, que no acepta .png):
VR_Test/Saved/ClaudeScripts/ObraV7/caps/raw/<nombre>.txt.

  python tools/obra_v7/caps.py png                       # cada raw/*.txt sin .png -> caps/<nombre>.png
  python tools/obra_v7/caps.py recorte <png> x0 y0 x1 y1 [--x 2]     # recorte del ELEMENTO ampliado (memoria verificar-recorte)
  python tools/obra_v7/caps.py hoja <salida.jpg> <png> [<png> ...] [--cols 3] [--ancho 640]   # hoja de contactos con rotulos
  python tools/obra_v7/caps.py tres <salida.jpg> <antes.png> <durante.png> <despues.png> x0 y0 x1 y1   # el elemento en 3 estados

Lo que se mira se mira en el recorte, no en la escena entera. Una hoja por tarea, no veinte imagenes sueltas.
"""
import base64, glob, os, sys
from PIL import Image, ImageDraw

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CAPS = os.path.join(ROOT, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "caps")


def a_png():
    n = 0
    for t in sorted(glob.glob(os.path.join(CAPS, "raw", "*.txt"))):
        p = os.path.join(CAPS, os.path.splitext(os.path.basename(t))[0] + ".png")
        if os.path.exists(p):
            continue
        s = open(t, encoding="ascii", errors="ignore").read().strip()
        if s.startswith("data:"):
            s = s.split(",", 1)[1]
        open(p, "wb").write(base64.b64decode(s))
        n += 1
        print(p)
    print("%d capturas nuevas" % n)


def recorte(png, box, x=2.0, salida=None):
    im = Image.open(png).convert("RGB").crop(box)
    im = im.resize((int(im.width * x), int(im.height * x)), Image.LANCZOS)
    salida = salida or os.path.splitext(png)[0] + "_rec.png"
    im.save(salida)
    return salida


def hoja(salida, pngs, cols=3, ancho=640, rotulos=None):
    ims = [Image.open(p).convert("RGB") for p in pngs]
    ims = [im.resize((ancho, int(im.height * ancho / im.width)), Image.LANCZOS) for im in ims]
    alto = max(im.height for im in ims) + 22
    filas = (len(ims) + cols - 1) // cols
    H = Image.new("RGB", (cols * ancho, filas * alto), (24, 24, 24))
    d = ImageDraw.Draw(H)
    for i, im in enumerate(ims):
        x, y = (i % cols) * ancho, (i // cols) * alto
        H.paste(im, (x, y + 22))
        d.text((x + 6, y + 4), (rotulos[i] if rotulos else os.path.basename(pngs[i])), fill=(230, 230, 230))
    H.save(salida, quality=88)
    print(salida)


def main():
    a = sys.argv[1:]
    if not a or a[0] == "png":
        a_png()
    elif a[0] == "recorte":
        x = float(a[a.index("--x") + 1]) if "--x" in a else 2.0
        print(recorte(a[1], tuple(int(v) for v in a[2:6]), x))
    elif a[0] == "hoja":
        cols = int(a[a.index("--cols") + 1]) if "--cols" in a else 3
        ancho = int(a[a.index("--ancho") + 1]) if "--ancho" in a else 640
        pngs = [p for p in a[2:] if p.lower().endswith(".png") or p.lower().endswith(".jpg")]
        hoja(a[1], pngs, cols, ancho)
    elif a[0] == "tres":
        box = tuple(int(v) for v in a[5:9])
        recs = [recorte(p, box, 2.0, os.path.splitext(p)[0] + "_rec.png") for p in a[2:5]]
        hoja(a[1], recs, cols=3, ancho=480, rotulos=["antes", "durante", "despues"])
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
