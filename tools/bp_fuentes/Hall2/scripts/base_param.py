# base_param.py — la GEOMETRÍA de la base central del Hall (sin bpy: solo vértices y caras).
# La usan base_study.py (estudio contra la foto) y gen_hall2.py (el Hall), para que sean la misma pieza.
#
# Lectura de la foto de Beltrán, MEDIDA con grilla (2026-11-22):
#  · un plato ovalado con canto vertical grueso y parejo (~0,085 del radio);
#  · un DISCO plano casi circular, CENTRADO en el plato (parecía corrido atrás por la perspectiva y su altura) e
#    INCLINADO: alto a la izquierda, bajo a la derecha ("el del centro está en diagonal");
#  · el borde hace lo contrario: bajo y PLANO a la izquierda, CRECE hacia la derecha hasta una cresta a la altura del
#    disco ("a la izquierda es plana, se agranda hacia la derecha");
#  · entre los dos, una superficie que gira ("espiral paramétrico entre dos formas orgánicas"): bajo el canto vivo del
#    disco, a la izquierda, cae un hueco hondo; a la derecha, entre el disco y la cresta, una cuchara cóncava. Son dos
#    medialunas opuestas, como un yin-yang. Adelante-derecha y atrás-izquierda: transiciones suaves.
# Unidades: radio del plato = 1. 0° = derecha (+X), 90° = atrás (+Y), 180° = izquierda, 270° = adelante (−Y, la puerta).
import math
import numpy as np

DEFAULT = dict(
    ax=1.0, by=0.93,            # óvalo del plato
    band=0.085,                 # canto vertical del plato (grueso y parejo)
    lipw=0.014,                 # redondeo arriba del canto exterior (chico: el canto se lee recto)
    dcx=-0.015, dcy=-0.02,      # centro del disco: centrado
    dra=0.567, drb=0.565,       # radios del disco
    dz=0.150, gx=-0.100, gy=0.020,   # altura del disco en su centro e inclinación: alto a la izquierda, bajo a la derecha
    kappa=4.0,                  # qué tan localizadas son las 6 direcciones (más = transiciones más cortas)
)

# El corte en 6 direcciones; entre ellas se interpola de forma periódica (pesos de von Mises): eso es la "espiral".
#   zc = altura de la cresta del borde · qc = dónde está (0 = canto del disco, 1 = labio exterior)
#   dv = hondura del valle bajo lo más bajo entre disco y cresta · qv = dónde está
#   step = caída vertical bajo el canto del disco · rnd = radio del canto del disco · pw = qué tan a pique cae del disco
KEYS = {
    0:   dict(zc=0.190, qc=0.50, dv=0.050, qv=0.12, step=0.000, rnd=0.040, pw=1.6),   # derecha: cresta alta + cuchara
    60:  dict(zc=0.180, qc=0.50, dv=0.050, qv=0.14, step=0.002, rnd=0.030, pw=1.6),   # atrás-derecha: cuchara
    120: dict(zc=0.120, qc=0.50, dv=0.000, qv=0.25, step=0.020, rnd=0.006, pw=2.0),   # atrás-izquierda: disco sobre el borde
    180: dict(zc=0.090, qc=0.90, dv=0.070, qv=0.30, step=0.030, rnd=0.004, pw=2.4),   # izquierda: repisa baja + hueco largo
    240: dict(zc=0.088, qc=0.92, dv=0.055, qv=0.30, step=0.022, rnd=0.005, pw=2.4),   # adelante-izquierda: hueco
    300: dict(zc=0.088, qc=0.90, dv=0.000, qv=0.30, step=0.000, rnd=0.025, pw=2.0),   # adelante-derecha: suave, sin surco
}


def cosi(a, b, t):
    return a + (b - a) * (0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, t))))


def base_geometry(params=None, keys=None, nth=400, nu=48):
    """Devuelve (verts, faces, info) de la base en unidades del plato (radio 1). params/keys reemplazan valores."""
    P = dict(DEFAULT); P.update(params or {})
    K_ = {k: dict(v) for k, v in KEYS.items()}
    for k_, v_ in (keys or {}).items():
        K_[int(k_)].update(v_)

    def keyw(th):
        w = {k: math.exp(P['kappa'] * math.cos(th - math.radians(k))) for k in K_}
        sw = sum(w.values()); return {k: v / sw for k, v in w.items()}

    ca = np.array((P['dcx'], P['dcy']))
    T_ = np.linspace(0, 2 * np.pi, 8192, endpoint=False)
    ox = P['ax'] * np.cos(T_); oy = P['by'] * np.sin(T_) * (1 + 0.04 * np.cos(T_))
    ang = np.arctan2(oy - ca[1], ox - ca[0]); dist = np.hypot(ox - ca[0], oy - ca[1])
    o = np.argsort(ang); ang, dist = ang[o], dist[o]
    ZE = P['band']

    def disc_r(phi):
        c, s = math.cos(phi), math.sin(phi)
        return 1.0 / math.sqrt((c / P['dra']) ** 2 + (s / P['drb']) ** 2)

    def disc_z(x, y):
        return P['dz'] + P['gx'] * (x - ca[0]) + P['gy'] * (y - ca[1])

    rows = []; zmax = 0.0
    U = np.linspace(0, 1, nu)[1:] ** 1.6                          # más densidad junto al disco (allí cae a pique)
    for j in range(nth):
        phi = -np.pi + 2 * np.pi * j / nth
        c, s = math.cos(phi), math.sin(phi)
        rd = disc_r(phi); Ro = float(np.interp(phi, ang, dist, period=2 * np.pi))
        w = keyw(math.atan2(ca[1] + Ro * s, ca[0] + Ro * c))
        K = {n: sum(w[k] * K_[k][n] for k in w) for n in ('zc', 'qc', 'dv', 'qv', 'step', 'rnd', 'pw')}
        zd_edge = disc_z(ca[0] + rd * c, ca[1] + rd * s)
        rnd = K['rnd']
        z_in = zd_edge - rnd - K['step']
        zc = K['zc']
        zv = min(z_in, zc) - K['dv']
        qv, qc = K['qv'], max(K['qc'], K['qv'] + 0.05)
        pts = []
        for q in np.linspace(0, 1, 12):                           # el disco plano (inclinado)
            rr = (rd - rnd) * q
            pts.append((ca[0] + rr * c, ca[1] + rr * s, disc_z(ca[0] + rr * c, ca[1] + rr * s)))
        for a_ in np.linspace(90, 0, 5)[1:]:                     # canto del disco (cuarto de círculo)
            ra = math.radians(a_); rr = rd - rnd + rnd * math.cos(ra)
            pts.append((ca[0] + rr * c, ca[1] + rr * s, zd_edge - rnd + rnd * math.sin(ra)))
        r_out = Ro - P['lipw']; span = max(0.03, r_out - rd)
        for q in U:                                               # disco → valle → cresta → pendiente → labio
            if q <= qv:
                t = q / qv; z = zv + (z_in - zv) * (1 - t) ** K['pw']   # cae a pique y se aplana (cóncavo)
            elif q <= qc:
                z = cosi(zv, zc, (q - qv) / (qc - qv))
            else:
                z = cosi(zc, ZE, (q - qc) / (1 - qc))
            rr = rd + span * q
            pts.append((ca[0] + rr * c, ca[1] + rr * s, z))
        for a_ in np.linspace(90, 0, 7)[1:]:                     # redondeo arriba del canto exterior
            ra = math.radians(a_)
            rr = r_out + P['lipw'] * math.cos(ra)
            pts.append((ca[0] + rr * c, ca[1] + rr * s, ZE - P['lipw'] + P['lipw'] * math.sin(ra)))
        zb = pts[-1][2]
        for zz in np.linspace(zb, 0.004, 4)[1:]:                 # canto vertical hasta el piso
            pts.append((ca[0] + Ro * c, ca[1] + Ro * s, zz))
        pts.append((ca[0] + (Ro - 0.01) * c, ca[1] + (Ro - 0.01) * s, 0.0))
        zmax = max(zmax, max(p[2] for p in pts))
        rows.append(pts)
    nr = len(rows[0])
    verts = [v for row in rows for v in row]
    faces = []
    for j in range(nth):
        j2 = (j + 1) % nth
        for i in range(nr - 1):
            faces.append((j * nr + i, j2 * nr + i, j2 * nr + i + 1, j * nr + i + 1))
    cb = len(verts); verts.append((ca[0], ca[1], 0.0))
    for j in range(nth):
        j2 = (j + 1) % nth
        faces.append((j * nr + nr - 1, j2 * nr + nr - 1, cb))
    info = dict(disc_center=(float(ca[0]), float(ca[1]), float(P['dz'])), zmax=float(zmax))
    return verts, faces, info
