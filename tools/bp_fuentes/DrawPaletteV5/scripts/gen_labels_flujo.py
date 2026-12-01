# gen_labels_flujo.py — textos impresos de la paleta "flujo" (Python del sistema: Blender no trae PIL).
# Una lámina en planta: ventana x -160..190, y -110..110 mm a 10 px/mm (3500 x 2200). Blanco = tinta.
# El PNG va SIN voltear: Blender pone la fila de arriba en V=1 (= y máxima). Las medidas copian gen_palette_flujo.py.
import os, math
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\Fonts\Avenir Book.ttf')
X0, X1, Y0, Y1, PX = -160.0, 190.0, -110.0, 110.0, 10.0
W, H = int((X1 - X0) * PX), int((Y1 - Y0) * PX)
ROW_X = [-78.0, -40.0, -2.0, 36.0]
ROW_SLOPE = 0.10
def row_y(x):
    return 38.0 + ROW_SLOPE * (x + 78.0)
KEY_HY, GAP = 13.0, 2.4
CHAN = dict(x0=-88.0, x1=36.0, w0=2.2, w1=7.0)

def to_px(x, y):
    return ((x - X0) * PX, (Y1 - y) * PX)

def spaced(t):
    return ' '.join(t) if ' ' not in t else '   '.join(' '.join(w) for w in t.split(' '))

def label(sheet, text, cx, cy, cap_mm, ang_deg):
    size = int(cap_mm * PX / 0.70)                 # tamaño de fuente para esa altura de mayúscula (Avenir ~0,70)
    f = ImageFont.truetype(FONT, size)
    t = spaced(text)
    tmp = Image.new('L', (int(size * len(t) * 0.8) + 40, int(size * 1.6)), 0)
    d = ImageDraw.Draw(tmp)
    bb = d.textbbox((0, 0), t, font=f)
    tmp = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), 0)
    d = ImageDraw.Draw(tmp)
    d.text((10 - bb[0], 10 - bb[1]), t, font=f, fill=255)
    rot = tmp.rotate(ang_deg, resample=Image.BICUBIC, expand=True)
    px, py = to_px(cx, cy)
    sheet.paste(rot, (int(px - rot.width / 2), int(py - rot.height / 2)), rot)

sheet = Image.new('L', (W, H), 0)
xm = 0.5 * (ROW_X[0] + ROW_X[-1])
off = KEY_HY + GAP + 9.0
ang = math.degrees(math.atan(ROW_SLOPE))
label(sheet, 'COLORS', xm, row_y(xm) + off, 4.2, ang)
label(sheet, 'BRUSHES', xm, -(row_y(xm) + off), 4.2, -ang)
# BRUSH SCALE: sobre el canal, centrado en su recorrido; − y + en las puntas
cx = 0.5 * (CHAN['x0'] + CHAN['x1'])
label(sheet, 'BRUSH SCALE', cx - 6, 14.5, 3.4, 0.0)
d = ImageDraw.Draw(sheet)
for (x, y, plus) in ((CHAN['x0'] - 2.0, 9.5, False), (CHAN['x1'] + 1.0, 14.0, True)):
    px, py = to_px(x, y)
    L = 2.2 * PX; t = 0.45 * PX
    d.rectangle([px - L, py - t, px + L, py + t], fill=255)
    if plus:
        d.rectangle([px - t, py - L, px + t, py + L], fill=255)
sheet.save(os.path.join(HERE, '..', 'T_PaletteF_Labels.png'))

# texto del botón de borrar
f = ImageFont.truetype(FONT, 150)
im = Image.new('L', (1024, 256), 0); d = ImageDraw.Draw(im)
t = 'E R A S E R'
bb = d.textbbox((0, 0), t, font=f)
d.text(((1024 - (bb[2] - bb[0])) / 2 - bb[0], (256 - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=255)
im.save(os.path.join(HERE, '..', 'T_PaletteF_Erase.png'))
print('ok', W, H)
