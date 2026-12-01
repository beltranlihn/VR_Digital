# terrazas2_layout.py — paleta "terrazas" v2 (2026-11-22). Beltrán: pinceles ABAJO (la terraza grande, más ancha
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
ROWS = [
    dict(role='color', Rp=176.0, hr=21.0, ha=27.0, gap=5.5, corner=11.0, H=3.5),
    dict(role='brush', Rp=260.0, hr=24.0, ha=31.5, gap=6.0, corner=12.0, H=6.5),
]
BAND_PAD = 7.0                    # margen de la terraza a los costados de los botones
BAND_BACK = 5.0                   # margen de atrás (hacia el centro común)
BAND_FRONT = 15.0                 # margen de adelante: ahí va el NOMBRE (pie, nunca tapado por los botones)
SOCK_GAP = 1.3                    # hendidura de luz alrededor de cada botón
TRACK = dict(radius=118.0, half_arc=70.0, w0=3.5, w1=10.5, depth=3.6, knob=0.55, knob_r=13.0)
ERASE = dict(x=0.0, y=122.0, r=17.0)
# nombres curvos como PIE de cada grupo, en el margen delantero de su terraza (radio del centro del texto)
LABELS = [('BRUSH SCALE', TRACK['radius'] + TRACK['w1'] + 6.5, 4.4),
          ('COLORS', 176.0 + 21.0 + 8.0, 5.2),
          ('BRUSHES', 260.0 + 24.0 + 8.0, 5.2)]

def pads():
    out = []
    for row in ROWS:
        pitch = 2 * row['ha'] + row['gap']
        for k in range(4):
            phi = (k - 1.5) * pitch / row['Rp']
            x, y = arc_pt(row['Rp'], phi)
            out.append(dict(role=row['role'], idx=k, phi=phi, x=x, y=y, row=row))
    return out

def pad_sdf(rC, phiC, pad):
    """Distancia firmada (mm) al botón-segmento: caja redondeada en coordenadas (arco, radio). Vale para escalares
    o para arreglos de numpy (se pasa el módulo)."""
    row = pad['row']
    dr = rC - row['Rp']
    da = (phiC - pad['phi']) * rC
    return dr, da

def row_span(row):
    return 4 * 2 * row['ha'] + 3 * row['gap']
