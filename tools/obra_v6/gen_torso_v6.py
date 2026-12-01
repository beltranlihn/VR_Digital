"""gen_torso_v6.py - la figura del torso del panel de instrucciones de Soul Charger V6 (P3, 2026-11-21).

  python tools/obra_v6/gen_torso_v6.py

T_V6Instr_Torso.png: 1024 x 1024, RGBA, fondo transparente; torso de frente en linea blanca fina (cuello, hombros, costados y
el arco de las costillas), sin rostro ni detalle. Curvas de Bezier cubicas dibujadas a 4x y reducidas (antialias).
La figura esta de frente, mirando al usuario: el lado izquierdo del cuerpo queda a la DERECHA de la imagen.

Salidas en tools/obra_v6/out/: T_V6Instr_Torso.png y torso_anclas_v6.json con las dos anclas (maquetas 3 y 4 del panel, §1.6):
  abdomen  = bajo las costillas, en el centro (el sensor se apoya ahi en Entering);
  corazon  = el pecho, a la izquierda del cuerpo (derecha de la imagen) (Recognizing).
Cada ancla va en pixeles, en UV (0..1, origen arriba a la izquierda, como las UV de Unreal) y en cm relativos al centro del
plano si el plano mide 'plano_cm' de lado (perilla: el BP puede escalar los cm con su propio tamano de plano).
"""
import json, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
N = 1024
SS = 4            # supermuestreo
LINE = 3.2        # grosor de la linea en px finales
PLANO_CM = 40.0   # lado del plano de referencia para las anclas en cm (el panel mide 137 x 75; la maqueta, ~60 % del alto)


def bez(p0, p1, p2, p3, n=64):
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        u = 1 - t
        x = u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0]
        y = u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]
        pts.append((x, y))
    return pts


# Media figura (lado izquierdo de la imagen); el otro lado es su espejo. Cada entrada: puntos de control de una cubica.
HALF = [
    # cuello
    [(462, 96), (460, 130), (458, 150), (456, 176)],
    # hombro: de la base del cuello al redondeo del hombro
    [(456, 176), (400, 196), (318, 200), (272, 236)],
    [(272, 236), (240, 262), (232, 300), (236, 340)],
    # costado: axila -> costillas -> cintura -> cadera
    [(300, 330), (292, 400), (296, 470), (318, 540)],
    [(318, 540), (336, 600), (340, 650), (330, 720)],
    [(330, 720), (320, 790), (308, 850), (312, 930)],
    # arco de las costillas (del esternon hacia afuera y abajo)
    [(512, 418), (476, 440), (430, 500), (392, 566)],
]


def main():
    big = Image.new('RGBA', (N * SS, N * SS), (255, 255, 255, 0))
    d = ImageDraw.Draw(big)
    w = int(round(LINE * SS))
    for seg in HALF:
        for side in (seg, [(N - x, y) for (x, y) in seg]):
            pts = [(x * SS, y * SS) for (x, y) in bez(*side)]
            d.line(pts, fill=(255, 255, 255, 255), width=w, joint='curve')
            r = w / 2.0
            for (x, y) in (pts[0], pts[-1]):  # puntas redondas
                d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255))
    im = big.resize((N, N), Image.LANCZOS)
    # Unreal: el color tiene que ser blanco tambien donde alfa es 0 (sin halo oscuro al filtrar): se fuerza RGB = 255.
    r, g, b, a = im.split()
    white = Image.new('L', (N, N), 255)
    im = Image.merge('RGBA', (white, white, white, a))
    os.makedirs(OUT, exist_ok=True)
    im.save(os.path.join(OUT, 'T_V6Instr_Torso.png'))

    def anchor(px, py, nota):
        return {'px': [px, py], 'uv': [round(px / float(N), 4), round(py / float(N), 4)],
                'cm_desde_centro': {'derecha': round((px / float(N) - 0.5) * PLANO_CM, 2),
                                    'arriba': round((0.5 - py / float(N)) * PLANO_CM, 2)},
                'nota': nota}

    anclas = {
        'imagen': 'T_V6Instr_Torso.png', 'lado': N, 'plano_cm': PLANO_CM,
        'orientacion': 'figura de frente, mirando al usuario: el lado izquierdo del cuerpo queda a la derecha de la imagen',
        'abdomen': anchor(512, 612, 'bajo el arco de las costillas, en el centro (Entering: Rest your sensor on your belly)'),
        'corazon': anchor(572, 352, 'pecho, a la izquierda del cuerpo = derecha de la imagen (Recognizing)'),
        'corazon_espejo': anchor(452, 352, 'la misma ancla vista en espejo (si la maqueta se lee como reflejo del usuario)'),
    }
    json.dump(anclas, open(os.path.join(OUT, 'torso_anclas_v6.json'), 'w', encoding='utf-8'), indent=1,
              ensure_ascii=False)
    print('T_V6Instr_Torso.png + torso_anclas_v6.json en', OUT)


if __name__ == '__main__':
    main()
