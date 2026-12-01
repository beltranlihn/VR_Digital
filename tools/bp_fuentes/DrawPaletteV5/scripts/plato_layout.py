# plato_layout.py — layout de la paleta "plato esculpido" (Python puro: lo usan Blender y el script de textos con PIL).
# Plato en triángulo suave (punta arriba, lado plano abajo). Cada grupo sigue un lado; el visor es un cuenco descentrado.
import math

SX, R0, K3 = 1.10, 140.0, 0.075          # ancho relativo, radio medio, cuánto de triángulo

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

def inset_curve(inset, n=1440):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = R(t) - inset
        pts.append((r * math.cos(t), r * math.sin(t), t))
    s = [0.0]
    for i in range(1, n):
        s.append(s[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    return pts, s

def along(inset, theta_mid_deg, offsets):
    """Puntos sobre la curva a 'inset' mm del canto, a distancias (mm, por arco) del punto medio del lado."""
    pts, s = inset_curve(inset)
    tm = math.radians(theta_mid_deg) % (2 * math.pi)
    i0 = min(range(len(pts)), key=lambda i: abs(((pts[i][2] - tm + math.pi) % (2 * math.pi)) - math.pi))
    L = s[-1]
    out = []
    for off in offsets:
        target = (s[i0] + off) % L
        j = min(range(len(s)), key=lambda i: abs(s[i] - target))
        out.append((pts[j][0], pts[j][1]))
    return out

VIEW = dict(cx=0.0, cy=-6.0, hx=34.0, hy=26.0, depth=6.0, lip=2.5, lipdir=90.0)
DISC_R = 22.0
SIZE_R = [10.0, 13.0, 16.5, 20.0]
SIZE_DOT = [3.0, 5.5, 8.0, 10.5]

def layout():
    items = []
    # colores: lado izquierdo (θ medio 150°), de arriba hacia abajo
    for k, (x, y) in enumerate(along(38.0, 150.0, [-67.0, -14.0, 39.0, 91.0])):
        items.append(dict(role='color', idx=k, x=x, y=y, r=DISC_R))
    # pinceles: lado derecho (θ medio 30°), de arriba hacia abajo
    for k, (x, y) in enumerate(along(38.0, 30.0, [67.0, 14.0, -39.0, -91.0])):
        items.append(dict(role='brush', idx=k, x=x, y=y, r=DISC_R))
    # borrador: en la punta de arriba
    (x, y), = along(27.0, 90.0, [0.0])
    items.append(dict(role='erase', idx=0, x=x, y=y, r=17.0))
    return items

TRACK = dict(inset=30.0, off0=-72.0, off1=72.0, w0=3.5, w1=10.5, depth=3.6, knob=0.55, knob_r=13.5)

def track_points(n=200):
    t = TRACK
    offs = [t['off0'] + (t['off1'] - t['off0']) * k / (n - 1) for k in range(n)]
    return along(t['inset'], 270.0, offs)

GROUP_LABELS = [('COLORS', 'color'), ('BRUSHES', 'brush'), ('BRUSH SCALE', 'size'), ('ERASER', 'erase')]
