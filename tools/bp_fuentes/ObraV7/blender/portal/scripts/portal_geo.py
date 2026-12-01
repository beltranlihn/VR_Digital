# portal_geo.py — geometría del portal V7 (familia "piedra en capas"). Python + numpy; lo usan gen_portal.py y export_portal.py.
# Ejes (Blender, metros): el aro está en el plano XZ, centro de la abertura en el origen; la CARA mira a -Y (hacia el usuario).
# Dos estratos a lo largo del eje: FRENTE (cara y canto blancos) y ESPALDA (celeste pálido, retirada = línea de sombra),
# separados por una junta oscura inclinada (plano d = J0 + tilt·z). Cada estrato está partido en 3 piezas rígidas con
# cortes de ancho constante; los cortes del frente y de la espalda no coinciden (como piedras trabadas).
import math
import numpy as np

ZONES = dict(cara=0, junta=1, espalda=2, losa=3)          # UV2.x en la exportación
COL = dict(cara='#F4F2EE', junta='#4A4744', espalda='#B9CBE6', losa='#E4E0D9')

VARIANTS = {
    # A · aro: sección pareja
    'A': dict(Ri=0.84, Ro=1.10, RoF=None, dF=-0.075, dome=0.012, J0=0.0, tilt=0.022, g=0.007, e=0.014, dB=0.072,
              fr=0.034, fb=0.022, cutsF=[18, 141, 262], cutsB=[78, 203, 322], gap=0.005, ecc=0.0, thick=0.0, thick_at=-40),
    # B · terrazas: la banda de adelante es angosta; la de atrás asoma como un escalón
    'B': dict(Ri=0.84, Ro=1.13, RoF=0.99, dF=-0.085, dome=0.008, J0=-0.005, tilt=0.018, g=0.007, e=0.014, dB=0.068,
              fr=0.030, fb=0.022, cutsF=[18, 141, 262], cutsB=[78, 203, 322], gap=0.005, ecc=0.0, thick=0.0, thick_at=-40),
    # C · guijarro: la abertura es un círculo, el contorno crece hacia abajo a la derecha (la espiral de la base del Hall2)
    # B1 / B2 · terrazas con hondura: banda blanca angosta adelante, banda celeste ancha atrás, túnel de 26 cm;
    # B2 además engorda la banda de atrás hacia abajo a la derecha (asimetría de guijarro, como la base del Hall2)
    'B1': dict(Ri=0.82, Ro=1.12, RoF=0.97, dF=-0.16, dome=0.006, J0=-0.02, tilt=0.03, g=0.008, e=0.016, dB=0.10,
               fr=0.034, fb=0.026, cutsF=[18, 141, 262], cutsB=[78, 203, 322], gap=0.005, ecc=0.0, thick=0.0, thick_at=-40,
               backzone='espalda', jw=0.010),
    'B2': dict(Ri=0.82, Ro=1.08, RoF=0.97, dF=-0.16, dome=0.006, J0=-0.02, tilt=0.03, g=0.008, e=0.016, dB=0.10,
               fr=0.034, fb=0.026, cutsF=[18, 141, 262], cutsB=[78, 203, 322], gap=0.005, ecc=0.0, thick=0.14, thick_at=-40,
               backzone='espalda', jw=0.010),
    # V7 · el elegido (B2 con cantos más vivos): lo usa export_portal.py
    'V7': dict(Ri=0.82, Ro=1.08, RoF=0.99, dF=-0.16, dome=0.008, J0=-0.02, tilt=0.03, g=0.008, e=0.016, dB=0.10,
               fr=0.017, fb=0.014, cutsF=[18, 141, 262], cutsB=[78, 203, 322], gap=0.005, ecc=0.0, thick=0.14, thick_at=-40,
               backzone='espalda', jw=0.010),
    'C': dict(Ri=0.80, Ro=1.04, RoF=None, dF=-0.080, dome=0.016, J0=0.0, tilt=0.030, g=0.007, e=0.014, dB=0.070,
              fr=0.038, fb=0.024, cutsF=[24, 150, 268], cutsB=[84, 208, 330], gap=0.005, ecc=0.0, thick=0.13, thick_at=-40),
}


def radii(P, th):
    """Radio interior y exterior (de cada estrato) a un ángulo th (rad, 0 = +X, 90° = +Z)."""
    ri = P['Ri'] + 0 * th
    w = 0.5 + 0.5 * np.cos(th - math.radians(P['thick_at']))
    ro = P['Ro'] + P['thick'] * w ** 1.6
    return ri, ro


def profiles(P):
    """Perfiles cerrados (r, d) de cada estrato como lista de tiras. Cada punto: (lado, a, d, kind)
    lado 'i' -> r = Ri + a · lado 'o' -> r = Ro - a · lado 'f' -> r = Ri + a·(Ro-Ri)
    kind: 'F' d absoluto con domo · 'J' d = junta · 'G' d = junta + g · 'A' d absoluto."""
    fr, fb, dF, dB, e = P['fr'], P['fb'], P['dF'], P['dB'], P['e']
    nf = 4
    W = [('i', 0.0, 0.0, 'J')]
    for k in range(nf + 1):
        ph = math.radians(90 * k / nf)
        W.append(('i', fr * (1 - math.cos(ph)), dF + fr - fr * math.sin(ph), 'A'))
    for f in (0.25, 0.5, 0.75):
        W.append(('f', f, dF, 'F'))
    for k in range(nf, -1, -1):
        ph = math.radians(90 * k / nf)
        W.append(('o', fr * (1 - math.cos(ph)), dF + fr - fr * math.sin(ph), 'A'))
    W.append(('o', 0.0, 0.0, 'J'))
    if P.get('backzone'):
        # la cara de atrás del frente: celeste (es la "espalda" de la piedra); solo una franja oscura junto al túnel,
        # que es la que se ve como junta por dentro de la abertura. Nada de superficies negras grandes en el armado.
        ki = e + 0.004
        front = [(W, 'cara', True), ([('o', 0.0, 0.0, 'J'), ('i', ki, 0.0, 'J')], 'espalda', False),
                 ([('i', ki, 0.0, 'J'), ('i', 0.0, 0.0, 'J')], 'junta', False)]
    else:
        K = [('o', 0.0, 0.0, 'J'), ('i', 0.0, 0.0, 'J')]
        front = [(W, 'cara', True), (K, 'junta', False)]
    nb = 3
    C = [('i', e, 0.0, 'G')]
    for k in range(nb + 1):
        ph = math.radians(90 * k / nb)
        C.append(('i', e + fb * (1 - math.cos(ph)), dB - fb + fb * math.sin(ph), 'A'))
    for k in range(nb, -1, -1):
        ph = math.radians(90 * k / nb)
        C.append(('o', e + fb * (1 - math.cos(ph)), dB - fb + fb * math.sin(ph), 'A'))
    C.append(('o', e, 0.0, 'G'))
    back_front_zone = P.get('backzone') or ('losa' if P.get('RoF') else 'junta')
    if P.get('RoF') and P.get('jw'):
        xr = P['RoF'] + P['jw']
        xu = P['RoF'] - 0.010          # la franja oscura entra 1 cm debajo de la banda de adelante
        back = [(C, 'espalda', True), ([('o', e, 0.0, 'G'), ('x', xr, 0.0, 'G')], back_front_zone, False),
                ([('x', xr, 0.0, 'G'), ('x', xu, 0.0, 'G')], 'junta', False),
                ([('x', xu, 0.0, 'G'), ('i', e, 0.0, 'G')], 'espalda', False)]
    else:
        K2 = [('o', e, 0.0, 'G'), ('i', e, 0.0, 'G')]
        back = [(C, 'espalda', True), (K2, back_front_zone, False)]
    return front, back


def eval_pt(P, pt, th, ri, ro):
    side, a, d, kind = pt
    if side == 'i':
        r = ri + a
    elif side == 'o':
        r = ro - a
    elif side == 'x':
        r = a + 0 * ri
    else:
        r = ri + a * (ro - ri)
    z = r * math.sin(th)
    dj = P['J0'] + P['tilt'] * z
    if kind == 'J':
        dd = dj
    elif kind == 'G':
        dd = dj + P['g']
    elif kind == 'F':
        dd = d - P['dome'] * math.sin(math.pi * a)
    else:
        dd = d
    return r, dd


def piece_ranges(cuts):
    c = sorted(cuts)
    return [(c[k], c[(k + 1) % len(c)] + (360 if k == len(c) - 1 else 0)) for k in range(len(c))]


def build_piece(P, layer, a0, a1, ncol_full):
    """Devuelve (verts, faces, face_zone, face_smooth) de una pieza rígida (sólido cerrado)."""
    front, back = profiles(P)
    strips = front if layer == 'F' else back
    lay = dict(P)
    if layer == 'F' and P.get('RoF'):
        pass
    span = math.radians(a1 - a0)
    ncol = max(6, int(round(ncol_full * (a1 - a0) / 360.0)))
    hw = P['gap'] * 0.5
    V, Fc, Z, S = [], [], [], []
    loop_end = {0: [], 1: []}   # puntos del perfil en cada extremo (para las tapas)

    def radii_l(th):
        ri, ro = radii(P, th)
        if layer == 'F' and P.get('RoF'):
            ro = P['RoF'] + 0 * th
        if layer == 'B' and P.get('RoF'):
            pass
        return ri, ro

    for (pts, zone, smooth) in strips:
        base = len(V)
        npt = len(pts)
        for j in range(ncol + 1):
            t = j / ncol
            for k, pt in enumerate(pts):
                # ángulo con corte de ancho constante: el extremo se corre asin(hw / r)
                th_mid = math.radians(a0) + t * span
                ri, ro = radii_l(th_mid)
                r, _ = eval_pt(P, pt, th_mid, ri, ro)
                tha = math.radians(a0) + math.asin(min(0.99, hw / max(r, 1e-3)))
                thb = math.radians(a1) - math.asin(min(0.99, hw / max(r, 1e-3)))
                th = tha + t * (thb - tha)
                ri, ro = radii_l(th)
                r, d = eval_pt(P, pt, th, ri, ro)
                V.append((r * math.cos(th), d, r * math.sin(th)))
        for j in range(ncol):
            for k in range(npt - 1):
                v00 = base + j * npt + k
                v01 = base + j * npt + k + 1
                v10 = base + (j + 1) * npt + k
                v11 = base + (j + 1) * npt + k + 1
                Fc.append((v00, v10, v11, v01)); Z.append(ZONES[zone]); S.append(smooth)
        for e_, j in ((0, 0), (1, ncol)):
            loop_end[e_].extend(V[base + j * npt + k] for k in range(npt))
    # tapas (ngon por extremo; se triangula después)
    for e_ in (0, 1):
        pts = []
        for p in loop_end[e_]:
            if not pts or np.linalg.norm(np.subtract(p, pts[-1])) > 1e-7:
                pts.append(p)
        if np.linalg.norm(np.subtract(pts[0], pts[-1])) < 1e-7:
            pts.pop()
        b = len(V)
        V.extend(pts)
        Fc.append(tuple(range(b, b + len(pts))) if e_ == 1 else tuple(range(b + len(pts) - 1, b - 1, -1)))
        Z.append(ZONES['junta']); S.append(False)
    return V, Fc, Z, S


def build_all(P, ncol_full=128):
    pieces = []
    for layer, cuts in (('B', P['cutsB']), ('F', P['cutsF'])):
        for k, (a0, a1) in enumerate(piece_ranges(cuts)):
            V, F, Z, S = build_piece(P, layer, a0, a1, ncol_full)
            pieces.append(dict(name=f"{'Frente' if layer == 'F' else 'Espalda'}{k + 1}", layer=layer, a0=a0, a1=a1,
                               V=V, F=F, Z=Z, S=S))
    return pieces


def membrane(P, nt=80, rings=(0.0, 0.25, 0.5, 0.72, 0.88, 1.0), tuck=0.006):
    """Disco de luz dentro de la abertura, en el plano de la junta (d = J0 - 0.02). UV: (x,z) normalizado; rho 0..1."""
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    ri, _ = radii(P, th)
    d = P['J0'] - 0.02
    V, F, RHO, UV = [(0.0, d, 0.0)], [], [0.0], [(0.5, 0.5)]
    R0 = float(np.max(ri)) + tuck
    for rho in rings[1:]:
        for j in range(nt):
            r = rho * (ri[j] + tuck)
            x, z = r * math.cos(th[j]), r * math.sin(th[j])
            V.append((x, d, z)); RHO.append(rho); UV.append((0.5 + 0.5 * x / R0, 0.5 + 0.5 * z / R0))
    for j in range(nt):
        F.append((0, 1 + (j + 1) % nt, 1 + j))
    for i in range(len(rings) - 2):
        b0, b1 = 1 + i * nt, 1 + (i + 1) * nt
        for j in range(nt):
            jn = (j + 1) % nt
            F.append((b0 + j, b0 + jn, b1 + jn, b1 + j))
    return V, F, RHO, UV
