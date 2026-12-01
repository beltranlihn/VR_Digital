"""Hojas del Claro v1 (laboratorio web, modo Clearing) a partir de las capturas del canvas.
Uso: python tools/tunel_mind_v2/hojas_claro.py <carpeta_de_capturas>
Espera: ref.png, frente.png, izq.png, der.png, arriba.png, abajo.png, atras.png, t0.png, t4.png, act_baja.png, act_alta.png"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DOC = os.path.join(ROOT, 'docs', 'neurona-mind')
CAPS = os.path.abspath(sys.argv[1])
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


c = lambda n: os.path.join(CAPS, n)
W, H = 836, 470
Image.open(c('ref.png')).convert('RGB').save(os.path.join(DOC, 'claro_v1_frente.png'))
sheet([tile(os.path.join(DOC, 'ref_entorno_v2.webp'), W, H, 'Referencia'),
       tile(os.path.join(DOC, 'estudio_v2_prueba.png'), W, H, 'Prueba del estudio (Blender, neurona de relleno)'),
       tile(c('ref.png'), W, H, 'Claro v1 en el laboratorio (WebGPU, neurona aprobada)'),
       tile(c('frente.png'), W, H, 'Claro v1, vista de asiento (campo del laboratorio)')],
      2, 'claro_v1_hoja_referencia.png')
names = (('frente', 'Frente'), ('izq', 'Izquierda 65'), ('der', 'Derecha 65'), ('arriba', 'Arriba 50'), ('abajo', 'Abajo 45'), ('atras', 'Atras'))
sheet([tile(c(a + '.png'), 640, 480, b) for a, b in names], 3, 'claro_v1_hoja_miradas.png')
sheet([tile(c('t0.png'), W, H, 't = 0'), tile(c('t4.png'), W, H, '4 s despues (el oleaje viaja hacia el asiento)'),
       tile(c('act_baja.png'), W, H, 'Actividad baja (0,10)'), tile(c('act_alta.png'), W, H, 'Actividad alta (0,90)')],
      2, 'claro_v1_hoja_movimiento_actividad.png')
