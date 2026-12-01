# gen_contenedor2.py — v5 (2026-11-22): el CONTENEDOR y el HUD como UN SOLO OBJETO orgánico.
#
# Beltrán, sobre la v4: "lo hiciste muy literal de dos medias esferas y lo otro plano. Se sienten tres piezas distintas.
# Unidas deberían sentirse como un solo objeto, ergonómico, orgánico, elegante también" + "esto va con una pequeña
# curvatura para la Quest" + (antes) "las barras de carga son como una gota que inicia delgada y termina gruesa".
#
# Cómo: el cuerpo es una SUPERFICIE IMPLÍCITA (SDF): las formas se FUNDEN (unión suave), no se pegan.
#   contenedor = canto rodado: un disco de canto grueso redondeado fundido con una espalda de lente; adelante una CUNA
#                (resta suave de la esfera de la ameba: el borde blando es la membrana que cede bajo su peso)
#   HUD        = dos contenedores en los extremos fundidos con una cintura más delgada; en la cintura, un rebaje suave
#                donde va la ventana del EEG (lámina de vidrio); todo con una curvatura leve alrededor del eje vertical
#   cargas     = 5 GOTAS en sobre-relieve sobre la pendiente de la cuna (cola fina → cabeza gruesa, horario)
# Malla: "surface nets" sobre la grilla del SDF + proyección exacta a la superficie. Unidades: RC = radio del contenedor.
#
# Uso: blender --background --factory-startup --python gen_contenedor2.py -- <dir> <muestras> <vistas>  env CT_RES, CT_H
import bpy, bmesh, os, sys, json, math, time, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
SAMPLES = int(argv[1]) if len(argv) > 1 else 128
VIEWS = argv[2].split(',') if len(argv) > 2 else [str(i) for i in range(1, 11)]
RES = tuple(int(x) for x in os.environ.get('CT_RES', '1600x1000').split('x'))
HGRID = float(os.environ.get('CT_H', '0.014'))     # paso de la grilla del SDF (en RC)
REPORT = {}

# ---- medidas (RC = radio del contenedor)
RC_SOLO, RC_HUD = 0.05, 0.034          # m: el contenedor solo (Ø 10 cm de referencia) y en el HUD
# 🟢 Beltrán (v6): "los bordes con un poco más de canto, vuelve a mirar los otros objetos que creaste (sensor v4, paleta
# terrazas)... que parezca un objeto de DISEÑO" → el lenguaje "piedra en capas" de la familia:
#   CARA   (blanca): el frente, con las cunas y la ventana, apenas abombada
#   CANTO  (blanco): la banda lateral RECTA (canto definido, cantos redondeados de radio moderado)
#   JUNTA  oscura, fina, apenas INCLINADA (estrato) entre cara y canto
#   ESPALDA (celeste pálido, como la base del sensor): RETIRADA respecto del canto (línea de sombra: flota); se hincha detrás
#           de cada contenedor para alojar la cuna, continua y con el fondo aplanado (nada de medias esferas pegadas)
FACE_Z, DOME = 0.10, 0.025            # frente y abombado de la cara
SLAB_B, SLAB_TILT, RE_F = -0.22, 0.02, 0.075      # fondo del canto (inclinado a lo largo) y radio de sus cantos
BACK_INSET, BACK_TOP, BACK_B, BACK_RE = 0.06, -0.18, -0.27, 0.05
POD_Z0, POD_Z1, POD_R, POD_E, K_POD = -0.80, -0.16, 0.90, 0.22, 0.30   # (fondo en −0,80: con el peso la cuna honda llega a −0,705 y perforaba)   # disco de la espalda detrás de cada contenedor
JOINT = (-0.10, -0.015, 0.010)        # junta cara/canto (estrato). −0,10: cae en el canto también con la membrana vacía
GW, GD = 0.016, 0.012                 # junta: ancho y hondura (surco suave)
# la cuna (la membrana que cede bajo la ameba)
RA, ZC, GAP = 0.72, 0.10, 0.025                   # ameba: radio, centro; aire entre ameba y membrana
K_CUNA = 0.24                                     # borde blando de la cuna (la membrana)
EMPTY_R, EMPTY_DEPTH = 2.4, 0.26                  # sin ameba: plato apenas hundido (esfera grande, poco honda)
# gotas de carga
ARC_R, ARC_H = 0.86, 0.050
ARC_W0, ARC_W1, ARC_TAPER, ARC_DRIFT = 0.040, 0.100, 1.25, 0.045
ARC_SPAN = 63.0
STAGES = [('Entering', '#DCE8F8', '#4F8BFF', 90.0), ('Recognizing', '#F4DADA', '#FF5A5A', 18.0),
          ('Loving', '#E2DAF4', '#9257FF', -54.0), ('Attracting', '#F7E6D6', '#FF9A3D', -126.0),
          ('Surrounding', '#D6F1E4', '#2FD98C', -198.0)]
CARGA = [1.0, 1.0, 0.6, 0.0, 0.0]
# HUD
HUD_D = 2.75                                      # centros de los contenedores
# 🟢 Beltrán (v5 "parece un hueso de caricatura"): "mantener más o menos la forma original donde el centro es del MISMO
# ALTO que los bordes; simplemente que la unión de todo se vea más orgánica" → de frente una PÍLDORA limpia (el centro
# del alto de los contenedores, con el mismo frente y el mismo canto); lo orgánico va en la PROFUNDIDAD: los contenedores
# tienen la espalda honda y el centro es más delgado, fundidos sin costura (como la vista de arriba de su boceto)
BRIDGE_C, BRIDGE_B, BRIDGE_R = -0.045, (2.75, 0.985, 0.155), 0.155  # centro: mismo frente (+0,11), espalda a −0,20
K_BRIDGE = 0.30
# 🟢 Beltrán: "que el cuadro del EEG sea lo más grande posible, que tome el mayor ancho y alto... translúcido, el gráfico
# se pone desde Unreal" → abertura pasante: alto ±WIN_HY; los extremos son arcos concéntricos a cada contenedor (R WIN_RE)
WIN_HY, WIN_RE, WIN_K = 0.80, 1.14, 0.10
GLASS_Z = -0.05                                   # la lámina translúcida, a media profundidad
MEM_J = 0.955                                     # junta de la MEMBRANA (la cuna es su propia pieza): círculo en la cara
# 🟡 curvatura (Beltrán: "una pequeña curvatura para la Quest"). Signo: −1 = los extremos hacia atrás (convexo; lo que
# eligió para el HUD de hoy, "para el otro lado") · +1 = hacia el usuario (cóncavo, como el panel). Radio en RC.
HUD_BEND_SIGN = int(os.environ.get('CT_BEND', '1'))
# 🔴 Beltrán: "el curvado es para el otro lado". El HUD vivo usa HudCurve = +56 (cm locales; + = extremos HACIA EL
# USUARIO) con HudScale 0,44 en Test_Hall y la demo; la píldora vieja mide 25,6 cm locales = el largo de este HUD (7,5 RC)
# → R = 56 / (25,6 / 7,5) = 16,4 RC (≈ ±13° en los extremos). (El tracker viejo decía −30: quedó desactualizado.)
HUD_BEND_R = 56.0 / (25.6 / 7.5)
COL = {'Cuerpo': '#F4F2EE', 'Ameba': '#C9D8F5', 'Lente': '#F7F6F3', 'EEG': '#BFD2FF', 'Dato': '#F1E7DA'}


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


# ------------------------------------------------------------------ SDF
def length(v):
    return np.sqrt((v * v).sum(-1))


def sd_sphere(p, c, r):
    return length(p - np.asarray(c)) - r


def sd_ellipsoid(p, c, r):
    q = (p - np.asarray(c)); r = np.asarray(r)
    k0 = length(q / r); k1 = length(q / (r * r))
    return k0 * (k0 - 1) / np.maximum(k1, 1e-9)


def sd_disc(p, c, R, e, h):
    """Disco de canto redondeado (eje z): radio R, radio del canto e, medio espesor h."""
    q = p - np.asarray(c)
    dxy = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - (R - e); dz = np.abs(q[:, 2]) - (h - e)
    return np.minimum(np.maximum(dxy, dz), 0) + np.sqrt(np.maximum(dxy, 0) ** 2 + np.maximum(dz, 0) ** 2) - e


def sd_round_box(p, c, b, rr):
    q = np.abs(p - np.asarray(c)) - (np.asarray(b) - rr)
    return length(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - rr


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def cradle(w):
    """(centro z, radio) de la esfera que se resta: w = 1 con la ameba (cuna) · 0 vacío (plato apenas hundido)."""
    zc0, r0 = FACE_Z - EMPTY_DEPTH + EMPTY_R, EMPTY_R
    zc1, r1 = ZC, RA + GAP
    return zc0 + (zc1 - zc0) * w, r0 + (r1 - r0) * w


def window2d(p):
    """SDF 2D de la ventana del EEG (negativo adentro)."""
    d = np.abs(p[:, 1]) - WIN_HY
    for cx in (-HUD_D, HUD_D):
        d = smax(d, WIN_RE - np.sqrt((p[:, 0] - cx) ** 2 + p[:, 1] ** 2), WIN_K)
    return d


def outline(p, kind):
    """El contorno de frente (2D): píldora (HUD) o círculo (contenedor solo)."""
    if kind == 'hud':
        qx = np.maximum(np.abs(p[:, 0]) - HUD_D, 0); return np.sqrt(qx ** 2 + p[:, 1] ** 2) - 1.0
    return np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2) - 1.0


def slab(d2, z, z0, z1, re):
    zm = (z0 + z1) / 2; hh = (z1 - z0) / 2
    wx = d2 + re; wy = np.abs(z - zm) - (hh - re)
    return np.minimum(np.maximum(wx, wy), 0) + np.sqrt(np.maximum(wx, 0) ** 2 + np.maximum(wy, 0) ** 2) - re


def joint_z(p, kind):
    L = HUD_D + 1.0 if kind == 'hud' else 1.0
    return JOINT[0] + JOINT[1] * p[:, 0] / L + JOINT[2] * p[:, 1]


def body_sdf(kind, pods, ws, cut_x=False):
    def f(p):
        d2 = outline(p, kind)
        L = HUD_D + 1.0 if kind == 'hud' else 1.0
        zf = FACE_Z + DOME * np.clip(-d2 / 0.8, 0, 1) ** 0.5
        zb = SLAB_B + SLAB_TILT * p[:, 0] / L
        front = slab(d2, p[:, 2], zb, zf, RE_F)
        back = slab(d2 + BACK_INSET, p[:, 2], BACK_B, BACK_TOP, BACK_RE)
        for cx in pods:
            back = smin(back, sd_disc(p, (cx, 0, (POD_Z0 + POD_Z1) / 2), POD_R, POD_E, (POD_Z1 - POD_Z0) / 2), K_POD)
        body = np.minimum(front, back)                                    # unión neta: la línea de sombra
        for cx, w in zip(pods, ws):
            body = cut_cradle(body, p, cx, w)
        if kind == 'hud':
            body = smax(body, -window2d(p), 0.035)                      # la ventana atraviesa todo
        near = np.clip(1 + body / 0.05, 0, 1)
        # juntas (surcos suaves): cara/canto cerca del contorno · círculo de cada membrana · marco de la ventana
        body = body + GD * np.exp(-((p[:, 2] - joint_z(p, kind)) / GW) ** 2) * near * np.clip(1 + d2 / 0.12, 0, 1)
        face = np.clip((p[:, 2] - joint_z(p, kind) - 0.03) / 0.03, 0, 1)
        for cx in pods:
            rr_ = np.sqrt((p[:, 0] - cx) ** 2 + p[:, 1] ** 2)
            body = body + 0.8 * GD * np.exp(-((rr_ - MEM_J) / GW) ** 2) * near * face
        if kind == 'hud':
            body = body + 0.8 * GD * np.exp(-((window2d(p) - 0.05) / GW) ** 2) * near * face
        if cut_x:
            body = np.maximum(body, p[:, 0])
        return body
    return f


def band_attrs(V, kind, pods, ws):
    """Por vértice, ANTES de doblar: jz = z − junta · bz = z − fondo del canto · m = 1 lejos de cunas/ventana y cerca del
    contorno. El shader dibuja la junta y la espalda con estos (son lineales: la línea sale nítida, no dentada)."""
    d2 = outline(V, kind); L = HUD_D + 1.0 if kind == 'hud' else 1.0
    zb = SLAB_B + SLAB_TILT * V[:, 0] / L
    inner = np.zeros(len(V))
    for cx, w in zip(pods, ws):
        zc, rr = cradle(w); inner = np.maximum(inner, np.clip(1 - (sd_sphere(V, (cx, 0, zc), rr) - 0.10) / 0.06, 0, 1))
    if kind == 'hud':
        inner = np.maximum(inner, np.clip(1 - (window2d(V) - 0.02) / 0.03, 0, 1))
    m = (1 - inner) * np.clip((d2 + 0.14) / 0.04, 0, 1)
    face = np.clip((V[:, 2] - joint_z(V, kind) - 0.03) / 0.03, 0, 1)
    mj = np.min([np.sqrt((V[:, 0] - cx) ** 2 + V[:, 1] ** 2) - MEM_J for cx in pods], axis=0)
    wj = (window2d(V) - 0.05) if kind == 'hud' else np.full(len(V), 9.0)
    return V[:, 2] - joint_z(V, kind), V[:, 2] - zb, m, mj, wj, face


def add_attrs(ob, jz, bz, m, mj, wj, face):
    for nm, val in (('jz', jz), ('bz', bz), ('m', m), ('mj', mj), ('wj', wj), ('face', face)):
        ob.data.attributes.new(nm, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(val, np.float32))


def classify(C, kind, pods, ws):
    """Material por cara (coordenadas antes de doblar): 0 cara/membrana · 1 junta · 2 espalda."""
    d2 = outline(C, kind); L = HUD_D + 1.0 if kind == 'hud' else 1.0
    zb = SLAB_B + SLAB_TILT * C[:, 0] / L
    J = joint_z(C, kind)
    mi = np.zeros(len(C), np.int32)
    inner = np.zeros(len(C), bool)
    for cx, w in zip(pods, ws):
        zc, rr = cradle(w); inner |= sd_sphere(C, (cx, 0, zc), rr) < 0.16
    if kind == 'hud':
        inner |= window2d(C) < 0.03
    mi[(np.abs(C[:, 2] - J) < GW * 1.1) & ~inner & (d2 > -0.12)] = 1
    mi[(C[:, 2] < zb + 0.004) & ~inner] = 2
    return mi


def cut_cradle(d, p, cx, w):
    zc, rr = cradle(w)
    return smax(d, -sd_sphere(p, (cx, 0, zc), rr), K_CUNA)


def sdf_container(w=1.0, cut_x=False):
    return body_sdf('disc', [0.0], [w], cut_x)


def sdf_hud(wL=1.0, wR=1.0):
    return body_sdf('hud', [-HUD_D, HUD_D], [wL, wR])


def grad(f, p, e=1e-3):
    g = np.zeros_like(p)
    for i in range(3):
        d = np.zeros(3); d[i] = e
        g[:, i] = (f(p + d) - f(p - d)) / (2 * e)
    return g


# ------------------------------------------------------------------ malla: surface nets + proyección
def surface_nets(f, lo, hi, h):
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    xs = np.arange(lo[0], hi[0] + h, h); ys = np.arange(lo[1], hi[1] + h, h); zs = np.arange(lo[2], hi[2] + h, h)
    X, Y, Z = np.meshgrid(xs, ys, zs, indexing='ij')
    V = f(np.stack([X.ravel(), Y.ravel(), Z.ravel()], -1)).reshape(X.shape)
    del X, Y, Z
    nx, ny, nz = V.shape
    ins = V < 0
    sl = lambda a, i, j, k: a[i:nx - 1 + i, j:ny - 1 + j, k:nz - 1 + k]
    anyi = np.zeros((nx - 1, ny - 1, nz - 1), bool); alli = np.ones_like(anyi)
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                c = sl(ins, i, j, k); anyi |= c; alli &= c
    act = anyi & ~alli
    idx = -np.ones(act.shape, np.int64); n = int(act.sum()); idx[act] = np.arange(n)
    acc = np.zeros((n, 3)); cnt = np.zeros(n)
    corners = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]
    edges = [(a, b) for a in corners for b in corners if sum(abs(np.subtract(b, a))) == 1 and corners.index(a) < corners.index(b)]
    for a, b in edges:
        Va = sl(V, *a); Vb = sl(V, *b)
        m = act & ((Va < 0) != (Vb < 0))
        t = Va[m] / (Va[m] - Vb[m])
        ci = np.argwhere(m)
        pa = lo + (ci + np.array(a)) * h; pb = lo + (ci + np.array(b)) * h
        np.add.at(acc, idx[m], pa + t[:, None] * (pb - pa)); np.add.at(cnt, idx[m], 1)
    verts = acc / np.maximum(cnt, 1)[:, None]
    quads = []
    # aristas de la grilla con cambio de signo → quad con las 4 celdas alrededor
    m = (V[:-1, 1:-1, 1:-1] < 0) != (V[1:, 1:-1, 1:-1] < 0)
    i, j, k = np.nonzero(m); j = j + 1; k = k + 1
    quads.append(np.stack([idx[i, j - 1, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i, j - 1, k]], 1))
    m = (V[1:-1, :-1, 1:-1] < 0) != (V[1:-1, 1:, 1:-1] < 0)
    i, j, k = np.nonzero(m); i = i + 1; k = k + 1
    quads.append(np.stack([idx[i - 1, j, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i - 1, j, k]], 1))
    m = (V[1:-1, 1:-1, :-1] < 0) != (V[1:-1, 1:-1, 1:] < 0)
    i, j, k = np.nonzero(m); i = i + 1; j = j + 1
    quads.append(np.stack([idx[i - 1, j - 1, k], idx[i, j - 1, k], idx[i, j, k], idx[i - 1, j, k]], 1))
    Q = np.concatenate(quads); Q = Q[(Q >= 0).all(1)]
    for _ in range(3):                                         # a la superficie exacta
        d = f(verts); g = grad(f, verts, h * 0.25)
        verts = verts - (d / np.maximum((g * g).sum(1), 1e-9))[:, None] * g
    return verts, Q


def mesh_from(name, verts, quads, mats, parent=None, mat_idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], quads.tolist()); me.update()
    if mat_idx is not None:
        me.polygons.foreach_set('material_index', np.asarray(mat_idx, np.int32))
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def trace_front(f, xy, z0=0.6, it=120):
    """Baja por −z desde arriba hasta tocar la superficie (la cara de adelante): z y normal."""
    p = np.column_stack([xy, np.full(len(xy), z0)])
    for _ in range(it):
        d = f(p); p[:, 2] = np.maximum(p[:, 2] - (np.maximum(d, 0) * 0.9 + 1e-5), -1.5)   # (un rayo que no choca no se dispara)
    g = grad(f, p); nrm = g / np.maximum(length(g), 1e-9)[:, None]
    return p, nrm


# ------------------------------------------------------------------ gotas de carga
NCU, NRA = 64, 7


def drop_verts(k, f, cx=0.0, grow=1.0, hgrow=1.0):
    _, _, _, thc = STAGES[k]
    span = math.radians(ARC_SPAN); L = ARC_R * span
    th_s = math.radians(thc) + span / 2

    def hw(sv):
        return 0.5 * (ARC_W0 + (ARC_W1 - ARC_W0) * np.clip(sv / L, 0, 1) ** ARC_TAPER)

    ell = max(L * grow, 1e-4)
    h0 = min(float(hw(0.0)), ell / 2); sA = h0
    sB = max(sA, ell - min(float(hw(ell)), ell / 2)); h1 = min(float(hw(sB)), ell / 2)
    q = NCU // 4; cont, spine = [], []
    for a_ in np.linspace(math.pi / 2, 3 * math.pi / 2, q, endpoint=False):
        cont.append((sA + h0 * math.cos(a_), h0 * math.sin(a_))); spine.append((sA, 0.0))
    for sv in np.linspace(sA, sB, q, endpoint=False):
        cont.append((sv, -float(hw(sv)))); spine.append((sv, 0.0))
    for a_ in np.linspace(-math.pi / 2, math.pi / 2, q, endpoint=False):
        cont.append((sB + h1 * math.cos(a_), h1 * math.sin(a_))); spine.append((sB, 0.0))
    for sv in np.linspace(sB, sA, q, endpoint=False):
        cont.append((sv, float(hw(sv)))); spine.append((sv, 0.0))
    cont = np.array(cont); spine = np.array(spine)
    fr = np.linspace(1.0, 0.0, NRA)
    P = spine[None] + fr[:, None, None] * (cont - spine)[None]
    s_, n_ = P[..., 0].ravel(), P[..., 1].ravel()
    loc_w = np.repeat((hw(spine[:, 0]) / (0.5 * ARC_W1))[None, :], NRA, 0).ravel()
    hgt = ARC_H * hgrow * (0.45 + 0.55 * loc_w) * np.repeat(np.sqrt(np.clip(1 - fr ** 2.2, 0, 1))[:, None], NCU, 1).ravel()
    th = th_s - s_ / ARC_R
    r = ARC_R * (1 - ARC_DRIFT / 2 + ARC_DRIFT * np.clip(s_ / L, 0, 1)) + n_
    xy = np.column_stack([cx + r * np.cos(th), r * np.sin(th)])
    p, nrm = trace_front(f, xy)
    V = p + nrm * (hgt + 0.002)[:, None]
    F = []
    for i in range(NRA - 1):
        for j in range(NCU):
            j2 = (j + 1) % NCU
            F.append((i * NCU + j, i * NCU + j2, (i + 1) * NCU + j2, (i + 1) * NCU + j))
    return V, np.array(F), (s_ / L)


# ------------------------------------------------------------------ curvatura del HUD
def bend(V, sign=None, R=None):
    sign = HUD_BEND_SIGN if sign is None else sign; R = HUD_BEND_R if R is None else R
    V = np.array(V, float); th = V[:, 0] / R
    if sign > 0:            # cóncavo: centro de la curva adelante (+z)
        x = (R - V[:, 2]) * np.sin(th); z = R - (R - V[:, 2]) * np.cos(th)
    else:                   # convexo: centro atrás (−z)
        x = (R + V[:, 2]) * np.sin(th); z = -R + (R + V[:, 2]) * np.cos(th)
    return np.column_stack([x, V[:, 1], z])


# ------------------------------------------------------------------ materiales y escena
def principled(name, color, rough, spec=0.3, sss=0.0, bump=0.0, emis=None, emis_str=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*srgb(color), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1.0, 0.75, 0.55)
        b.inputs['Subsurface Scale'].default_value = 0.004
    if emis:
        b.inputs['Emission Color'].default_value = (*srgb(emis), 1); b.inputs['Emission Strength'].default_value = emis_str
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 45.0; tex.inputs['Detail'].default_value = 6
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.002
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m


def body_material():
    """Cuerpo: blanco; la JUNTA (banda oscura donde |jz| < GW/2) y la ESPALDA (celeste donde bz < 0) salen de atributos."""
    m = principled('M_CT_Cuerpo', COL['Cuerpo'], 0.72, spec=0.28, sss=0.05, bump=0.02)
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def attr(nm):
        a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = nm; return a.outputs['Fac']
    def math_(op, a, b_=None, v=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        nt.links.new(a, n.inputs[0]) if not isinstance(a, float) else None
        if isinstance(a, float):
            n.inputs[0].default_value = a
        if b_ is not None:
            nt.links.new(b_, n.inputs[1])
        if v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]
    def sstep(x, e0, e1):
        n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        n.inputs['From Min'].default_value = e0; n.inputs['From Max'].default_value = e1
        nt.links.new(x, n.inputs['Value']); return n.outputs['Result']
    jabs = math_('ABSOLUTE', attr('jz'))
    joint = math_('MULTIPLY', sstep(jabs, GW * 0.42, GW * 0.30), attr('m'))          # 1 dentro de la junta
    jm = math_('MULTIPLY', sstep(math_('ABSOLUTE', attr('mj')), GW * 0.36, GW * 0.24), attr('face'))
    jw = math_('MULTIPLY', sstep(math_('ABSOLUTE', attr('wj')), GW * 0.36, GW * 0.24), attr('face'))
    joint = math_('MAXIMUM', joint, math_('MAXIMUM', jm, jw))
    back = math_('MULTIPLY', sstep(attr('bz'), 0.004, -0.002), attr('m'))            # 1 en la espalda
    c1 = nt.nodes.new('ShaderNodeMix'); c1.data_type = 'RGBA'
    c1.inputs['A'].default_value = (*srgb(COL['Cuerpo']), 1); c1.inputs['B'].default_value = (*srgb('#B9CBE6'), 1)
    nt.links.new(back, c1.inputs['Factor'])
    c2 = nt.nodes.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.inputs['B'].default_value = (*srgb('#4A4744'), 1)
    nt.links.new(c1.outputs['Result'], c2.inputs['A']); nt.links.new(joint, c2.inputs['Factor'])
    nt.links.new(c2.outputs['Result'], b.inputs['Base Color'])
    return m


def drop_material(k):
    nm, pastel, luz, _ = STAGES[k]
    m = principled(f'M_CT_Carga_{nm}', pastel, 0.6, spec=0.2, sss=0.15)
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 't'
    vl = nt.nodes.new('ShaderNodeValue'); vl.name = 'Carga'; vl.outputs[0].default_value = CARGA[k]
    cmp_ = nt.nodes.new('ShaderNodeMath'); cmp_.operation = 'LESS_THAN'
    nt.links.new(at.outputs['Fac'], cmp_.inputs[0]); nt.links.new(vl.outputs[0], cmp_.inputs[1])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 4.0
    nt.links.new(cmp_.outputs[0], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    b.inputs['Emission Color'].default_value = (*srgb(luz), 1)
    return m


def glass_edge(name, color, base_opac, edge_opac, glow=1.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = base_opac; mr.inputs['To Max'].default_value = edge_opac
    nt.links.new(lw.outputs['Facing'], mr.inputs['Value'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb(color), 1); em.inputs['Strength'].default_value = glow
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mr.outputs['Result'], mx.inputs['Fac'])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, size, energy, color, target):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    ob = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; look_at(ob, target)
    return ob


def world(bg_hex, amb_hex, amb):
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    for n in list(nt.nodes):
        if n.name != out.name:
            nt.nodes.remove(n)
    lp = nt.nodes.new('ShaderNodeLightPath')
    b1 = nt.nodes.new('ShaderNodeBackground'); b1.inputs['Color'].default_value = (*srgb(amb_hex), 1); b1.inputs['Strength'].default_value = amb
    b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs['Color'].default_value = (*srgb(bg_hex), 1); b2.inputs['Strength'].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    nt.links.new(b1.outputs['Background'], mx.inputs[1]); nt.links.new(b2.outputs['Background'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])


def empty(name, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), scale=1.0):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e)
    e.location = loc; e.rotation_euler = rot; e.scale = (scale, scale, scale)
    return e


def sphere(name, c, r, mat, parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=c)
    s = bpy.context.active_object; s.name = name; s.parent = parent
    for p in s.data.polygons:
        p.use_smooth = True
    s.data.materials.append(mat)
    return s


def build_container(tag, parent, mats, f, w, ameba=True, drops=True, cut=False):
    t0 = time.time()
    lo, hi = (-1.10, -1.10, -0.82), (1.10, 1.10, 0.22)
    V, Q = surface_nets(f, lo, hi, HGRID)
    obs = {'Cuerpo': mesh_from(f'CT{tag}_Cuerpo', V, Q, [mats['Cuerpo']], parent)}
    add_attrs(obs['Cuerpo'], *band_attrs(V, 'disc', [0.0], [w]))
    if drops:
        for k in range(5):
            Vd, Fd, tt = drop_verts(k, f)
            ob = mesh_from(f'CT{tag}_Gota{k}_{STAGES[k][0]}', Vd, Fd, [mats[f'Carga{k}']], parent)
            ob.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', tt.astype(np.float32))
            obs[f'Gota{k}'] = ob
    if ameba:
        obs['Ameba'] = sphere(f'CT{tag}_AmebaProvisoria', (0, 0, ZC), RA, mats['Ameba'], parent)
    REPORT.setdefault('mallas', {})[tag or 'solo'] = dict(verts=len(V), quads=len(Q), s=round(time.time() - t0, 1))
    return obs


def build_hud(tag, parent, mats):
    t0 = time.time()
    f = sdf_hud(1.0, 1.0)
    lo, hi = (-HUD_D - 1.10, -1.10, -0.82), (HUD_D + 1.10, 1.10, 0.22)
    V, Q = surface_nets(f, lo, hi, HGRID * 1.15)
    obs = {'Cuerpo': mesh_from(f'HUD{tag}_Cuerpo', bend(V), Q, [mats['Cuerpo']], parent)}
    add_attrs(obs['Cuerpo'], *band_attrs(V, 'hud', [-HUD_D, HUD_D], [1.0, 1.0]))
    for k in range(5):
        Vd, Fd, tt = drop_verts(k, f, cx=HUD_D)
        ob = mesh_from(f'HUD{tag}_Gota{k}_{STAGES[k][0]}', bend(Vd), Fd, [mats[f'Carga{k}']], parent)
        ob.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', tt.astype(np.float32))
    for side, cx, mat in (('Izq', -HUD_D, mats['Dato']), ('Der', HUD_D, mats['Ameba'])):
        c = bend(np.array([[cx, 0.0, ZC]]))[0]
        s = sphere(f'HUD{tag}_{"DatoEtapa" if side == "Izq" else "AmebaProvisoria"}', tuple(c), RA, mat, parent)
    # ventana del EEG: LÁMINA translúcida que llena la abertura (el gráfico real lo pone Unreal) + un EEG de muestra
    fg = lambda q: np.maximum(window2d(q) + 0.012, np.abs(q[:, 2] - GLASS_Z) - 0.006)
    Vg, Qg = surface_nets(fg, (-2.4, -0.9, GLASS_Z - 0.05), (2.4, 0.9, GLASS_Z + 0.05), 0.012)
    mesh_from(f'HUD{tag}_Ventana', bend(Vg), Qg, [mats['Lente']], parent)
    xs = np.linspace(-1.55, 1.55, 420)
    yy = 0.34 * np.sin(xs * 6.0) * np.exp(-0.18 * xs ** 2) + 0.12 * np.sin(xs * 21 + 1.3) + 0.05 * np.sin(xs * 63)
    pe = bend(np.column_stack([xs, yy, np.full(len(xs), GLASS_Z + 0.012)]))
    cu = bpy.data.curves.new(f'HUD{tag}_EEG', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.010
    sp = cu.splines.new('POLY'); sp.points.add(len(pe) - 1)
    for i, q in enumerate(pe):
        sp.points[i].co = (q[0], q[1], q[2], 1)
    eeg = bpy.data.objects.new(f'HUD{tag}_EEG', cu); bpy.context.scene.collection.objects.link(eeg); eeg.parent = parent
    cu.materials.append(mats['EEG'])
    REPORT.setdefault('mallas', {})['hud' + tag] = dict(verts=len(V), quads=len(Q), s=round(time.time() - t0, 1))


if __name__ == '__main__':          # (importable: anim_contenedor.py usa las mismas piezas)
    try:
        for o in list(bpy.data.objects):
            bpy.data.objects.remove(o, do_unlink=True)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'
        try:
            pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
            for d in pf.devices:
                d.use = True
            sc.cycles.device = 'GPU'
        except BaseException as ex:
            REPORT['gpu_error'] = repr(ex)
        sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
        sc.render.resolution_x, sc.render.resolution_y = RES
        sc.view_settings.view_transform = 'AgX'
        try:
            sc.view_settings.look = 'AgX - Medium High Contrast'
        except BaseException:
            pass
        mats = {'Cuerpo': body_material(),
                'Junta': principled('M_CT_Junta', '#4A4744', 0.9, spec=0.1),
                'Espalda': principled('M_CT_Espalda', '#CBD8EC', 0.6, spec=0.3, sss=0.05),
                'Ameba': principled('M_CT_Ameba', COL['Ameba'], 0.32, spec=0.5, sss=0.7, emis='#B9CCFF', emis_str=0.35),
                'Dato': principled('M_CT_DatoEtapa', COL['Dato'], 0.35, spec=0.45, sss=0.6, emis='#FFE3C4', emis_str=0.3),
                'Lente': glass_edge('M_HUD_Ventana', COL['Lente'], 0.16, 0.45, 0.9)}
        eem = bpy.data.materials.new('M_HUD_EEG'); eem.use_nodes = True
        eb = next(n for n in eem.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        eb.inputs['Base Color'].default_value = (*srgb(COL['EEG']), 1); eb.inputs['Emission Color'].default_value = (*srgb('#6F9BFF'), 1)
        eb.inputs['Emission Strength'].default_value = 3.0
        mats['EEG'] = eem
        for k in range(5):
            mats[f'Carga{k}'] = drop_material(k)
        need = set(VIEWS)
        groups = {}
        if need & {'1', '2', '3'}:
            r = empty('C_Raiz', (0, 0, 0.30), scale=RC_SOLO); groups['C'] = [r] + list(build_container('', r, mats, sdf_container(1.0), 1.0).values())
        if '4' in need:
            r = empty('K_Raiz', (0, 0, 0.30), scale=RC_SOLO); groups['K'] = [r] + list(build_container('K', r, mats, sdf_container(1.0, True), 1.0, drops=False).values())
        if need & {'5', '6'}:
            r = empty('V_Raiz', (0, 0, 0.30), scale=RC_SOLO); groups['V'] = [r] + list(build_container('V', r, mats, sdf_container(0.0), 0.0, ameba=False).values())
        if need & {'7', '8', '9'}:
            r = empty('H_Raiz', (0, 0, 0.30), scale=RC_HUD); n0 = set(bpy.data.objects); build_hud('', r, mats)
            groups['H'] = [o for o in bpy.data.objects if o not in n0] + [r]
        if '10' in need:
            HUD_BEND_SIGN = -HUD_BEND_SIGN
            r = empty('H2_Raiz', (0, 0, 0.30), scale=RC_HUD); n0 = set(bpy.data.objects)
            build_hud('2', r, mats)
            groups['H2'] = [o for o in bpy.data.objects if o not in n0] + [r]
        REPORT['cuna'] = dict(cradle_con_ameba=[round(x, 3) for x in cradle(1.0)], vacio=[round(x, 3) for x in cradle(0.0)])

        world('#34373E', '#8E96AA', 0.05)
        tgt = Vector((0.0, 0.0, 0.30))
        area('KEY', tgt + Vector((-0.50, -0.10, 0.40)), 0.22, 30, (1.0, 0.97, 0.93), tgt)
        area('FILL', tgt + Vector((0.50, -0.55, -0.10)), 0.6, 2.4, (0.84, 0.88, 1.0), tgt)
        area('RIM', tgt + Vector((0.35, 0.55, 0.40)), 0.3, 16, (0.92, 0.94, 1.0), tgt)
        cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam

        def cam_at(loc, target, lens):
            cam.location = Vector(loc); look_at(cam, target); cd.lens = lens

        c0 = Vector((0, 0, 0.30))
        views = {
            '1': ('frente', 'C', lambda: cam_at(c0 + Vector((0.0, -0.27, 0.025)), c0, 50)),
            '2': ('tres_cuartos', 'C', lambda: cam_at(c0 + Vector((-0.19, -0.19, 0.075)), c0 + Vector((0, 0.004, -0.003)), 50)),
            '3': ('perfil', 'C', lambda: cam_at(c0 + Vector((-0.27, 0.0, 0.012)), c0 + Vector((0, 0.008, 0)), 50)),
            '4': ('corte', 'K', lambda: cam_at(c0 + Vector((0.26, -0.04, 0.03)), c0 + Vector((0, 0.008, 0)), 50)),
            '5': ('vacio_tres_cuartos', 'V', lambda: cam_at(c0 + Vector((-0.17, -0.19, 0.11)), c0, 50)),
            '6': ('vacio_frente', 'V', lambda: cam_at(c0 + Vector((0.0, -0.27, 0.02)), c0, 50)),
            '7': ('hud_frente', 'H', lambda: cam_at(c0 + Vector((0.0, -0.44, 0.02)), c0, 50)),
            '8': ('hud_tres_cuartos', 'H', lambda: cam_at(c0 + Vector((-0.30, -0.33, 0.12)), c0 + Vector((0, 0.01, 0)), 50)),
            '9': ('hud_desde_arriba', 'H', lambda: cam_at(c0 + Vector((0.0, -0.06, 0.44)), c0 + Vector((0, -0.005, 0)), 50)),
            '10': ('hud_desde_arriba_otra_curva', 'H2', lambda: cam_at(c0 + Vector((0.0, -0.06, 0.44)), c0 + Vector((0, -0.005, 0)), 50)),
        }
        for k_ in VIEWS:
            if k_ not in views:
                continue
            nm, grp, setup = views[k_]
            for g, obs in groups.items():
                for o in obs:
                    o.hide_render = g != grp
            setup()
            sc.render.filepath = os.path.join(OUT, f'contenedor_{k_}_{nm}.png')
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            REPORT.setdefault('renders', {})[nm] = round(time.time() - t0, 1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'Contenedor_v5.blend'))
        REPORT['ok'] = True
    except BaseException:
        REPORT['error'] = traceback.format_exc()
    print('CT_REPORT ' + json.dumps(REPORT))
