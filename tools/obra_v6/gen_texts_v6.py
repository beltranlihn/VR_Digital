"""gen_texts_v6.py - los textos del panel de instrucciones de Soul Charger V6 en un atlas (P3, 2026-11-21).

  python tools/obra_v6/gen_texts_v6.py

Copia de tools/innercanvas/gen_texts_ic.py, con la misma fuente (Avenir Book) y el mismo estilo:
T_V6Texts.png (2048 x 2048, gris de 8 bits: canal R = letra blanca, fondo negro). Cada texto va en su celda (alto de la
celda = 1,45 x el cuerpo de la letra). Lo usa M_V6Text_SC (copia de M_ICText_IC: Rect = u0, v0, us; VS = alto de la celda en UV).

Salidas, en tools/obra_v6/out/:
  - T_V6Texts.png
  - texts_rects_v6.json   {clave: [u0, v0, us, vs, aspecto]}, el formato de texts_rects.json de Inner Canvas
                          (aspecto = ancho / alto de la celda en pixeles: el plano va con ese aspecto). Incluye 'dot' y 'white'.
  - T_V6TextsRes.png + texts_rects_v6_res.json + texts_meta_v6_res.json: respaldo con los textos de resultados (GUION §11),
                          que el plan (T27) hornea en el Canvas del panel de resultados; solo se importa si ese Canvas no queda.
  - texts_meta_v6.json    {clave: {grupo, texto, px, cm, plano_alto_cm, plano_ancho_cm}}: el alto del plano en el mundo
                          para que la letra mida lo que pide el plan (§1.6): titulos 6 cm, lineas 4,4 cm, etiquetas 4 cm,
                          pistas 3,6 cm. plano_alto_cm = cm x 1,45 (la celda es 1,45 veces el cuerpo).

Si una linea no entra en el ancho del atlas, se achica su cuerpo en pixeles (no su tamano en el mundo) y se avisa.
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
FONT = os.path.expanduser(r'~\AppData\Local\Microsoft\Windows\Fonts\Avenir Book.ttf')
N = 2048
PAD = 24
GAP = 8
CELL = 1.45

# grupo: (cuerpo en px del atlas, tamano de la letra en el mundo en cm)
GROUPS = {
    'title': (104, 6.0),
    'line': (76, 4.4),
    'label': (88, 4.0),
    'hint': (76, 3.6),
    'final': (88, 4.4),
    'res': (72, 2.6),
}

# (clave, grupo, texto). Los de P3 tal cual; los 'res_' son agregados (ver la nota del final).
TEXTS = [
    # Titulos
    ('t_hand', 'title', 'CHOOSE YOUR HAND'),
    ('t_soul', 'title', 'CHOOSE YOUR SOUL'),
    ('t_entering', 'title', 'ENTERING'),
    ('t_recognizing', 'title', 'RECOGNIZING'),
    ('t_loving', 'title', 'LOVING'),
    ('t_attracting', 'title', 'ATTRACTING'),
    ('t_surrounding', 'title', 'SURROUNDING'),
    # Lineas (una por paso)
    ('l_hand', 'line', 'Touch the light with the hand you want to use'),
    ('l_soul', 'line', 'Point at a soul and pull the trigger'),
    ('l_belly', 'line', 'Rest your sensor on your belly'),
    ('l_breathe', 'line', 'Breathe slowly. The circle follows you'),
    ('l_heart', 'line', 'Place your sensor on your heart'),
    ('l_look', 'line', 'Look at the light and stay with it'),
    ('l_drift', 'line', 'If you drift away, just come back'),
    ('l_strike', 'line', 'Strike a note with the tip of your controller'),
    ('l_palette', 'line', 'This is your palette and your brush'),
    ('l_choose', 'line', 'Touch the palette to choose'),
    ('l_draw', 'line', 'Hold the trigger and draw'),
    # Etiquetas
    ('e_point', 'label', 'Point'),
    ('e_trigger', 'label', 'Pull the trigger'),
    ('e_color', 'label', 'Color'),
    ('e_brush', 'label', 'Brush'),
    ('e_size', 'label', 'Size'),
    ('e_undo', 'label', 'Undo'),
    ('e_redo', 'label', 'Redo'),
    # Pistas
    ('h_bell', 'hint', 'Touch the bell and hold'),
    ('h_closer', 'hint', 'Point to look closer'),
    # Final
    ('f_headset', 'final', 'You can take off your headset now.'),
    # Agregados (GUION-V6 §11): titulo y franja de texto al apuntar en resultados. El plan (T27) los hornea en el Canvas del
    # panel de resultados; aqui quedan como respaldo por si ese Canvas no queda (mismo texto exacto del guion), en un atlas
    # aparte (T_V6TextsRes.png + texts_rects_v6_res.json) para no bajar la resolucion del atlas del panel.
    ('res_journey', 'title', 'YOUR JOURNEY'),
    ('res_breath_t', 'res', 'YOUR BREATH'),
    ('res_breath_f', 'res', 'One circle for each cycle you breathed with the place.'),
    ('res_heart_t', 'res', 'YOUR HEART'),
    ('res_heart_f', 'res', 'Every beat you felt with your hand on your chest.'),
    ('res_focus_t', 'res', 'YOUR FOCUS'),
    ('res_focus_f', 'res', 'The time your attention rested, and the light it gathered.'),
    ('res_melody_t', 'res', 'YOUR MELODY'),
    ('res_melody_f', 'res', 'The notes you played. Pull the trigger to hear them again.'),
    ('res_soul_t', 'res', 'YOUR SOUL'),
    ('res_soul_f', 'res', 'Charged by your breath, heart, focus, sound and movement.'),
    ('res_drawing_t', 'res', 'YOUR DRAWING'),
    ('res_drawing_f', 'res', 'What you carried inside, given a shape.'),
]


def fit_size(d, txt, size):
    """Achica el cuerpo en px hasta que la celda entre en el ancho del atlas."""
    while size > 24:
        f = ImageFont.truetype(FONT, size)
        if int(d.textlength(txt, font=f)) + 2 * PAD <= N:
            return size, f
        size -= 2
    raise SystemExit('el texto no entra ni a 24 px: %r' % txt)


def build(texts, png_name, rects_name, meta_name):
    im = Image.new('L', (N, N), 0)
    d = ImageDraw.Draw(im)
    rects, meta = {}, {}
    keys = set()
    items = []
    for key, group, txt in texts:
        assert key not in keys, 'clave repetida: ' + key
        keys.add(key)
        size0, cm = GROUPS[group]
        size, f = fit_size(d, txt, size0)
        if size != size0:
            print('aviso: %s achicado de %d a %d px para entrar en %d' % (key, size0, size, N))
        h = int(round(size * CELL))
        w = int(d.textlength(txt, font=f)) + 2 * PAD
        items.append((key, group, txt, size, cm, f, w, h))
    # Empaquetado por estantes (el de Inner Canvas iba en orden y aqui no entra): de mas alto a mas bajo y de mas ancho a mas
    # angosto, cada celda en el primer estante donde quepa. Al final, un estante para 'dot' (128 px) y 'white'.
    rows = []  # [y, alto, x_libre]
    ytop = 0
    c = 128
    for key, group, txt, size, cm, f, w, h in sorted(items, key=lambda it: (-it[7], -it[6])):
        row = next((r for r in rows if r[1] >= h and r[2] + w <= N), None)
        if row is None:
            if ytop + h > N:
                raise SystemExit('el atlas %s se llena: falta lugar para %s' % (png_name, key))
            row = [ytop, h, 0]
            rows.append(row)
            ytop += h + GAP
        x, y = row[2], row[0]
        row[2] += w + GAP
        asc, desc = f.getmetrics()
        top = y + (h - (asc + desc)) // 2
        d.text((x + PAD, top), txt, fill=255, font=f)
        rects[key] = [round(x / N, 6), round(y / N, 6), round(w / N, 6), round(h / N, 6), round(w / float(h), 5)]
        alto = round(cm * CELL, 3)
        meta[key] = {'grupo': group, 'texto': txt, 'px': size, 'cm': cm,
                     'plano_alto_cm': alto, 'plano_ancho_cm': round(alto * w / float(h), 2),
                     'px_rect': [x, y, w, h]}
    # punto (circulo lleno, suave) y bloque blanco para las lineas (igual que Inner Canvas), en el hueco de un estante
    # de al menos 128 px de alto si lo hay; si no, en un estante nuevo.
    need = c + 16 + 64
    row = next((r for r in rows if r[1] >= c and r[2] + need <= N), None)
    if row is None:
        if ytop + c > N:
            raise SystemExit('el atlas %s se llena: falta lugar para dot/white' % png_name)
        row = [ytop, c, 0]
        rows.append(row)
        ytop += c + GAP
    x0, y = row[2], row[0]
    row[2] += need + GAP
    big = Image.new('L', (c * 4, c * 4), 0)
    ImageDraw.Draw(big).ellipse((16, 16, c * 4 - 16, c * 4 - 16), fill=255)
    im.paste(big.resize((c, c), Image.LANCZOS), (x0, y))
    rects['dot'] = [round(x0 / N, 6), round(y / N, 6), round(c / N, 6), round(c / N, 6), 1.0]
    meta['dot'] = {'grupo': 'util', 'texto': '(circulo)', 'px_rect': [x0, y, c, c]}
    wx = x0 + c + 16
    d.rectangle((wx, y, wx + 63, y + 63), fill=255)
    rects['white'] = [round((wx + 16) / N, 6), round((y + 16) / N, 6), round(32 / N, 6), round(32 / N, 6), 1.0]
    meta['white'] = {'grupo': 'util', 'texto': '(bloque)', 'px_rect': [wx + 16, y + 16, 32, 32]}
    print('%s: alto usado %d px de %d, %d claves con rectangulo' % (png_name, ytop - GAP, N, len(rects)))
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, png_name))
    json.dump(rects, open(os.path.join(OUT, rects_name), 'w', encoding='utf-8'), indent=1)
    json.dump(meta, open(os.path.join(OUT, meta_name), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def main():
    if not os.path.isfile(FONT):
        raise SystemExit('falta la fuente: ' + FONT)
    main_texts = [t for t in TEXTS if not t[0].startswith('res_')]
    res_texts = [t for t in TEXTS if t[0].startswith('res_')]
    build(main_texts, 'T_V6Texts.png', 'texts_rects_v6.json', 'texts_meta_v6.json')
    # Los de resultados no entran en el mismo 2048^2 con buena resolucion: van a un atlas aparte, de respaldo.
    build(res_texts, 'T_V6TextsRes.png', 'texts_rects_v6_res.json', 'texts_meta_v6_res.json')


if __name__ == '__main__':
    main()
