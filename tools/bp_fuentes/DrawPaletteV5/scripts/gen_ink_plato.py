# gen_ink_plato.py — lámina de tinta del "plato esculpido" (Python del sistema, PIL).
# Ventana en planta x -160..160, y -145..155 mm a 10 px/mm. Canal R = tinta BLANCA (íconos, texto del borrador),
# canal G = tinta GRIS (puntos de tamaño, nombres de los grupos). Sin voltear (Blender: fila de arriba = V 1).
import os, sys, math
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plato_layout as L

FONT = os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\Fonts\Avenir Book.ttf')
ICONS = os.path.normpath(os.path.join(HERE, '..', '..', 'DrawPalette'))
X0, X1, Y0, Y1, PX = -160.0, 160.0, -145.0, 155.0, 10.0
W, H = int((X1 - X0) * PX), int((Y1 - Y0) * PX)
BRUSH_ICONS = ['TaperedMarker', 'OilPaint', 'Light', 'WetPaint']

def to_px(x, y):
    return ((x - X0) * PX, (Y1 - y) * PX)

def paste(ch, im, x, y):
    px, py = to_px(x, y)
    ch.paste(255, (int(px - im.width / 2), int(py - im.height / 2)), im)

def text_img(t, cap_mm):
    size = int(cap_mm * PX / 0.70)
    f = ImageFont.truetype(FONT, size)
    t = '   '.join(' '.join(w) for w in t.split(' '))
    d = ImageDraw.Draw(Image.new('L', (10, 10)))
    bb = d.textbbox((0, 0), t, font=f)
    im = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20), 0)
    ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), t, font=f, fill=255)
    return im

def readable(deg):
    deg = (deg + 180) % 360 - 180
    if deg > 90:
        deg -= 180
    if deg <= -90:
        deg += 180
    return deg

R = Image.new('L', (W, H), 0)
G = Image.new('L', (W, H), 0)
items = L.layout()
for it in items:
    if it['role'] == 'size':
        pass
SEL_BRUSH = 1
v0 = L.VIEW
ic = Image.open(os.path.join(ICONS, f"icon_{BRUSH_ICONS[SEL_BRUSH]}.png")).convert('L')
sz = int(30 * PX)
ic = ic.resize((sz, sz), Image.LANCZOS).rotate(45, resample=Image.BICUBIC, expand=False)
paste(R, ic, v0['cx'], v0['cy'] - 1.0)

# nombres de grupo: al final de cada fila (hacia la esquina libre), siguiendo el lado
def label_at(text, inset, theta_mid, off, cap):
    (x, y), (x2, y2) = L.along(inset, theta_mid, [off, off + 4.0])
    ang = readable(math.degrees(math.atan2(y2 - y, x2 - x)))
    im = text_img(text, cap).rotate(ang, resample=Image.BICUBIC, expand=True)
    paste(G, im, x, y)

# nombres horizontales, en el hueco libre dentro de cada arco y sobre el slider
paste(G, text_img('COLORS', 3.8), -64.0, 24.0)
paste(G, text_img('BRUSHES', 3.8), 64.0, 24.0)
tp = L.track_points(60)
paste(G, text_img('BRUSH SCALE', 3.5), 0.0, min(y for _, y in tp) + 20.0)
d = ImageDraw.Draw(G)
for off, dia in ((L.TRACK['off0'] - 12.0, 3.0), (L.TRACK['off1'] + 15.0, 10.0)):
    (x, y), = L.along(L.TRACK['inset'], 270.0, [off])
    px, py = to_px(x, y); rr = dia / 2 * PX
    d.ellipse([px - rr, py - rr, px + rr, py + rr], fill=255)
Image.merge('RGB', (R, G, Image.new('L', (W, H), 0))).save(os.path.join(HERE, '..', 'T_PalettePlato_Ink.png'))
print('ok', W, H, [(it['role'], it['idx'], round(it['x'], 1), round(it['y'], 1)) for it in items])
