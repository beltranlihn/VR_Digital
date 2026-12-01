# terrazas_layout.py — layout de la paleta "terrazas" (Python puro; lo usan Blender y el script de tinta con PIL).
# Criterio de Beltrán (2026-11-22): manda el USO. Colores y pinceles = lo que más se toca → grandes y al frente.
# Sin visor. Todo en arcos CONCÉNTRICOS (un centro común arriba del plato), anidados como estratos:
#   terraza 1 (la más cercana): 4 colores · terraza 2 (un escalón arriba): 4 pinceles · canal en arco: tamaño · punta: borrador
import math

SX, R0, K3 = 1.10, 150.0, 0.075           # plato en triángulo suave (punta arriba, lado ancho hacia el usuario)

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

C = (0.0, 170.0)                          # centro común de los arcos (arriba del plato)

def arc_pt(radius, phi):
    """phi en radianes: 0 = abajo del centro; positivo = hacia la derecha."""
    return C[0] + radius * math.sin(phi), C[1] - radius * math.cos(phi)

CUSH_R = 26.0                             # cojines de colores y pinceles: Ø 52
ROWS = [  # terrazas: radio del arco, paso entre cojines (mm de arco), alto del escalón, rol
    dict(role='color', radius=258.0, pitch=62.0, H=3.5),
    dict(role='brush', radius=178.0, pitch=62.0, H=6.5),
]
BAND_HW = CUSH_R + 13.0                   # medio ancho de la terraza (margen para el nombre)
LABEL_OFF = 30.5                          # el nombre va sobre la terraza, del lado del centro, a esta distancia del eje
TRACK = dict(radius=118.0, half_arc=70.0, w0=3.5, w1=10.5, depth=3.6, knob=0.55, knob_r=13.0)
ERASE = dict(x=0.0, y=112.0, r=18.0)

def layout():
    items = []
    for row in ROWS:
        for k in range(4):
            phi = (k - 1.5) * row['pitch'] / row['radius']
            x, y = arc_pt(row['radius'], phi)
            items.append(dict(role=row['role'], idx=k, x=x, y=y, r=CUSH_R, phi=phi, row=row))
    items.append(dict(role='erase', idx=0, x=ERASE['x'], y=ERASE['y'], r=ERASE['r'], phi=0.0, row=None))
    return items

def band_extent(row):
    """Ángulo de punta a punta de cada terraza (con su remate redondo)."""
    return 1.5 * row['pitch'] / row['radius'] + (BAND_HW - 4.0) / row['radius']

def track_points(n=200):
    a = TRACK['half_arc'] / TRACK['radius']
    return [arc_pt(TRACK['radius'], -a + 2 * a * k / (n - 1)) for k in range(n)]
