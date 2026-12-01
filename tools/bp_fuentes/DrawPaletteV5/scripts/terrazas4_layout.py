# terrazas4_layout.py — v4 (2026-11-22): TODO desde un mismo trazado con offsets CONSTANTES (pedido de Beltrán:
# esquinas que se pisan, diagonales encontradas, márgenes de curvatura que no acompañan). La terraza es una banda en
# arco con puntas redondas; divisorias rectas la parten en 4 celdas; cada botón = su celda encogida una distancia fija
# y redondeada. Separaciones paralelas, hendidura pareja, margen igual en todo el contorno (también en las puntas).
# Base v3: (2026-11-22): + pendiente hacia atrás (cuña ergonómica), botones con
# su diagonal (lados radiales, puntas redondeadas como la terraza), textos todos del mismo tamaño.
# Base v2: Beltrán: pinceles ABAJO (la terraza grande, más ancha
# porque la paleta se agranda hacia abajo), colores arriba; botones que acompañan la figura (no círculos); textos
# curvos con su propio espacio. Python puro: lo usan Blender y el script de tinta (PIL).
import math

SX, R0, K3 = 1.10, 156.0, 0.075

def _shape(t):
    r = R0 * (1 + K3 * math.cos(3 * (t - math.pi / 2)))
    return SX * r * math.cos(t), r * math.sin(t)

_N = 7200
_tab = sorted((math.atan2(y, x) % (2 * math.pi), math.hypot(x, y)) for x, y in (_shape(2 * math.pi * i / _N) for i in range(_N)))
_ang = [a for a, _ in _tab]
_rad = [r for _, r in _tab]

def R(theta):
    t = theta % (2 * math.pi)
    lo, hi = 0, len(_ang) - 1
    if t <= _ang[0] or t >= _ang[-1]:
        a0, r0, a1, r1 = _ang[-1] - 2 * math.pi, _rad[-1], _ang[0], _rad[0]
        if t >= _ang[-1]:
            t -= 2 * math.pi
        return r0 + (r1 - r0) * (t - a0) / (a1 - a0)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _ang[mid] <= t:
            lo = mid
        else:
            hi = mid
    return _rad[lo] + (_rad[hi] - _rad[lo]) * (t - _ang[lo]) / (_ang[hi] - _ang[lo])

C = (0.0, 178.0)

def arc_pt(radius, phi):
    return C[0] + radius * math.sin(phi), C[1] - radius * math.cos(phi)

# filas de botones-segmento: radio del centro de los botones, medio alto radial, medio ancho en arco, separación,
# radio de las esquinas, escalón de la terraza
ROWS = [  # Rp radio del eje · hr medio alto · w ancho de celda medido en el eje · H escalón · rc esquina del botón
    dict(role='color', Rp=176.0, hr=21.0, w=56.0, H=3.5, rc=8.0),
    dict(role='brush', Rp=260.0, hr=24.0, w=66.0, H=6.5, rc=9.0),
]
GAP_HALF = 3.5                    # medio ancho de la separación entre botones (separación pareja de 7 mm)
TERR_M = 6.0                      # margen constante de la terraza alrededor de los botones
LABEL_GAP = 8.0                   # el nombre va sobre el plato, a esta distancia del borde de su terraza

def row_geom(row):
    d = row['w'] / row['Rp']                          # ángulo entre divisorias
    psi = d + (row['w'] - row['hr']) / row['Rp']      # punta del eje (después viene el remate redondo de radio hr)
    return d, psi

BAND_PAD = 7.0                    # margen de la terraza a los costados de los botones
BAND_BACK = 5.0                   # margen de atrás (hacia el centro común)
BAND_FRONT = 15.0                 # margen de adelante: ahí va el NOMBRE (pie, nunca tapado por los botones)
SOCK_GAP = 1.3                    # hendidura de luz alrededor de cada botón
TRACK = dict(radius=118.0, half_arc=70.0, w0=3.5, w1=10.5, depth=3.6, knob=0.55, knob_r=13.0)
ERASE = dict(x=0.0, y=122.0, r=17.0)
# pendiente hacia atrás: la cara de arriba sube con y (adelante fino, atrás alto). Ergonomía: al estirar la mano
# hacia un grupo de atrás no se rozan los de adelante.
RAMP = dict(y0=-130.0, y1=150.0, H=34.0, p=1.0)

def ramp(y):
    t = min(1.0, max(0.0, (y - RAMP['y0']) / (RAMP['y1'] - RAMP['y0'])))
    return RAMP['H'] * t ** RAMP['p']

def ramp_slope(y):
    h = 0.5
    return (ramp(y + h) - ramp(y - h)) / (2 * h)

LABEL_CAP = 5.0                   # TODOS los nombres del mismo tamaño
LABELS = [('ERASER', C[1] - (ERASE['y'] - ERASE['r'] - 12.0), LABEL_CAP),
          ('BRUSH SCALE', TRACK['radius'] + TRACK['w1'] + 7.0, LABEL_CAP),
          ('COLORS', ROWS[0]['Rp'] + ROWS[0]['hr'] + TERR_M + LABEL_GAP, LABEL_CAP),
          ('BRUSHES', ROWS[1]['Rp'] + ROWS[1]['hr'] + TERR_M + LABEL_GAP, LABEL_CAP)]

def pads():
    out = []
    for row in ROWS:
        d, psi = row_geom(row)
        divs = [-d, 0.0, d]
        for k in range(4):
            phi = (k - 1.5) * d
            x, y = arc_pt(row['Rp'], phi)
            left = divs[k - 1] if k > 0 else None
            right = divs[k] if k < 3 else None
            out.append(dict(role=row['role'], idx=k, phi=phi, x=x, y=y, row=row, left=left, right=right))
    return out

def pad_sdf(rC, phiC, pad):
    """Distancia firmada (mm) al botón-segmento: caja redondeada en coordenadas (arco, radio). Vale para escalares
    o para arreglos de numpy (se pasa el módulo)."""
    row = pad['row']
    dr = rC - row['Rp']
    da = (phiC - pad['phi']) * rC
    return dr, da


