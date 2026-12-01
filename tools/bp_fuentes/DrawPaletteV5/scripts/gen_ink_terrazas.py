# gen_ink_terrazas.py — nombres de la paleta "terrazas" que SIGUEN EL ARCO de cada fila (pedido de Beltrán:
# "textos que sigan la dirección de los botones, no todos horizontales"). Letra por letra sobre el arco, la cabeza
# de las letras hacia el centro común (arriba), legibles desde el usuario. Python del sistema (PIL).
# Lámina en planta: x -170..170, y -145..165 mm a 10 px/mm; canal G = tinta (gris azulado). Sin voltear.
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import terrazas_layout as T

FONT = os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\Fonts\Avenir Heavy.ttf')
X0, X1, Y0, Y1, PX = -170.0, 170.0, -145.0, 165.0, 10.0
W, H = int((X1 - X0) * PX), int((Y1 - Y0) * PX)

def to_px(x, y):
    return ((x - X0) * PX, (Y1 - y) * PX)

def arc_text(ch, text, radius, cap_mm, track=0.45):
    size = int(cap_mm * PX / 0.72)
    f = ImageFont.truetype(FONT, size)
    sp = track * cap_mm * PX                          # espaciado entre letras (px)
    ws = [f.getlength(c) for c in text]
    total = sum(ws) + sp * (len(text) - 1)            # px
    total_mm = total / PX
    phi = -total_mm / 2 / radius
    for c, w in zip(text, ws):
        wm = w / PX
        pc = phi + (wm / 2) / radius
        if c != ' ':
            g = Image.new('L', (int(w) + 40, int(size * 1.6)), 0)
            d = ImageDraw.Draw(g)
            bb = d.textbbox((0, 0), c, font=f)
            g = Image.new('L', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), 0)
            ImageDraw.Draw(g).text((20 - bb[0], 20 - bb[1]), c, font=f, fill=255)
            g = g.rotate(math.degrees(pc), resample=Image.BICUBIC, expand=True)
            x, y = T.arc_pt(radius, pc)
            px, py = to_px(x, y)
            ch.paste(255, (int(px - g.width / 2), int(py - g.height / 2)), g)
        phi += (wm + sp / PX) / radius

G = Image.new('L', (W, H), 0)
for row, name in zip(T.ROWS, ('COLORS', 'BRUSHES')):
    arc_text(G, name, row['radius'] + T.LABEL_OFF, 5.0)
arc_text(G, 'BRUSH SCALE', T.TRACK['radius'] + T.TRACK['w1'] + 5.5, 4.2)
# punto chico y punto grande en las puntas del canal (tamaño de pincel)
d = ImageDraw.Draw(G)
a = T.TRACK['half_arc'] / T.TRACK['radius']
for sgn, dia in ((-1, 3.0), (1, 10.0)):
    x, y = T.arc_pt(T.TRACK['radius'], sgn * (a + (9.0 + dia / 2) / T.TRACK['radius']))
    px, py = to_px(x, y); rr = dia / 2 * PX
    d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=255)
Image.merge('RGB', (Image.new('L', (W, H), 0), G, Image.new('L', (W, H), 0))).save(os.path.join(HERE, '..', 'T_PaletteTerr_Ink.png'))
print('ok', W, H)
