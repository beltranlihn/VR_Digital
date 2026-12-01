"""Hojas de comparacion del estudio del entorno de Mind v2.
Uso: python tools/tunel_mind_v2/hojas.py   (desde la raiz del repo, despues de gen_claro.py)"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DOC = os.path.join(ROOT, 'docs', 'neurona-mind')
OUT = os.path.join(ROOT, 'tools', 'tunel_mind_v2', 'out')
BG = (17, 15, 28)


def font(sz):
    for f in ('segoeui.ttf', 'arial.ttf'):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


def tile(path, w, h, label):
    im = Image.open(path).convert('RGB')
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    im = im.crop((x, y, x + w, y + h))
    d = ImageDraw.Draw(im)
    f = font(20)
    tw = d.textlength(label, font=f)
    d.rectangle((0, 0, tw + 20, 34), fill=(0, 0, 0))
    d.text((10, 5), label, fill=(235, 230, 245), font=f)
    return im


def sheet(tiles, cols, name, gap=8):
    w, h = tiles[0].size
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new('RGB', (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap), BG)
    for i, t in enumerate(tiles):
        S.paste(t, (gap + (i % cols) * (w + gap), gap + (i // cols) * (h + gap)))
    S.save(os.path.join(DOC, name))
    print('HOJA', name, S.size)


# 1) referencia | estado actual del lab | prueba
W, H = 836, 470
cur = Image.open(os.path.join(DOC, 'lab_tunel_blender_v2_fino.png')).convert('RGB').crop((0, 0, 540, 400))
cur_p = os.path.join(OUT, '_actual_crop.png'); cur.save(cur_p)
sheet([tile(os.path.join(DOC, 'ref_entorno_v2.webp'), W, H, 'Referencia'),
       tile(cur_p, W, H, 'Lab actual (tunel de Blender v2)'),
       tile(os.path.join(DOC, 'estudio_v2_prueba.png'), W, H, 'Prueba: claro de masas, formula unlit'),
       tile(os.path.join(OUT, 'estudio_v2_prueba_t4.png'), W, H, 'Prueba, 4 s despues (oleaje que viaja)')],
      2, 'estudio_v2_hoja_comparacion.png')

# 2) las 6 miradas desde el asiento (100 grados)
names = (('frente', 'Frente'), ('izq', 'Izquierda 65'), ('der', 'Derecha 65'), ('arriba', 'Arriba 50'), ('abajo', 'Abajo 45'), ('atras', 'Atras'))
sheet([tile(os.path.join(OUT, 'vr_%s.png' % a), 560, 560, b) for a, b in names], 3, 'estudio_v2_hoja_miradas.png')
