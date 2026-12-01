# gen_palette_plato.py — PROPUESTA 4 (2026-11-22): la paleta como PLATO ESCULPIDO + piezas y líneas del sensor.
# Referencias de Beltrán: platos de cerámica en triángulo suave con un cuenco descentrado de borde barrido, y un plato
# con una meseta que emerge con un valle esculpido. Más su pedido: "seguir la dirección del sensor de Breath, con piezas
# y líneas que marcan la geometría, que no se vea todo plano"; se elige TOCANDO; el visor NO debe parecer un botón.
#   PLATO    una superficie continua (triángulo suave, canto fino), estrato inclinado en el canto (blanco / azul pálido)
#            y tres juntas curvas oscuras que la parten en piezas, una por grupo.
#   MESETAS  cada elemento emerge del plato con un valle barrido (más hondo hacia el canto); arriba, un COJÍN encastrado
#            (otra pieza, otro tono) con la hendidura de luz alrededor. Colores izq., pinceles der., tamaños abajo
#            (crecen), borrador en la punta. El elegido sube y su anillo brilla más.
#   VISOR    un cuenco descentrado con el borde levantado del lado de afuera: pantalla cóncava con el color y el
#            pincel elegidos y un anillo de luz. No sobresale: se lee como ventana.
# Uso: blender --background --factory-startup --python gen_palette_plato.py -- <dir_salida> <muestras> <vistas>
import bpy, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 96
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5']
RES = (1400, 1050)
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plato_layout as LY
ICONS = os.path.normpath(os.path.join(HERE, '..', '..', 'DrawPalette'))
TEXDIR = os.path.normpath(os.path.join(HERE, '..'))
REPORT = {}

PLATE = dict(zE=5.0, Htop=10.0, ptop=2.0, zUnder=2.0, rEdge=2.4,
             seam=dict(z0=3.4, tx=0.010, ty=-0.008, w=0.7, d=0.55))
PED = dict(H=4.0, f0=1.0, f1=9.0, rim=2.2, gap=1.2, socketD=3.6, valleyD=1.5, valleyOff=12.0, valleyW=5.0)
CUSH = dict(zE=2.6, Htop=5.0, ptop=2.0, zB=-3.0, rBot=0.8, lift=3.0)
SEAM = dict(w=1.3, d=0.7, off=9.0)
KEY_COLORS = ['#C9876A', '#D6B36A', '#93B096', '#7F9DCB']
BRUSH_ICONS = ['TaperedMarker', 'OilPaint', 'Light', 'WetPaint']
SEL = dict(color=2, brush=1, size=2)
COL = dict(Body='#EEEBE6', Band='#B3C2E6', Gap='#2E3446', Light='#A9C1FF', Grip='#9DAACB', Lens='#DCE4F4', Pale='#E2E6EF')
NTH = 1080
ITEMS = LY.layout()
VW = LY.VIEW

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)

def box(x, c, hw, e):
    return ss(c - hw - e, c - hw + e, x) - ss(c + hw - e, c + hw + e, x)

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

TH = np.linspace(0, 2 * np.pi, NTH, endpoint=False)
RT = np.array([LY.R(t) for t in TH])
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

def grid_mesh(name, P, Fm, attrs=None, nth=None):
    nth = nth or P.shape[1]
    M, NT = P.shape[0], P.shape[1]
    V = np.vstack([P[0, :1], P[1:M - 1].reshape(-1, 3), P[M - 1, :1]]) * 0.001
    last = len(V) - 1
    j = np.arange(NT); j1 = (j + 1) % NT
    faces = [(0, 1 + int(b), 1 + int(a)) for a, b in zip(j, j1)]
    fm = list(Fm[0])
    for i in range(1, M - 2):
        a = 1 + (i - 1) * NT; b = 1 + i * NT
        faces += list(zip((a + j).tolist(), (a + j1).tolist(), (b + j1).tolist(), (b + j).tolist()))
        fm += list(Fm[i])
    a = 1 + (M - 3) * NT
    faces += [(a + int(x), a + int(y), last) for x, y in zip(j, j1)]
    fm += list(Fm[M - 2])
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
        for an, arr in attrs.items():
            if arr.ndim == 3:
                flat = np.vstack([arr[0, :1], arr[1:M - 1].reshape(-1, arr.shape[-1]), arr[M - 1, :1]])
                at = me.color_attributes.new(an, 'FLOAT_COLOR', 'POINT')
                at.data.foreach_set('color', np.concatenate([flat, np.ones((len(flat), 1))], 1).astype(np.float32).ravel())
            else:
                flat = np.concatenate([arr[0, :1], arr[1:M - 1].ravel(), arr[M - 1, :1]])
                at = me.attributes.new(an, 'FLOAT', 'POINT')
                at.data.foreach_set('value', flat.astype(np.float32))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    REPORT.setdefault('meshes', {})[name] = len(faces)
    return ob

def cushion(name, rc, nth=200):
    u = np.linspace(0, np.pi / 2, 3000)
    rt = rc * np.sin(u) ** (2 / CUSH['ptop'])
    zt = CUSH['zE'] + CUSH['Htop'] * np.cos(u) ** (2 / CUSH['ptop'])
    tail = fillet_path([(rc, CUSH['zE']), (rc, CUSH['zB']), (0.0, CUSH['zB'])], [CUSH['rBot']])
    S, rho, z = dense(np.concatenate([rt, tail[1:, 0]]), np.concatenate([zt, tail[1:, 1]]), 0.05)
    ang = np.unwrap(np.arctan2(np.gradient(z), np.gradient(rho)))
    keep, last = [0], 0
    for i in range(1, len(S) - 1):
        cross = (z[i] < -0.15) != (z[i - 1] < -0.15)
        if cross or abs(ang[i] - ang[last]) > math.radians(2.0) or (S[i] - S[last]) > 0.6:
            keep.append(i); last = i
    keep.append(len(S) - 1)
    rho, z = rho[keep], z[keep]; rho[0] = 0; rho[-1] = 0
    th = np.linspace(0, 2 * np.pi, nth, endpoint=False)
    P = np.stack([rho[:, None] * np.cos(th)[None, :], rho[:, None] * np.sin(th)[None, :], np.repeat(z[:, None], nth, 1)], -1)
    zf = 0.5 * (z[:-1] + z[1:])
    Fm = np.where(zf[:, None] < -0.15, 1, 0) * np.ones((1, nth), dtype=int)
    return grid_mesh(name, P, Fm)

def seg_dist(X, Y, pts):
    """Distancia mínima de la grilla a una polilínea."""
    d = np.full(X.shape, 1e9)
    for k in range(len(pts) - 1):
        ax, ay = pts[k]; bx, by = pts[k + 1]
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy + 1e-12
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
        d = np.minimum(d, np.hypot(X - (ax + t * vx), Y - (ay + t * vy)))
    return d

def seam_curves():
    """Tres juntas curvas: del visor a las esquinas de abajo y del visor a la punta (por detrás del borrador)."""
    curves = []
    cx, cy = VW['cx'], VW['cy']
    for corner_deg, bend in ((210.0, 22.0), (330.0, -22.0), (90.0, 0.0)):
        t = math.radians(corner_deg)
        ex, ey = (LY.R(t) + 2.0) * math.cos(t), (LY.R(t) + 2.0) * math.sin(t)
        dx, dy = ex - cx, ey - cy
        dl = math.hypot(dx, dy)
        ux, uy = dx / dl, dy / dl
        # punto de partida: justo afuera del borde del cuenco, en esa dirección
        qq = ((abs(ux) / VW['hx']) ** 2.4 + (abs(uy) / VW['hy']) ** 2.4) ** (-1 / 2.4)
        sx, sy = cx + ux * (qq + 6.0), cy + uy * (qq + 6.0)
        mx, my = 0.5 * (sx + ex) - uy * bend, 0.5 * (sy + ey) + ux * bend
        pts = []
        for k in range(161):
            a = k / 160
            pts.append(((1 - a) ** 2 * sx + 2 * (1 - a) * a * mx + a * a * ex, (1 - a) ** 2 * sy + 2 * (1 - a) * a * my + a * a * ey))
        curves.append(pts)
    return curves

def build_plate():
    Rr = RREF
    u = np.linspace(0, np.pi / 2, 20000)
    rt = Rr * np.sin(u) ** (2 / PLATE['ptop'])
    zt = PLATE['zE'] + PLATE['Htop'] * np.cos(u) ** (2 / PLATE['ptop'])
    tail = fillet_path([(Rr, PLATE['zE']), (Rr, PLATE['zUnder']), (0.0, 0.0)], [PLATE['rEdge']])
    S, rho, z = dense(np.concatenate([rt, tail[1:, 0]]), np.concatenate([zt, tail[1:, 1]]), 0.05)
    s_eq = float(S[int(np.argmax(rho))])
    keep, last = [0], 0
    for i in range(1, len(S) - 1):
        step = 0.4 if S[i] < s_eq - 3 else (0.15 if z[i] > PLATE['zUnder'] - 0.3 else 1.5)
        if (S[i] - S[last]) >= step:
            keep.append(i); last = i
    keep.append(len(S) - 1)
    keep = np.array(keep)
    rho, z, top = rho[keep], z[keep], S[keep] < s_eq - 3
    o = ss(0.55 * Rr, 0.8 * Rr, rho)[:, None]
    rad = o * (RT[None, :] + rho[:, None] - Rr) + (1 - o) * rho[:, None] * RT[None, :] / Rr
    X = rad * np.cos(TH)[None, :]; Y = rad * np.sin(TH)[None, :]
    Z = np.repeat(z[:, None], NTH, 1).astype(float)
    M = len(rho)
    tm = (top[:, None] & (rho[:, None] < Rr - 3.5)).astype(float) * np.ones((1, NTH))
    H = np.zeros_like(Z)
    cG, cL, cB, cBa, cP = [np.array(srgb(COL[k])) for k in ('Gap', 'Light', 'Body', 'Band', 'Lens')]
    wGap = np.zeros_like(Z); wLight = np.zeros_like(Z); glow = np.zeros_like(Z)
    wScreen = np.zeros_like(Z)
    pedmask = np.zeros_like(Z)
    # mesetas con su valle barrido y el encastre del cojín
    for it in ITEMS:
        r = it['r']
        d = np.hypot(X - it['x'], Y - it['y'])
        phi = np.arctan2(Y - it['y'], X - it['x'])
        phio = math.atan2(it['y'] - VW['cy'], it['x'] - VW['cx'])
        A = 0.25 + 0.75 * (0.5 + 0.5 * np.cos(phi - phio))
        ped = PED['H'] * (1 - ss(r + PED['f0'], r + PED['f1'], d))
        val = -PED['valleyD'] * np.exp(-((d - (r + PED['valleyOff'])) / PED['valleyW']) ** 2) * A
        rs = r - PED['rim']
        rc = rs - PED['gap']
        sock = -PED['socketD'] * (1 - ss(rs - 0.2, rs + 0.6, d))
        H += ped + val + sock
        it['zbase'] = float(np.interp(0, [0], [0]))
        wall = np.clip((1 - ss(rs - 0.2, rs + 0.6, d)) - (1 - ss(rc - 0.6, rc, d)), 0, 1)
        ring = 1 - ss(rs - 0.5, rs - 0.1, d)
        sel = it['role'] in SEL and SEL[it['role']] == it['idx']
        wLight = np.maximum(wLight, ring)
        glow = np.maximum(glow, ring * (1.6 if sel else 0.6))
        wGap = np.maximum(wGap, wall * (1 - ring))
        pedmask = np.maximum(pedmask, 1 - ss(r + PED['f1'], r + PED['f1'] + 6, d))
        it['rc'] = rc
    # canal del tamaño de pincel: se ensancha de izquierda a derecha; la luz llena el fondo hasta la perilla
    T = LY.TRACK
    tp = np.array(LY.track_points(240))
    seglen = np.hypot(np.diff(tp[:, 0]), np.diff(tp[:, 1]))
    cum = np.concatenate([[0.0], np.cumsum(seglen)]); Ltot = cum[-1]
    dmin = np.full(X.shape, 1e9); sbest = np.zeros_like(X)
    for k in range(len(tp) - 1):
        ax, ay = tp[k]; bx, by = tp[k + 1]
        vx, vy = bx - ax, by - ay; L2 = vx * vx + vy * vy + 1e-12
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / L2, 0, 1)
        dk = np.hypot(X - (ax + t * vx), Y - (ay + t * vy))
        better = dk < dmin
        dmin = np.where(better, dk, dmin); sbest = np.where(better, (cum[k] + t * seglen[k]) / Ltot, sbest)
    wt = T['w0'] + (T['w1'] - T['w0']) * sbest
    trough = 1 - ss(wt - 1.2, wt + 1.2, dmin)
    H += -T['depth'] * trough
    floor = 1 - ss(wt - 2.4, wt - 1.4, dmin)
    fill = floor * (1 - ss(T['knob'] - 0.004, T['knob'] + 0.004, sbest))
    wLight = np.maximum(wLight, fill); glow = np.maximum(glow, fill * 0.9)
    wGap = np.maximum(wGap, np.clip(trough - floor, 0, 1))
    trackfloor = floor * (1 - fill)
    pedmask = np.maximum(pedmask, 1 - ss(wt + 3, wt + 9, dmin))
    ki = int(round(T['knob'] * (len(tp) - 1)))
    KNOB = dict(x=float(tp[ki][0]), y=float(tp[ki][1]))
    # cuenco del visor (borde levantado del lado de afuera)
    qv = ((np.abs(X - VW['cx']) / VW['hx']) ** 2.4 + (np.abs(Y - VW['cy']) / VW['hy']) ** 2.4) ** (1 / 2.4)
    dv = (qv - 1.0) * min(VW['hx'], VW['hy'])
    phv = np.arctan2(Y - VW['cy'], X - VW['cx'])
    dish = -VW['depth'] * np.clip(1 - qv ** 2, 0, 1) ** 0.8
    lip = (1.0 + VW['lip'] * (0.5 + 0.5 * np.cos(phv - math.radians(VW['lipdir']))) ** 1.5) * np.exp(-((dv - 3.0) / 3.8) ** 2)
    H += dish + lip
    scr = 1 - ss(0.90, 0.93, qv)
    bez = box(qv, 0.95, 0.017, 0.006)
    wScreen = scr
    wLight = np.maximum(wLight, bez); glow = np.maximum(glow, bez * 1.2)
    # junta de contorno: una curva de nivel alrededor del visor separa la pieza central del resto (se corta en las mesetas)
    seamg = box(dv, SEAM['off'], SEAM['w'] / 2, 0.3) * (1 - pedmask)
    H -= SEAM['d'] * seamg
    wGap = np.maximum(wGap, seamg)
    Z = Z + H * tm
    # estrato inclinado en el canto
    P = np.stack([X, Y, Z], -1)
    Ti = np.zeros_like(P); Ti[1:-1] = P[2:] - P[:-2]
    Tj = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    N = np.cross(Tj, Ti); N /= (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
    if np.mean(np.sum((P[1:-1] - np.array([0, 0, 6.0])) * N[1:-1], -1)) < 0:
        N = -N
    sm = PLATE['seam']
    side = 1 - tm
    fpl = Z - (sm['z0'] + sm['tx'] * X + sm['ty'] * Y)
    gv = np.array([-sm['tx'], -sm['ty'], 1.0])
    gt = gv[None, None, :] - np.sum(N * gv, -1, keepdims=True) * N
    dd = fpl / (np.linalg.norm(gt, axis=-1) + 1e-6)
    gs = box(dd, 0.0, sm['w'] / 2, 0.12) * side
    P = P + N * (-sm['d'] * gs)[..., None]
    below = (1 - ss(-0.3, 0.3, dd)) * side
    colr = cB[None, None, :] * (1 - below[..., None]) + cBa[None, None, :] * below[..., None]
    sc_col = np.array([0.35 * a + 0.65 * c for a, c in zip(srgb(COL['Lens']), srgb(KEY_COLORS[SEL['color']]))])
    colr = colr * (1 - wScreen[..., None] * tm[..., None]) + sc_col * (wScreen * tm)[..., None]
    colr = colr * (1 - (trackfloor * tm)[..., None]) + cBa * (trackfloor * tm)[..., None]
    glow = np.maximum(glow, wScreen * 0.3)
    wG = np.clip(np.maximum(wGap * tm, gs), 0, 1)
    colr = colr * (1 - wG[..., None]) + cG * wG[..., None]
    colr = colr * (1 - (wLight * tm)[..., None]) + cL * (wLight * tm)[..., None]
    flow = (Y.max() - Y) / (Y.max() - Y.min())
    Fm = np.zeros((M - 1, NTH), dtype=int)
    ob = grid_mesh('SM_PalettePlato_Plate_SC', P, Fm, {'Col': colr, 'Glow': glow * tm, 'Flow': flow})
    # altura de la cima de cada meseta (para apoyar el cojín)
    Zs = (np.repeat(z[:, None], NTH, 1) + (H * tm))
    for it in ITEMS:
        dc = (X - it['x']) ** 2 + (Y - it['y']) ** 2
        msk = top[:, None] & np.ones((1, NTH), bool)
        i = np.argmin(np.where(msk, dc, 1e12))
        zi = float(np.repeat(z[:, None], NTH, 1).ravel()[i]) + PED['H']
        it['ztop'] = zi
    dc = (X - KNOB['x']) ** 2 + (Y - KNOB['y']) ** 2
    i = np.argmin(np.where(top[:, None] & np.ones((1, NTH), bool), dc, 1e12))
    KNOB['z'] = float(np.repeat(z[:, None], NTH, 1).ravel()[i])
    REPORT['knob'] = KNOB
    REPORT['size_mm'] = [round(float(X.max() - X.min()), 1), round(float(Y.max() - Y.min()), 1)]
    REPORT['rows'] = M
    return ob, KNOB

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

def add_decal(m, b, base_hex, tex_path, size_u, size_v, rot_deg, ink='#F2F4F8', ink_glow=0.35, up_min=0.6, channel=0, loc=(0.5, 0.5)):
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
    mp.inputs['Scale'].default_value = (1.0 / (size_u * 0.001), 1.0 / (size_v * 0.001), 1.0)
    mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot_deg))
    mp.inputs['Location'].default_value = (loc[0], loc[1], 0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex_path); im.extension = 'CLIP'
    im.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], sp.inputs[0])
    upm = nt.nodes.new('ShaderNodeMapRange'); upm.inputs['From Min'].default_value = up_min; upm.inputs['From Max'].default_value = up_min + 0.2
    nt.links.new(sp.outputs['Z'], upm.inputs['Value'])
    sr = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs['Color'], sr.inputs[0])
    mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'
    nt.links.new(sr.outputs[channel], mk.inputs[0]); nt.links.new(upm.outputs['Result'], mk.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.name = 'DECAL_MIX'
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if src is not None:
        nt.links.new(src, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = (*srgb(base_hex), 1)
    mix.inputs['B'].default_value = (*srgb(ink), 1)
    nt.links.new(mk.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    if ink_glow > 0:
        b.inputs['Emission Color'].default_value = (*srgb(ink), 1)
        em = nt.nodes.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = ink_glow
        nt.links.new(mk.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], b.inputs['Emission Strength'])
    return mix

def plate_material():
    m, b = principled('M_PalP_Plate', srgb(COL['Body']), 0.62, spec=0.28, sss=0.08, bump=0.2)
    nt = m.node_tree
    ac = nt.nodes.new('ShaderNodeAttribute'); ac.attribute_name = 'Col'
    nt.links.new(ac.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(ac.outputs['Color'], b.inputs['Emission Color'])
    ag = nt.nodes.new('ShaderNodeAttribute'); ag.attribute_name = 'Glow'
    af = nt.nodes.new('ShaderNodeAttribute'); af.attribute_name = 'Flow'
    sw = nt.nodes.new('ShaderNodeValue'); sw.name = 'SWEEP'; sw.outputs[0].default_value = 1.2
    gg = nt.nodes.new('ShaderNodeValue'); gg.name = 'GLOW_GAIN'; gg.outputs[0].default_value = 3.0
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    nt.links.new(sw.outputs[0], sub.inputs[0]); nt.links.new(af.outputs['Fac'], sub.inputs[1])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 0.05; dv.use_clamp = True
    nt.links.new(sub.outputs[0], dv.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
    nt.links.new(ag.outputs['Fac'], m1.inputs[0]); nt.links.new(dv.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(gg.outputs[0], m2.inputs[1])
    nt.links.new(m2.outputs[0], b.inputs['Emission Strength'])
    ink = os.path.join(TEXDIR, 'T_PalettePlato_Ink.png')
    if os.path.exists(ink):
        # lámina en planta: x -160..160, y -145..155 mm; canal G = nombres (tinta gris)
        mix = add_decal(m, b, COL['Body'], ink, 320.0, 300.0, 0.0, ink='#5E6A88', ink_glow=0.0, up_min=0.7, channel=1,
                        loc=(160.0 / 320.0, 145.0 / 300.0))
        add_decal(m, b, COL['Body'], ink, 320.0, 300.0, 0.0, ink='#F4F6FA', ink_glow=0.6, up_min=0.5, channel=0,
                  loc=(160.0 / 320.0, 145.0 / 300.0))
    return m, b, ac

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
    root = bpy.data.objects.new('PALETTE', None); sc.collection.objects.link(root)
    m_plate, b_plate, a_plate = plate_material()
    m_gap, _ = principled('M_PalP_Gap', srgb(COL['Gap']), 0.9, spec=0.1)
    plate, KNOB = build_plate(); plate.data.materials.append(m_plate); plate.parent = root
    kob = cushion('SM_PalettePlato_ScaleKnob_SC', LY.TRACK['knob_r'])
    m_kn, b_kn = principled('M_PalP_Knob', srgb(COL['Pale']), 0.7, spec=0.22, sheen=0.2, bump=0.12)
    kd = (3.0 + 7.0 * LY.TRACK['knob']) / 0.8
    add_decal(m_kn, b_kn, COL['Pale'], os.path.join(TEXDIR, 'T_PaletteM_Dot.png'), kd, kd, 0.0, ink='#7F8BA8', ink_glow=0.0)
    kob.data.materials.append(m_kn); kob.data.materials.append(m_gap)
    kob.location = (KNOB['x'] * 0.001, KNOB['y'] * 0.001, KNOB['z'] * 0.001); kob.parent = root
    for it in ITEMS:
        role, idx = it['role'], it['idx']
        nm = f'SM_PalettePlato_{role.capitalize()}{idx}_SC'
        ob = cushion(nm, it['rc'])
        sel = role in SEL and SEL[role] == idx
        if role == 'color':
            mt, bb = principled(f'M_PalP_{nm}', srgb(KEY_COLORS[idx]), 0.7, spec=0.22, sheen=0.2, bump=0.12,
                                emis=srgb(KEY_COLORS[idx]) if sel else None, emis_str=0.3 if sel else 0.0)
        elif role == 'brush':
            mt, bb = principled(f'M_PalP_{nm}', srgb(COL['Grip']), 0.72, spec=0.22, sheen=0.25, bump=0.12)
            add_decal(mt, bb, COL['Grip'], os.path.join(ICONS, f'icon_{BRUSH_ICONS[idx]}.png'), 2 * it['rc'] * 0.78, 2 * it['rc'] * 0.78, -45.0,
                      ink_glow=0.35 + (0.4 if sel else 0.0))
        elif role == 'erase':
            mt, bb = principled(f'M_PalP_{nm}', srgb(COL['Grip']), 0.72, spec=0.22, sheen=0.25, bump=0.12)
            add_decal(mt, bb, COL['Grip'], os.path.join(TEXDIR, 'T_PaletteF_Erase.png'), 2 * it['rc'] * 0.9, 2 * it['rc'] * 0.225, 0.0, ink_glow=0.5)
        else:
            mt, bb = principled(f'M_PalP_{nm}', srgb(COL['Pale']), 0.7, spec=0.22, sheen=0.2, bump=0.12)
            dsz = LY.SIZE_DOT[idx] / 0.8
            add_decal(mt, bb, COL['Pale'], os.path.join(TEXDIR, 'T_PaletteM_Dot.png'), dsz, dsz, 0.0, ink='#7F8BA8', ink_glow=0.0)
        ob.data.materials.append(mt); ob.data.materials.append(m_gap)
        ob.location = (it['x'] * 0.001, it['y'] * 0.001, (it['ztop'] + (CUSH['lift'] if sel else 0.0)) * 0.001)
        ob.parent = root
        it['ob'] = ob
    REPORT['build_s'] = round(time.time() - t0, 1)
    world('#3F4451', '#9AA3BD', 0.16)
    lights = [area('KEY', (-1.1, -0.9, 1.2), 1.2, 75, (1.0, 0.975, 0.95)),
              area('FILL', (1.2, -0.7, 0.3), 1.5, 16, (0.8, 0.86, 1.0)),
              area('RIM', (0.4, 1.3, 0.7), 1.0, 60, (0.9, 0.93, 1.0))]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    views = {
        '1': ('tres_cuartos', (0.0, -0.95, 0.80), (0.0, 0.004, 0.006), 80),
        '2': ('desde_arriba', (0.0, -0.03, 1.3), (0.0, 0.004, 0.0), 80),
        '3': ('perfil', (0.0, -1.45, 0.08), (0.0, 0.0, 0.010), 110),
        '4': ('detalle', (-0.20, -0.30, 0.22), (-0.085, 0.03, 0.016), 85),
        '5': ('sin_luz', (0.0, -0.95, 0.80), (0.0, 0.004, 0.006), 80),
    }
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
                src = bb.inputs['Base Color']
                if src.links:
                    mt.node_tree.links.new(src.links[0].from_socket, bb.inputs['Emission Color'])
                else:
                    bb.inputs['Emission Color'].default_value = src.default_value
                for l in list(bb.inputs['Emission Strength'].links):
                    mt.node_tree.links.remove(l)
                bb.inputs['Emission Strength'].default_value = 1.0
        p = os.path.join(OUT, f'paleta_plato_{k}_{nm}.png'); sc.render.filepath = p
        t1 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'PalettePlato.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('PAL_REPORT ' + json.dumps(REPORT))
