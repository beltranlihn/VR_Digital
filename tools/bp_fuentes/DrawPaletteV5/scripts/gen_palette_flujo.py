# gen_palette_flujo.py — PROPUESTA 2 (layout FLUJO: punta -> canal -> filas -> visor); base: gen_palette_v5.py — (2026-11-21): la paleta de dibujo en el lenguaje del sensor "piedra en capas".
# Mismos elementos que la paleta actual (BP_DrawPalette_SC): aro de luz, 4 colores (derecha), 4 pinceles (izquierda)
# que suben al elegirse, deshacer/rehacer flotando a la izquierda, grosor en arco abajo con su perilla que crece,
# y al centro la lente que muestra el color elegido.
#   CUERPO   piedra plana orgánica; estrato inclinado en el canto (arriba blanco, abajo azul pálido); aro de luz en
#            hendidura siguiendo el contorno; pozos suaves (moldeados, sin booleanos) para cada guijarro y la lente.
#   TECLAS   guijarros a lo largo de dos arcos (no radiales: que no sea una flor); luz en el fondo de cada pozo.
#   SATÉLITES deshacer/rehacer (guijarros con texto) y la banda del grosor (se afina de un extremo al otro) + perilla.
# Colores por vértice (atributos): los bordes de color quedan suaves, sin escalera. Ranuras pintadas oscuras.
# Uso: blender --background --factory-startup --python gen_palette_v5.py -- <dir_salida> <muestras> <vistas 1,2,3,4,5>
#      PAL_ANIM=1 PAL_FPS=30 PAL_RES=640x480 PAL_HOLD=0.8 -> armado cuadro a cuadro en <dir>/armado/
import bpy, bmesh, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 96
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5']
RES = (1400, 1050)
os.makedirs(OUT, exist_ok=True)
ICONS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'DrawPalette'))
REPORT = {}

# ---------------------------------------------------------------- parámetros (mm). θ=0 = +X = lado de los colores
B = dict(a=165.0, b=105.0, n=2.3, egg=0.10,
         zE=16.0, Htop=9.0, ptop=3.0, rBot=10.0, valley=1.0, valleyW=34.0,
         seam=dict(z0=9.0, tx=0.012, ty=-0.010, w=0.8, d=0.7),
         aroIn=15.0, aroW=3.0, aroD=2.4,
         pocketGap=2.4, pocketD=6.0, fil=1.6)
# LAYOUT "FLUJO": punta (deshacer/rehacer) -> canal del grosor por el lomo -> dos filas que se abren -> visor en lo ancho
KEY = dict(hx=15.0, hy=13.0, n=2.4, zE=2.0, Htop=6.0, ptop=2.3, zB=-5.2, rBot=1.0, lift=5.0)
ROW_X = [-78.0, -40.0, -2.0, 36.0]
ROW_SLOPE = 0.10
def row_y(x):
    return 38.0 + ROW_SLOPE * (x + 78.0)
KEY_COLORS = ['#C9876A', '#D6B36A', '#93B096', '#7F9DCB']    # terracota, ocre, salvia, azul
BRUSH_ICONS = ['TaperedMarker', 'OilPaint', 'Light', 'WetPaint']
SEL_COLOR, SEL_BRUSH, THICK = 2, 1, 0.6
LENS = dict(cx=92.0, hx=48.0, hy=43.0, n=2.3)
ERASE = dict(x=-110.0, hx=15.0, hy=10.0)          # un solo botón de borrar, en la punta, sobre el lomo
CHAN = dict(x0=-88.0, x1=36.0, w0=2.2, w1=7.0, d=3.2)
KNOB = dict(r=7.0)
COL = dict(Body='#EEEBE6', Band='#B3C2E6', Gap='#2E3446', Light='#A9C1FF', Grip='#9DAACB', Lens='#DCE4F4')
NTH = 720

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def box(x, c, hw, e):
    return ss(c - hw - e, c - hw + e, x) - ss(c + hw - e, c + hw + e, x)

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def R_body(th):
    c = np.abs(np.cos(th)) / B['a']
    s = np.abs(np.sin(th)) / B['b']
    return (c ** B['n'] + s ** B['n']) ** (-1.0 / B['n']) * (1.0 + B['egg'] * np.cos(th))

def R_super(hx, hy, n):
    def R(th):
        c = np.abs(np.cos(th)) / hx
        s = np.abs(np.sin(th)) / hy
        return (c ** n + s ** n) ** (-1.0 / n)
    return R

TH = np.linspace(0, 2 * np.pi, NTH, endpoint=False)
RT = R_body(TH)
RREF = float(np.mean(RT))

def fillet_path(pts, radii, step=0.02):
    P_ = [np.array(p, float) for p in pts]
    out = [P_[0]]
    for i in range(1, len(P_) - 1):
        p0, p1, p2 = P_[i - 1], P_[i], P_[i + 1]
        d1 = (p1 - p0) / np.linalg.norm(p1 - p0)
        d2 = (p2 - p1) / np.linalg.norm(p2 - p1)
        cr = d1[0] * d2[1] - d1[1] * d2[0]
        phi = math.acos(max(-1.0, min(1.0, float(d1 @ d2))))
        r = radii[i - 1]
        t = r * math.tan(phi / 2)
        A = p1 - d1 * t
        nrm = np.array([-d1[1], d1[0]]) if cr > 0 else np.array([d1[1], -d1[0]])
        C = A + nrm * r
        a0 = math.atan2(A[1] - C[1], A[0] - C[0])
        sweep = phi if cr > 0 else -phi
        k = max(2, int(abs(sweep) * r / step))
        out.append(A)
        for j in range(1, k + 1):
            aa = a0 + sweep * j / k
            out.append(C + r * np.array([math.cos(aa), math.sin(aa)]))
    out.append(P_[-1])
    return np.array(out)

def dense(rho, z, step=0.05):
    d = np.hypot(np.diff(rho), np.diff(z))
    ok = np.concatenate([[True], d > 1e-9])
    rho, z = rho[ok], z[ok]
    d = np.hypot(np.diff(rho), np.diff(z))
    s = np.concatenate([[0.0], np.cumsum(d)])
    S = np.linspace(0, s[-1], int(s[-1] / step) + 1)
    return S, np.interp(S, s, rho), np.interp(S, s, z)

def grid_mesh(name, P, Fm, attrs=None):
    """P: filas x columnas x 3 (mm); fila 0 y última = polos. Fm: material por cara (filas-1 x columnas)."""
    M, NT = P.shape[0], P.shape[1]
    V = np.vstack([P[0, :1], P[1:M - 1].reshape(-1, 3), P[M - 1, :1]]) * 0.001
    last = len(V) - 1
    j = np.arange(NT); j1 = (j + 1) % NT
    faces = [(0, 1 + jj1, 1 + jj) for jj, jj1 in zip(j, j1)]
    fm = list(Fm[0])
    for i in range(1, M - 2):
        a = 1 + (i - 1) * NT
        b = 1 + i * NT
        faces += list(zip((a + j).tolist(), (a + j1).tolist(), (b + j1).tolist(), (b + j).tolist()))
        fm += list(Fm[i])
    a = 1 + (M - 3) * NT
    faces += [(a + jj, a + jj1, last) for jj, jj1 in zip(j, j1)]
    fm += list(Fm[M - 2])
    # orientación: volumen con signo
    vol = 0.0
    for f in faces[::max(1, len(faces) // 4000)]:
        pass
    Tt = np.array([f[:3] for f in faces])
    vol = float(np.einsum('ij,ij->i', V[Tt[:, 0]], np.cross(V[Tt[:, 1]], V[Tt[:, 2]])).sum())
    Q = np.array([(f[0], f[2], f[3]) for f in faces if len(f) == 4])
    if len(Q):
        vol += float(np.einsum('ij,ij->i', V[Q[:, 0]], np.cross(V[Q[:, 1]], V[Q[:, 2]])).sum())
    if vol < 0:
        faces = [tuple(reversed(f)) for f in faces]
    me = bpy.data.meshes.new(name)
    me.from_pydata(V.tolist(), [], faces)
    me.update()
    me.polygons.foreach_set('material_index', np.array(fm, dtype=np.int32))
    me.shade_smooth()
    if attrs:
        for an, (kind, arr) in attrs.items():
            flat = np.vstack([arr[0, :1], arr[1:M - 1].reshape(-1, arr.shape[-1]), arr[M - 1, :1]]) if arr.ndim == 3 else \
                np.concatenate([arr[0, :1], arr[1:M - 1].ravel(), arr[M - 1, :1]])
            if kind == 'COLOR':
                at = me.color_attributes.new(an, 'FLOAT_COLOR', 'POINT')
                rgba = np.concatenate([flat, np.ones((len(flat), 1))], 1).astype(np.float32)
                at.data.foreach_set('color', rgba.ravel())
            else:
                at = me.attributes.new(an, 'FLOAT', 'POINT')
                at.data.foreach_set('value', flat.astype(np.float32))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    REPORT.setdefault('meshes', {})[name] = len(faces)
    return ob

# ---------------------------------------------------------------- cuerpo
def body_rows():
    Rr, zE = RREF, B['zE']
    u = np.linspace(0, np.pi / 2, 20000)
    rt = Rr * np.sin(u) ** (2 / B['ptop'])
    zt = zE + B['Htop'] * np.cos(u) ** (2 / B['ptop'])
    path = fillet_path([(Rr, zE), (Rr, 0.0), (0.0, 0.0)], [B['rBot']])
    S, rho, z = dense(np.concatenate([rt, path[1:, 0]]), np.concatenate([zt, path[1:, 1]]))
    s_eq = float(S[int(np.argmax(rho))])
    rows, s = [], 0.0
    L = float(S[-1])
    while s < L:
        rows.append(s)
        zh = float(np.interp(s, S, z))
        step = 0.45 if s < s_eq - 3 else (0.15 if zh > 0.8 else 1.2)
        s += step
    rows.append(L)
    rows = np.array(rows)
    return np.interp(rows, S, rho), np.interp(rows, S, z), rows < s_eq - 3

def key_layout():
    keys = []
    ang = math.atan(ROW_SLOPE)
    for k, x in enumerate(ROW_X):
        y = row_y(x)
        keys.append(dict(kind='color', idx=k, c=np.array([x, y]), rot=ang, col=KEY_COLORS[k], sel=(k == SEL_COLOR)))
        keys.append(dict(kind='brush', idx=k, c=np.array([x, -y]), rot=-ang, col=COL['Grip'], icon=BRUSH_ICONS[k], sel=(k == SEL_BRUSH)))
    return keys

SURF = {}
def zsurf(x, y):
    i = int(np.argmin((SURF['X'] - x) ** 2 + (SURF['Y'] - y) ** 2))
    return float(SURF['Z'][i])

def build_body(keys):
    rho, z, top = body_rows()
    o = ss(0.55 * RREF, 0.8 * RREF, rho)[:, None]
    rad = o * (RT[None, :] + rho[:, None] - RREF) + (1 - o) * rho[:, None] * RT[None, :] / RREF
    X = rad * np.cos(TH)[None, :]
    Y = rad * np.sin(TH)[None, :]
    Z = np.repeat(z[:, None], NTH, 1).astype(float)
    M = len(rho)
    tm = (top[:, None] & (rho[:, None] < RREF - 5)).astype(float) * np.ones((1, NTH))
    # valle suave por el lomo (de la punta hasta antes del visor)
    Z = Z - B['valley'] * np.exp(-(Y / B['valleyW']) ** 2) * ss(-140, -110, X) * (1 - ss(30, 75, X)) * tm
    sel = tm > 0.5
    SURF.update(X=X[sel], Y=Y[sel], Z=Z[sel])
    Hd = np.zeros_like(Z)
    wGap = np.zeros_like(Z); wLight = np.zeros_like(Z)
    e = RT[None, :] - rad
    ga = box(e, B['aroIn'], B['aroW'] / 2, 0.6)
    fa = box(e, B['aroIn'], B['aroW'] / 2 - 0.7, 0.35)
    Hd = np.minimum(Hd, -B['aroD'] * ga)
    wLight = np.maximum(wLight, fa); wGap = np.maximum(wGap, ga - fa)
    f = B['fil']
    def pocket(d, depth):
        nonlocal Hd, wGap, wLight
        inside = 1 - ss(-f, f, d)
        floor = 1 - ss(-2.2 * f, -1.0 * f, d)
        Hd = np.minimum(Hd, -depth * inside)
        wLight = np.maximum(wLight, floor)
        wGap = np.maximum(wGap, np.clip(inside - floor, 0, 1))
    def sdf_super(cx, cy, rot, hx, hy, n):
        dx, dy = X - cx, Y - cy
        cr, sr = math.cos(rot), math.sin(rot)
        uu, vv = dx * cr + dy * sr, -dx * sr + dy * cr
        q = ((np.abs(uu) / hx) ** n + (np.abs(vv) / hy) ** n) ** (1.0 / n)
        return (q - 1.0) * min(hx, hy)
    g = B['pocketGap']
    for kk in keys:
        pocket(sdf_super(kk['c'][0], kk['c'][1], kk['rot'], KEY['hx'] + g, KEY['hy'] + g, KEY['n']), B['pocketD'])
        kk['zsurf'] = zsurf(kk['c'][0], kk['c'][1])
    pocket(sdf_super(ERASE['x'], 0.0, 0.0, ERASE['hx'] + g, ERASE['hy'] + g, 2.4), B['pocketD'])
    pocket(sdf_super(LENS['cx'], 0.0, 0.0, LENS['hx'] + g, LENS['hy'] + g, LENS['n']), B['pocketD'])
    # canal del grosor: cápsula que se ensancha de la punta hacia el visor
    x0, x1 = CHAN['x0'], CHAN['x1']
    xc = np.clip(X, x0, x1)
    w = CHAN['w0'] + (CHAN['w1'] - CHAN['w0']) * (xc - x0) / (x1 - x0)
    pocket(np.sqrt((X - xc) ** 2 + Y ** 2) - w - 1.2, CHAN['d'])
    Z = Z + Hd * tm
    wGap *= tm; wLight *= tm
    P = np.stack([X, Y, Z], -1)
    Ti = np.zeros_like(P); Ti[1:-1] = P[2:] - P[:-2]
    Tj = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    N = np.cross(Tj, Ti); N /= (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
    if np.mean(np.sum((P[1:-1] - np.array([0, 0, 8.0])) * N[1:-1], -1)) < 0:
        N = -N
    sm = B['seam']
    fpl = Z - (sm['z0'] + sm['tx'] * X + sm['ty'] * Y)
    gv = np.array([-sm['tx'], -sm['ty'], 1.0])
    gt = gv[None, None, :] - np.sum(N * gv, -1, keepdims=True) * N
    dd = fpl / (np.linalg.norm(gt, axis=-1) + 1e-6)
    side = (1 - tm)
    gs = box(dd, 0.0, sm['w'] / 2, 0.12) * side
    P = P + N * (-sm['d'] * gs)[..., None]
    below = (1 - ss(-0.3, 0.3, dd)) * side
    cB, cBa, cG, cL = [np.array(srgb(COL[k])) for k in ('Body', 'Band', 'Gap', 'Light')]
    base = cB[None, None, :] * (1 - below[..., None]) + cBa[None, None, :] * below[..., None]
    wG = np.clip(np.maximum(wGap, gs), 0, 1)
    colr = base * (1 - wG[..., None]) + cG * wG[..., None]
    colr = colr * (1 - wLight[..., None]) + cL * wLight[..., None]
    flow = (X - X.min()) / (X.max() - X.min())
    Fm = np.zeros((M - 1, NTH), dtype=int)
    ob = grid_mesh('SM_PaletteF_Body_SC', P, Fm, {'Col': ('COLOR', colr), 'Glow': ('F', wLight), 'Ang': ('F', flow)})
    REPORT['body_rows'] = M
    REPORT['size_mm'] = [round(float(X.max() - X.min()), 1), round(float(Y.max() - Y.min()), 1)]
    return ob

# ---------------------------------------------------------------- guijarros (teclas, lente, satélites)
def pebble(name, Rfun, zE, Htop, ptop, zB, rBot, nth=200, low_slot=1, sym_bottom=False):
    th = np.linspace(0, 2 * np.pi, nth, endpoint=False)
    Rt = Rfun(th); Rr = float(np.mean(Rt))
    u = np.linspace(0, np.pi / 2, 4000)
    rt = Rr * np.sin(u) ** (2 / ptop)
    zt = zE + Htop * np.cos(u) ** (2 / ptop)
    if sym_bottom:
        rb = Rr * np.cos(u) ** (2 / ptop)
        zb = zB - (zB - zE) * 0 - Htop * 0 + (zE - (zE - zB)) * 0 + zB * 0 + (zB) - (Htop * 0.7) * np.sin(u) ** (2 / ptop) + (zE - zB) * 0
        rho_all = np.concatenate([rt, [Rr], rb[1:]])
        z_all = np.concatenate([zt, [zB], zb[1:]])
    else:
        path = fillet_path([(Rr, zE), (Rr, zB), (0.0, zB)], [rBot])
        rho_all = np.concatenate([rt, path[1:, 0]])
        z_all = np.concatenate([zt, path[1:, 1]])
    S, rho, z = dense(rho_all, z_all, 0.05)
    ang = np.unwrap(np.arctan2(np.gradient(z), np.gradient(rho)))
    keep, last = [0], 0
    for i in range(1, len(S) - 1):
        crossing = (z[i] < -0.15) != (z[i - 1] < -0.15)
        if crossing or abs(ang[i] - ang[last]) > math.radians(2.0) or (S[i] - S[last]) > 0.7:
            keep.append(i); last = i
    keep.append(len(S) - 1)
    rho, z = rho[keep], z[keep]
    o = ss(0.5 * Rr, 0.85 * Rr, rho)[:, None]
    rad = o * (Rt[None, :] + rho[:, None] - Rr) + (1 - o) * rho[:, None] * Rt[None, :] / Rr
    P = np.stack([rad * np.cos(th)[None, :], rad * np.sin(th)[None, :], np.repeat(z[:, None], nth, 1)], -1)
    zf = 0.5 * (z[:-1] + z[1:])
    Fm = np.where(zf[:, None] < -0.15, low_slot, 0) * np.ones((1, nth), dtype=int)
    global NTH_SAVE
    return grid_mesh_n(name, P, Fm, nth)

def grid_mesh_n(name, P, Fm, nth):
    global NTH
    keepN = NTH
    try:
        NTH = nth
        return grid_mesh(name, P, Fm)
    finally:
        NTH = keepN

def satellite(name, hx, hy):
    """Guijarro flotante (arriba y abajo redondeados)."""
    th = np.linspace(0, 2 * np.pi, 200, endpoint=False)
    Rt = R_super(hx, hy, 2.4)(th); Rr = float(np.mean(Rt))
    u = np.linspace(0, np.pi / 2, 4000)
    rt = Rr * np.sin(u) ** (2 / 2.3); zt = 2.0 + 5.0 * np.cos(u) ** (2 / 2.3)
    rb = Rr * np.cos(u) ** (2 / 2.6); zb = -2.0 - 4.0 * np.sin(u) ** (2 / 2.6)
    S, rho, z = dense(np.concatenate([rt, rb]), np.concatenate([zt, zb]), 0.05)
    ang = np.unwrap(np.arctan2(np.gradient(z), np.gradient(rho)))
    keep, last = [0], 0
    for i in range(1, len(S) - 1):
        if abs(ang[i] - ang[last]) > math.radians(2.0) or (S[i] - S[last]) > 0.7:
            keep.append(i); last = i
    keep.append(len(S) - 1)
    rho, z = rho[keep], z[keep]
    o = ss(0.5 * Rr, 0.85 * Rr, rho)[:, None]
    rad = o * (Rt[None, :] + rho[:, None] - Rr) + (1 - o) * rho[:, None] * Rt[None, :] / Rr
    P = np.stack([rad * np.cos(th)[None, :], rad * np.sin(th)[None, :], np.repeat(z[:, None], 200, 1)], -1)
    Fm = np.zeros((len(rho) - 1, 200), dtype=int)
    return grid_mesh_n(name, P, Fm, 200)

def band_mesh(name):
    n, m = 260, 28
    t = np.linspace(0, 1, n)
    th = np.radians(SAT['band0'] + (SAT['band1'] - SAT['band0']) * t)
    Rb = R_body(th) + SAT['off']
    eps = 0.05
    cap = np.sqrt(np.sin(0.5 * np.pi * np.clip(t / eps, 0, 1)) * np.sin(0.5 * np.pi * np.clip((1 - t) / eps, 0, 1)))
    w = (SAT['w0'] + (SAT['w1'] - SAT['w0']) * t) * cap
    hh = SAT['hh'] * cap
    ph = np.linspace(0, 2 * np.pi, m, endpoint=False)
    cx = np.sign(np.cos(ph)) * np.abs(np.cos(ph)) ** 0.5
    cz = np.sign(np.sin(ph)) * np.abs(np.sin(ph)) ** 0.5
    P = np.zeros((n, m, 3))
    for i in range(n):
        rr = Rb[i] + w[i] * cx
        P[i, :, 0] = rr * math.cos(th[i]); P[i, :, 1] = rr * math.sin(th[i])
        P[i, :, 2] = SAT['zc'] + hh[i] * cz
    V = P.reshape(-1, 3) * 0.001
    faces = []
    for i in range(n - 1):
        for j in range(m):
            a, b = i * m + j, i * m + (j + 1) % m
            faces.append((a, a + m, b + m, b))
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], faces); me.update(); me.shade_smooth()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

# ---------------------------------------------------------------- materiales
def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    return m

def principled(name, color, rough, spec=0.3, sss=0.0, sheen=0.0, emis=None, emis_str=0.0, bump=0.0):
    m = new_mat(name); nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = spec
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.7, 0.5)
        b.inputs['Subsurface Scale'].default_value = 0.002
    if sheen:
        b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = 0.6
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1); b.inputs['Emission Strength'].default_value = emis_str
    if bump:
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 2600.0
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], tex.inputs['Vector'])
        bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = bump; bn.inputs['Distance'].default_value = 0.00002
        nt.links.new(tex.outputs['Fac'], bn.inputs['Height']); nt.links.new(bn.outputs['Normal'], b.inputs['Normal'])
    return m, b

def body_material():
    m, b = principled('M_PalV5_Body', srgb(COL['Body']), 0.62, spec=0.28, sss=0.08, bump=0.2)
    nt = m.node_tree
    ac = nt.nodes.new('ShaderNodeAttribute'); ac.attribute_name = 'Col'
    nt.links.new(ac.outputs['Color'], b.inputs['Base Color'])
    ag = nt.nodes.new('ShaderNodeAttribute'); ag.attribute_name = 'Glow'
    aa = nt.nodes.new('ShaderNodeAttribute'); aa.attribute_name = 'Ang'
    sw = nt.nodes.new('ShaderNodeValue'); sw.name = 'SWEEP'; sw.outputs[0].default_value = 1.2
    gg = nt.nodes.new('ShaderNodeValue'); gg.name = 'GLOW_GAIN'; gg.outputs[0].default_value = 4.0
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    nt.links.new(sw.outputs[0], sub.inputs[0]); nt.links.new(aa.outputs['Fac'], sub.inputs[1])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 0.04; dv.use_clamp = True
    nt.links.new(sub.outputs[0], dv.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
    nt.links.new(ag.outputs['Fac'], m1.inputs[0]); nt.links.new(dv.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(gg.outputs[0], m2.inputs[1])
    b.inputs['Emission Color'].default_value = (*srgb(COL['Light']), 1)
    nt.links.new(m2.outputs[0], b.inputs['Emission Strength'])
    lab = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T_PaletteF_Labels.png'))
    if os.path.exists(lab):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
        mp.inputs['Scale'].default_value = (1 / 0.35, 1 / 0.22, 1)
        mp.inputs['Location'].default_value = (0.160 / 0.35, 0.110 / 0.22, 0)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(lab); im.extension = 'CLIP'
        im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], sp.inputs[0])
        up = nt.nodes.new('ShaderNodeMapRange'); up.inputs['From Min'].default_value = 0.8; up.inputs['From Max'].default_value = 0.95
        nt.links.new(sp.outputs['Z'], up.inputs['Value'])
        sr = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs['Color'], sr.inputs[0])
        mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'
        nt.links.new(sr.outputs[0], mk.inputs[0]); nt.links.new(up.outputs['Result'], mk.inputs[1])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.name = 'LABEL_MIX'
        nt.links.new(ac.outputs['Color'], mix.inputs['A'])
        mix.inputs['B'].default_value = (*srgb('#7F8BA8'), 1)
        nt.links.new(mk.outputs[0], mix.inputs['Factor'])
        nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    return m, b, ac

def decal_material(name, color, tex_path, size_u, size_v, rot_deg, glow=0.0):
    """Color + tinta blanca proyectada desde arriba en coordenadas de objeto (solo en la cara de arriba)."""
    m, b = principled(name, srgb(color), 0.72, spec=0.22, sheen=0.25, bump=0.12)
    nt = m.node_tree
    if tex_path and os.path.exists(tex_path):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
        mp.inputs['Scale'].default_value = (1.0 / (size_u * 0.001), 1.0 / (size_v * 0.001), 1.0)
        mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
        mp.inputs['Location'].default_value = (0.5, 0.5, 0)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex_path); im.extension = 'CLIP'
        im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], sp.inputs[0])
        upm = nt.nodes.new('ShaderNodeMapRange'); upm.inputs['From Min'].default_value = 0.75; upm.inputs['From Max'].default_value = 0.95
        nt.links.new(sp.outputs['Z'], upm.inputs['Value'])
        sr = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs['Color'], sr.inputs[0])
        mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'
        nt.links.new(sr.outputs[0], mk.inputs[0]); nt.links.new(upm.outputs['Result'], mk.inputs[1])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        mix.inputs['A'].default_value = (*srgb(color), 1); mix.inputs['B'].default_value = (0.92, 0.93, 0.95, 1)
        nt.links.new(mk.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
        b.inputs['Emission Color'].default_value = (1, 1, 1, 1)
        em = nt.nodes.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = 0.35 + glow
        nt.links.new(mk.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], b.inputs['Emission Strength'])
    elif glow:
        b.inputs['Emission Color'].default_value = (*srgb(color), 1); b.inputs['Emission Strength'].default_value = glow
    return m, b

# ---------------------------------------------------------------- escena
def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()

def area(name, loc, size, energy, color):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    ob = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; look_at(ob, (0, 0, 0.01))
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

def back(p, k):
    q = p - 1.0
    return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2

def cut_body(src, plane_co, plane_no, keep_pos, name, gap_mat):
    bm = bmesh.new(); bm.from_mesh(src.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=plane_co, plane_no=plane_no,
                           clear_inner=keep_pos, clear_outer=not keep_pos)
    bnd = [e for e in bm.edges if e.is_boundary]
    fr = bmesh.ops.holes_fill(bm, edges=bnd, sides=0)
    for f in fr['faces']:
        f.material_index = 1; f.smooth = False
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for mm in src.data.materials:
        me.materials.append(mm)
    if len(me.materials) < 2:
        me.materials.append(gap_mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences
        pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        REPORT['gpu_error'] = repr(ex)
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.view_settings.view_transform = 'AgX'
    t0 = time.time()
    keys = key_layout()
    root = bpy.data.objects.new('PALETTE', None); sc.collection.objects.link(root)
    m_body, b_body, a_body = body_material()
    m_gap, _ = principled('M_PalV5_Gap', srgb(COL['Gap']), 0.9, spec=0.1)
    m_band, _ = principled('M_PalV5_Band', srgb(COL['Band']), 0.8, spec=0.2, sheen=0.35, bump=0.12)
    m_knob, _ = principled('M_PalV5_Knob', srgb(COL['Body']), 0.62, spec=0.3, sss=0.1, bump=0.2)
    body = build_body(keys)
    body.data.materials.append(m_body); body.data.materials.append(m_gap)
    body.parent = root
    parts = {'body': body}
    # teclas
    Rk = R_super(KEY['hx'], KEY['hy'], KEY['n'])
    for kk in keys:
        nm = f"SM_PaletteF_{'Color' if kk['kind'] == 'color' else 'Brush'}{kk['idx']}_SC"
        ob = pebble(nm, Rk, KEY['zE'], KEY['Htop'], KEY['ptop'], KEY['zB'], KEY['rBot'])
        if kk['kind'] == 'color':
            mt, _ = principled(f'M_PalF_{nm}', srgb(kk['col']), 0.7, spec=0.22, sheen=0.2, bump=0.12,
                               emis=srgb(kk['col']) if kk['sel'] else None, emis_str=0.35 if kk['sel'] else 0.0)
        else:
            mt, _ = decal_material(f'M_PalF_{nm}', kk['col'], os.path.join(ICONS, f"icon_{kk['icon']}.png"), 22.0, 22.0, -45.0,
                                   glow=0.4 if kk['sel'] else 0.0)
        ob.data.materials.append(mt); ob.data.materials.append(m_gap)
        zz = kk['zsurf'] + (KEY['lift'] if kk['sel'] else 0.0)
        ob.location = (kk['c'][0] * 0.001, kk['c'][1] * 0.001, zz * 0.001)
        ob.rotation_euler = (0, 0, kk['rot'])
        ob.parent = root
        kk['ob'] = ob
    # visor: lente lechosa con el color elegido y el ícono del pincel elegido
    lens = pebble('SM_PaletteF_Viewer_SC', R_super(LENS['hx'], LENS['hy'], LENS['n']), 1.5, 7.0, 2.0, KEY['zB'], 1.0, nth=260)
    lc = tuple(0.45 * a + 0.55 * c for a, c in zip(srgb(COL['Lens']), srgb(KEY_COLORS[SEL_COLOR])))
    lch = '#%02X%02X%02X' % tuple(int(255 * (v ** (1 / 2.2))) for v in lc)
    m_lens, _ = decal_material('M_PalF_Viewer', lch, os.path.join(ICONS, f'icon_{BRUSH_ICONS[SEL_BRUSH]}.png'), 46.0, 46.0, -45.0, glow=0.2)
    lens.data.materials.append(m_lens); lens.data.materials.append(m_gap)
    lens.location = (LENS['cx'] * 0.001, 0, zsurf(LENS['cx'], 0.0) * 0.001); lens.parent = root
    # borrar: un solo guijarro en la punta, sobre el lomo
    sats = []
    ob = pebble('SM_PaletteF_Erase_SC', R_super(ERASE['hx'], ERASE['hy'], 2.4), 1.5, 4.5, 2.2, KEY['zB'], 1.0)
    erase_tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'T_PaletteF_Erase.png')
    mt, _ = decal_material('M_PalF_Erase', COL['Grip'], os.path.normpath(erase_tex), 26.0, 6.5, 0.0)
    ob.data.materials.append(mt); ob.data.materials.append(m_gap)
    ob.location = (ERASE['x'] * 0.001, 0.0, zsurf(ERASE['x'], 0.0) * 0.001)
    ob.parent = root
    sats.append(ob)
    # perilla del grosor, dentro del canal
    knob = pebble('SM_PaletteF_Knob_SC', R_super(KNOB['r'], KNOB['r'], 2.2), 1.2, 3.5, 2.2, -2.5, 0.8)
    knob.data.materials.append(m_knob); knob.data.materials.append(m_gap)
    kx = CHAN['x0'] + 6 + (CHAN['x1'] - CHAN['x0'] - 12) * THICK
    ks = 0.6 + 0.9 * THICK
    knob.location = (kx * 0.001, 0, zsurf(kx, 0.0) * 0.001); knob.scale = (ks, ks, ks); knob.parent = root
    REPORT['build_s'] = round(time.time() - t0, 1)
    # luces y cámara
    world('#3F4451', '#9AA3BD', 0.16)
    lights = [area('KEY', (-1.1, -0.9, 1.2), 1.2, 75, (1.0, 0.975, 0.95)),
              area('FILL', (1.2, -0.7, 0.3), 1.5, 16, (0.8, 0.86, 1.0)),
              area('RIM', (0.4, 1.3, 0.7), 1.0, 60, (0.9, 0.93, 1.0))]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    views = {
        '1': ('tres_cuartos', (0.0, -0.95, 0.75), (0.012, 0.0, 0.004), 85),
        '2': ('desde_arriba', (0.012, -0.03, 1.25), (0.012, 0.0, 0.0), 85),
        '3': ('perfil', (0.0, -1.4, 0.06), (0.012, 0.0, 0.012), 115),
        '4': ('detalle', (-0.13, -0.34, 0.25), (-0.045, 0.0, 0.016), 85),
        '5': ('sin_luz', (0.0, -0.95, 0.75), (0.012, 0.0, 0.004), 85),
    }
    if os.environ.get('PAL_ANIM'):
        VIEWS = []
        fps = int(os.environ.get('PAL_FPS', '30'))
        rx, ry = [int(v) for v in os.environ.get('PAL_RES', '640x480').split('x')]
        sc.render.resolution_x, sc.render.resolution_y = rx, ry
        nm, loc, tgt, lens_mm = views['1']
        cam.location = loc; look_at(cam, tgt); cd.lens = lens_mm
        sm = B['seam']
        pn = Vector((-sm['tx'], -sm['ty'], 1.0)).normalized()
        base = cut_body(body, Vector((0, 0, sm['z0'] / 1000.0)), pn, False, 'PIECE_BodyBase', m_gap)
        topb = cut_body(body, Vector((0, 0, sm['z0'] / 1000.0)), pn, True, 'PIECE_BodyTop', m_gap)
        body.hide_render = True
        for o in (base, topb):
            o.parent = root
            me = o.data
            co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); c = co.reshape(-1, 3).mean(0)
            me.transform(Matrix.Translation(Vector(tuple(-c)))); o.location = Vector(tuple(c))
        R = math.radians
        specs = [dict(ob=base, t0=0.00, t1=0.40, off=(0, 0, -0.03), rot=(0, 0, R(-20)), sk=1.1),
                 dict(ob=topb, t0=0.08, t1=0.50, off=(0, 0, 0.05), rot=(0, 0, R(25)), sk=1.1)]
        specs.append(dict(ob=sats[0], t0=0.38, t1=0.70, off=(0, 0, 0.05), rot=(0, 0, R(90)), sk=1.35))
        for kk in keys:
            st = 0.50 + 0.07 * kk['idx'] + (0.035 if kk['kind'] == 'brush' else 0.0)
            specs.append(dict(ob=kk['ob'], t0=st, t1=st + 0.32, off=(0, 0, 0.06),
                              rot=(0, 0, R(80 if kk['kind'] == 'color' else -80)), sk=1.35))
        kx0 = (CHAN['x0'] + 6) * 0.001
        specs.append(dict(ob=knob, t0=0.85, t1=1.30, off=(kx0 - knob.location.x, 0, 0.004), rot=(0, 0, R(-180)), sk=1.2))
        specs.append(dict(ob=lens, t0=1.00, t1=1.40, off=(0, 0, -0.012), rot=(0, 0, R(-50)), sk=1.3))
        for sp in specs:
            o = sp['ob']
            sp['home_loc'] = Vector(o.location); sp['home_rot'] = Euler(o.rotation_euler); sp['home_scl'] = Vector(o.scale)
        swn = m_body.node_tree.nodes['SWEEP']
        outdir = os.path.join(OUT, 'armado'); os.makedirs(outdir, exist_ok=True)
        nfr = int(round(1.5 * fps))
        for fi in range(1, nfr + 1):
            t = fi / fps
            for sp in specs:
                p = min(1.0, max(0.0, (t - sp['t0']) / (sp['t1'] - sp['t0'])))
                o = sp['ob']
                if p <= 0.0:
                    o.hide_render = True; continue
                o.hide_render = False
                s_ = max(0.0, back(p, sp['sk'] - 0.05))
                q = back(p, 0.5); r = back(p, 0.9)
                o.location = sp['home_loc'] + Vector(sp['off']) * (1.0 - q)
                o.rotation_euler = Euler(tuple(h + a * (1.0 - r) for h, a in zip(sp['home_rot'], sp['rot'])))
                o.scale = sp['home_scl'] * s_
            e = max(0.0, min(1.0, (t - 0.38) / 0.62))
            swn.outputs[0].default_value = -0.05 + 1.15 * e
            sc.render.filepath = os.path.join(outdir, f'arma_{fi:03d}.png')
            bpy.ops.render.render(write_still=True)
        REPORT['frames'] = nfr
    for k in VIEWS:
        nm, loc, tgt, lens_mm = views[k]
        cam.location = loc; look_at(cam, tgt); cd.lens = lens_mm
        if k == '5':
            for L in lights:
                L.hide_render = True
            world('#3F4451', '#000000', 0.0)
            for mt in bpy.data.materials:
                if not mt.node_tree:
                    continue
                bb = next((n for n in mt.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if bb is None:
                    continue
                if mt is m_body:
                    lm = mt.node_tree.nodes.get('LABEL_MIX')
                    mt.node_tree.links.new(lm.outputs['Result'] if lm else a_body.outputs['Color'], bb.inputs['Emission Color'])
                    for l in list(bb.inputs['Emission Strength'].links):
                        mt.node_tree.links.remove(l)
                    bb.inputs['Emission Strength'].default_value = 1.0
                else:
                    src = bb.inputs['Base Color']
                    if src.links:
                        mt.node_tree.links.new(src.links[0].from_socket, bb.inputs['Emission Color'])
                    else:
                        bb.inputs['Emission Color'].default_value = src.default_value
                    for l in list(bb.inputs['Emission Strength'].links):
                        mt.node_tree.links.remove(l)
                    bb.inputs['Emission Strength'].default_value = 1.0
        p = os.path.join(OUT, f'paleta_flujo_{k}_{nm}.png'); sc.render.filepath = p
        t1 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'PaletteFlujo.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('PAL_REPORT ' + json.dumps(REPORT))
