# gen_palette_mosaic.py — PROPUESTA 3 (2026-11-21): la paleta como MOSAICO de piezas que se aprietan.
# Pedido de Beltrán sobre el layout "flujo": "se ve difícil de usar; se elige TOCANDO; el slider del tamaño será un
# infierno; poco orgánico; el visor parece un botón; cada cosa debe invitar a apretarla; que los elementos tomen forma
# y se distribuyan de manera orgánica según la forma de la paleta".
#   CUERPO   bandeja-piedra: borde blanco (con los nombres impresos) + fondo luminoso (la luz corre entre las piezas)
#   PIEZAS   celdas de un Voronoi PONDERADO (bordes curvos) dentro de la bandeja, cada una un cojín mullido:
#            4 colores (arriba) · 4 pinceles (abajo) · borrador (punta angosta) · 4 tamaños de pincel (lo ancho,
#            crecen con la piedra; un punto impreso de diámetro creciente)
#   VISOR    hundido: un cuenco con marco (pantalla cóncava) con el color y el pincel elegidos. No sobresale.
# Uso: blender --background --factory-startup --python gen_palette_mosaic.py -- <dir_salida> <muestras> <vistas>
import bpy, bmesh, sys, math, os, json, time, traceback
import numpy as np
from mathutils import Vector, Euler, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.join(os.path.dirname(__file__), '..', 'renders')
SAMPLES = int(argv[1]) if len(argv) > 1 else 96
VIEWS = argv[2].split(',') if len(argv) > 2 else ['1', '2', '3', '4', '5']
RES = (1400, 1050)
os.makedirs(OUT, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
ICONS = os.path.normpath(os.path.join(HERE, '..', '..', 'DrawPalette'))
TEXDIR = os.path.normpath(os.path.join(HERE, '..'))
REPORT = {}

B = dict(a=160.0, b=112.0, n=2.3, egg=0.07,
         zBotR=8.0, zFloor=12.0, zRim=18.0, rim=15.0, rimOuterR=6.0,
         seam=dict(z0=7.0, tx=0.012, ty=-0.010, w=0.8, d=0.7))
GAP = 3.2                    # luz entre piezas
VIEW = dict(cx=-5.0, hx=60.0, hy=36.0, n=2.4)
SEEDS = [  # (x, y, peso, rol, índice)
    (-78, 62, 1.0, 'color', 0), (-28, 72, 1.0, 'color', 1), (22, 72, 1.0, 'color', 2), (70, 60, 1.0, 'color', 3),
    (-78, -62, 1.0, 'brush', 0), (-28, -72, 1.0, 'brush', 1), (22, -72, 1.0, 'brush', 2), (70, -60, 1.0, 'brush', 3),
    (-124, 0, 1.0, 'erase', 0),
    (106, 40, 0.80, 'size', 0), (128, 14, 0.90, 'size', 1), (130, -14, 1.00, 'size', 2), (110, -42, 1.12, 'size', 3),
]
KEY_COLORS = ['#C9876A', '#D6B36A', '#93B096', '#7F9DCB']
BRUSH_ICONS = ['TaperedMarker', 'OilPaint', 'Light', 'WetPaint']
SIZE_DOTS = [4.0, 7.5, 11.0, 15.0]
SEL = dict(color=2, brush=1, size=2)
PIL = dict(zE=1.5, Htop=6.0, ptop=2.2, zB=-5.2, rBot=1.2, lift=4.0)
COL = dict(Body='#EEEBE6', Band='#B3C2E6', Gap='#2E3446', Light='#A9C1FF', Grip='#9DAACB', Lens='#DCE4F4', Pale='#E2E6EF')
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
        if r <= 0 or phi < 1e-4:
            out.append(p1); continue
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

def decimate(rho, z, S, tags, maxstep=0.8, ang_deg=1.5):
    ang = np.unwrap(np.arctan2(np.gradient(z), np.gradient(rho)))
    keep, last = [0], 0
    for i in range(1, len(S) - 1):
        if tags[i] != tags[i - 1] or tags[i + 1] != tags[i] or abs(ang[i] - ang[last]) > math.radians(ang_deg) or (S[i] - S[last]) > maxstep:
            keep.append(i); last = i
    keep.append(len(S) - 1)
    return np.array(keep)

def grid_mesh(name, P, Fm, attrs=None):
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
        for an, (kind, arr) in attrs.items():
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

def profile_mesh(name, Rfun, pts, radii, slot_fn, nth=220, maxstep=0.7):
    """Barrido de un perfil (rho, z) alrededor de un contorno orgánico Rfun(θ). slot_fn(rho_norm, z) -> slot por fila."""
    th = np.linspace(0, 2 * np.pi, nth, endpoint=False)
    Rt = Rfun(th); Rr = float(np.mean(Rt))
    pts = [(p[0] * Rr if isinstance(p[0], float) and p[0] <= 1.0001 and p[2:] == ('n',) else p[0], p[1]) if len(p) > 2 else p for p in pts]
    path = fillet_path(pts, radii)
    S, rho, z = dense(path[:, 0], path[:, 1], 0.05)
    tags = np.array([slot_fn(r / Rr, zz) for r, zz in zip(rho, z)])
    keep = decimate(rho, z, S, tags, maxstep)
    rho, z = rho[keep], z[keep]
    rho[0] = 0.0; rho[-1] = 0.0
    o = ss(0.45 * Rr, 0.85 * Rr, rho)[:, None]
    rad = o * (Rt[None, :] + rho[:, None] - Rr) + (1 - o) * rho[:, None] * Rt[None, :] / Rr
    P = np.stack([rad * np.cos(th)[None, :], rad * np.sin(th)[None, :], np.repeat(z[:, None], nth, 1)], -1)
    segt = np.array([slot_fn(0.5 * (rho[k] + rho[k + 1]) / Rr, 0.5 * (z[k] + z[k + 1])) for k in range(len(rho) - 1)])
    Fm = segt[:, None] * np.ones((1, nth), dtype=int)
    global NTH
    keepN = NTH
    try:
        NTH = nth
        return grid_mesh(name, P, Fm), Rr
    finally:
        NTH = keepN

def pillow(name, Rfun, nth=220):
    Rr = float(np.mean(Rfun(np.linspace(0, 2 * np.pi, 360, endpoint=False))))
    u = np.linspace(0, np.pi / 2, 3000)
    rt = Rr * np.sin(u) ** (2 / PIL['ptop'])
    zt = PIL['zE'] + PIL['Htop'] * np.cos(u) ** (2 / PIL['ptop'])
    tail = fillet_path([(Rr, PIL['zE']), (Rr, PIL['zB']), (0.0, PIL['zB'])], [PIL['rBot']])
    pts = [(float(a), float(b)) for a, b in zip(np.concatenate([rt, tail[1:, 0]]), np.concatenate([zt, tail[1:, 1]]))]
    # perfil ya muestreado: pasarlo como polilínea sin filetes
    th = np.linspace(0, 2 * np.pi, nth, endpoint=False)
    Rt = Rfun(th)
    S, rho, z = dense(np.array([p[0] for p in pts]), np.array([p[1] for p in pts]), 0.05)
    tags = (z < -0.15).astype(int)
    keep = decimate(rho, z, S, tags, 0.7, 2.0)
    rho, z = rho[keep], z[keep]; rho[0] = 0.0; rho[-1] = 0.0
    o = ss(0.5 * Rr, 0.88 * Rr, rho)[:, None]
    rad = o * (Rt[None, :] + rho[:, None] - Rr) + (1 - o) * rho[:, None] * Rt[None, :] / Rr
    P = np.stack([rad * np.cos(th)[None, :], rad * np.sin(th)[None, :], np.repeat(z[:, None], nth, 1)], -1)
    zf = 0.5 * (z[:-1] + z[1:])
    Fm = np.where(zf[:, None] < -0.15, 1, 0) * np.ones((1, nth), dtype=int)
    global NTH
    keepN = NTH
    try:
        NTH = nth
        return grid_mesh(name, P, Fm)
    finally:
        NTH = keepN

# ---------------------------------------------------------------- celdas: Voronoi ponderado en la bandeja
def cells():
    st = 0.35
    xs = np.arange(-175, 195, st); ys = np.arange(-125, 125, st)
    X, Y = np.meshgrid(xs, ys)
    th = np.arctan2(Y, X) % (2 * np.pi)
    r = np.hypot(X, Y)
    Rin = R_body(th) - B['rim']
    inside = r < Rin - GAP / 2
    vx = (X - VIEW['cx']) / (VIEW['hx'] + GAP); vy = Y / (VIEW['hy'] + GAP)
    inview = (np.abs(vx) ** VIEW['n'] + np.abs(vy) ** VIEW['n']) < 1.0
    region = inside & ~inview
    D = np.stack([np.hypot(X - sx, Y - sy) / w for (sx, sy, w, _, _) in SEEDS], 0)
    lab = np.argmin(D, 0)
    lab = np.where(region, lab, -1)
    out = []
    nth = 360
    ang = np.linspace(0, 2 * np.pi, nth, endpoint=False)
    rr = np.arange(0, 170, 0.2)
    for k, (sx, sy, w, role, idx) in enumerate(SEEDS):
        m = lab == k
        cx, cy = float(X[m].mean()), float(Y[m].mean())
        px = cx + rr[:, None] * np.cos(ang)[None, :]
        py = cy + rr[:, None] * np.sin(ang)[None, :]
        ix = np.clip(((px - xs[0]) / st).round().astype(int), 0, len(xs) - 1)
        iy = np.clip(((py - ys[0]) / st).round().astype(int), 0, len(ys) - 1)
        hit = lab[iy, ix] != k
        first = np.argmax(hit, 0)
        rad = rr[first] - GAP / 2
        # suavizado de Fourier: esquinas redondeadas, bordes orgánicos
        F = np.fft.rfft(rad)
        fr = np.arange(len(F))
        F *= np.exp(-(fr / 7.0) ** 2)
        rad = np.fft.irfft(F, nth)
        out.append(dict(role=role, idx=idx, c=(cx, cy), ang=ang, rad=rad, area=float(m.sum() * st * st)))
    REPORT['cells'] = {f"{c['role']}{c['idx']}": [round(c['c'][0]), round(c['c'][1]), round(c['area'])] for c in out}
    return out

# ---------------------------------------------------------------- cuerpo (bandeja)
def build_body():
    Rr = RREF
    rin = Rr - B['rim']
    zf, zr = B['zFloor'], B['zRim']
    path = fillet_path([(0.0, zf), (rin, zf), (rin, zr), (Rr, zr - 1.2), (Rr, 0.0), (0.0, 0.0)],
                       [1.4, 1.8, B['rimOuterR'], B['zBotR']])
    S, rho, z = dense(path[:, 0], path[:, 1], 0.05)
    # filas: piso ralo, pared/borde/canto densos, fondo ralo
    tag = np.zeros(len(S), int)
    tag[(np.abs(z - zf) < 0.01) & (rho < rin - 1.5)] = 1          # piso (luz)
    tag[(rho > rin - 1.5) & (rho < rin + 0.05) & (z > zf + 0.01)] = 2   # pared interior (oscura)
    keep = [0]; last = 0
    for i in range(1, len(S) - 1):
        step = 2.0 if tag[i] == 1 else (1.5 if z[i] < 0.02 else 0.15)
        if tag[i] != tag[i - 1] or (S[i] - S[last]) > step:
            keep.append(i); last = i
    keep.append(len(S) - 1)
    keep = np.array(keep)
    rho, z, tag = rho[keep], z[keep], tag[keep]
    o = ss(0.55 * Rr, 0.8 * Rr, rho)[:, None]
    rad = o * (RT[None, :] + rho[:, None] - Rr) + (1 - o) * rho[:, None] * RT[None, :] / Rr
    X = rad * np.cos(TH)[None, :]; Y = rad * np.sin(TH)[None, :]
    Z = np.repeat(z[:, None], NTH, 1).astype(float)
    M = len(rho)
    P = np.stack([X, Y, Z], -1)
    Ti = np.zeros_like(P); Ti[1:-1] = P[2:] - P[:-2]
    Tj = np.roll(P, -1, 1) - np.roll(P, 1, 1)
    N = np.cross(Tj, Ti); N /= (np.linalg.norm(N, axis=-1, keepdims=True) + 1e-12)
    if np.mean(np.sum((P[1:-1] - np.array([0, 0, 8.0])) * N[1:-1], -1)) < 0:
        N = -N
    sm = B['seam']
    outer = (rho > rin + 1.0)[:, None] * np.ones((1, NTH))
    sidem = outer * (Z < zr - 2.0)
    fpl = Z - (sm['z0'] + sm['tx'] * X + sm['ty'] * Y)
    gv = np.array([-sm['tx'], -sm['ty'], 1.0])
    gt = gv[None, None, :] - np.sum(N * gv, -1, keepdims=True) * N
    dd = fpl / (np.linalg.norm(gt, axis=-1) + 1e-6)
    gs = box(dd, 0.0, sm['w'] / 2, 0.12) * sidem
    P = P + N * (-sm['d'] * gs)[..., None]
    below = (1 - ss(-0.3, 0.3, dd)) * sidem
    cB, cBa, cG, cL = [np.array(srgb(COL[k])) for k in ('Body', 'Band', 'Gap', 'Light')]
    colr = cB[None, None, :] * (1 - below[..., None]) + cBa[None, None, :] * below[..., None]
    wGap = np.maximum((tag == 2)[:, None] * np.ones((1, NTH)), gs)
    wL = (tag == 1)[:, None] * np.ones((1, NTH))
    colr = colr * (1 - wGap[..., None]) + cG * wGap[..., None]
    colr = colr * (1 - wL[..., None]) + cL * wL[..., None]
    flow = (X - X.min()) / (X.max() - X.min())
    Fm = np.zeros((M - 1, NTH), dtype=int)
    ob = grid_mesh('SM_PaletteM_Body_SC', P, Fm, {'Col': ('COLOR', colr), 'Glow': ('F', wL.astype(float)), 'Ang': ('F', flow)})
    REPORT['size_mm'] = [round(float(X.max() - X.min()), 1), round(float(Y.max() - Y.min()), 1), round(float(z.max()), 1)]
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

def add_decal(m, b, base_color, tex_path, size_u, size_v, rot_deg, ink='#F2F4F8', ink_glow=0.35, up_min=0.6):
    nt = m.node_tree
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
    upm = nt.nodes.new('ShaderNodeMapRange'); upm.inputs['From Min'].default_value = up_min; upm.inputs['From Max'].default_value = up_min + 0.2
    nt.links.new(sp.outputs['Z'], upm.inputs['Value'])
    sr = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs['Color'], sr.inputs[0])
    mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'
    nt.links.new(sr.outputs[0], mk.inputs[0]); nt.links.new(upm.outputs['Result'], mk.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.name = 'DECAL_MIX'
    src = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if src is not None:
        nt.links.new(src, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = (*srgb(base_color), 1)
    mix.inputs['B'].default_value = (*srgb(ink), 1)
    nt.links.new(mk.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    if ink_glow > 0:
        b.inputs['Emission Color'].default_value = (*srgb(ink), 1)
        em = nt.nodes.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.inputs[1].default_value = ink_glow
        nt.links.new(mk.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], b.inputs['Emission Strength'])
    return mix

def body_material():
    m, b = principled('M_PalM_Body', srgb(COL['Body']), 0.62, spec=0.28, sss=0.08, bump=0.2)
    nt = m.node_tree
    ac = nt.nodes.new('ShaderNodeAttribute'); ac.attribute_name = 'Col'
    nt.links.new(ac.outputs['Color'], b.inputs['Base Color'])
    ag = nt.nodes.new('ShaderNodeAttribute'); ag.attribute_name = 'Glow'
    aa = nt.nodes.new('ShaderNodeAttribute'); aa.attribute_name = 'Ang'
    sw = nt.nodes.new('ShaderNodeValue'); sw.name = 'SWEEP'; sw.outputs[0].default_value = 1.2
    gg = nt.nodes.new('ShaderNodeValue'); gg.name = 'GLOW_GAIN'; gg.outputs[0].default_value = 3.0
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'
    nt.links.new(sw.outputs[0], sub.inputs[0]); nt.links.new(aa.outputs['Fac'], sub.inputs[1])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 0.05; dv.use_clamp = True
    nt.links.new(sub.outputs[0], dv.inputs[0])
    m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
    nt.links.new(ag.outputs['Fac'], m1.inputs[0]); nt.links.new(dv.outputs[0], m1.inputs[1])
    m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'
    nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(gg.outputs[0], m2.inputs[1])
    b.inputs['Emission Color'].default_value = (*srgb(COL['Light']), 1)
    nt.links.new(m2.outputs[0], b.inputs['Emission Strength'])
    lab = os.path.join(TEXDIR, 'T_PaletteM_Labels.png')
    if os.path.exists(lab):
        # nombres impresos en el borde (lámina en planta: x -175..195, y -125..125 mm)
        mix = add_decal(m, b, COL['Body'], lab, 370.0, 250.0, 0.0, ink='#7F8BA8', ink_glow=0.0, up_min=0.75)
        mp = next(n for n in nt.nodes if n.type == 'MAPPING')
        mp.inputs['Location'].default_value = (0.5 + (-10.0) / 370.0 * -1, 0.5, 0)
        mp.inputs['Location'].default_value = (175.0 / 370.0, 125.0 / 250.0, 0)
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
    m_body, b_body, a_body = body_material()
    m_gap, _ = principled('M_PalM_Gap', srgb(COL['Gap']), 0.9, spec=0.1)
    body = build_body(); body.data.materials.append(m_body); body.parent = root
    cl = cells()
    zr = B['zRim']
    pieces = []
    for c in cl:
        role, idx = c['role'], c['idx']
        Rf = (lambda a, r: (lambda th: np.interp(np.asarray(th) % (2 * np.pi), a, r, period=2 * np.pi)))(c['ang'], c['rad'])
        nm = f'SM_PaletteM_{role.capitalize()}{idx}_SC'
        ob = pillow(nm, Rf)
        sel = (role in SEL and SEL[role] == idx)
        if role == 'color':
            mt, bb = principled(f'M_PalM_{nm}', srgb(KEY_COLORS[idx]), 0.7, spec=0.22, sheen=0.2, bump=0.12,
                                emis=srgb(KEY_COLORS[idx]) if sel else None, emis_str=0.3 if sel else 0.0)
        elif role == 'brush':
            mt, bb = principled(f'M_PalM_{nm}', srgb(COL['Grip']), 0.72, spec=0.22, sheen=0.25, bump=0.12)
            add_decal(mt, bb, COL['Grip'], os.path.join(ICONS, f'icon_{BRUSH_ICONS[idx]}.png'), 30.0, 30.0, -45.0,
                      ink_glow=0.35 + (0.4 if sel else 0.0))
        elif role == 'erase':
            mt, bb = principled(f'M_PalM_{nm}', srgb(COL['Grip']), 0.72, spec=0.22, sheen=0.25, bump=0.12)
            add_decal(mt, bb, COL['Grip'], os.path.join(TEXDIR, 'T_PaletteF_Erase.png'), 34.0, 8.5, 90.0)
        else:
            mt, bb = principled(f'M_PalM_{nm}', srgb(COL['Pale']), 0.7, spec=0.22, sheen=0.2, bump=0.12)
            add_decal(mt, bb, COL['Pale'], os.path.join(TEXDIR, 'T_PaletteM_Dot.png'), SIZE_DOTS[idx] / 0.8, SIZE_DOTS[idx] / 0.8, 0.0,
                      ink='#7F8BA8', ink_glow=0.0)
        ob.data.materials.append(mt); ob.data.materials.append(m_gap)
        ob.location = (c['c'][0] * 0.001, c['c'][1] * 0.001, (zr + (PIL['lift'] if sel else 0.0)) * 0.001)
        ob.parent = root
        pieces.append((c, ob))
    # visor hundido: cuenco con marco (no sobresale del borde)
    Rv = R_super(VIEW['hx'], VIEW['hy'], VIEW['n'])
    vpts = [(0.0, -3.4), (0.55, -3.0), (0.84, -1.2), (0.90, 0.9), (1.0, 0.9), (1.0, -5.2), (0.0, -5.2)]
    Rrv = float(np.mean(Rv(np.linspace(0, 2 * np.pi, 360, endpoint=False))))
    vpts = [(p[0] * Rrv, p[1]) for p in vpts]
    def vslot(rn, z):
        if z < -4.0 and rn > 0.97:
            return 2
        return 1 if (rn < 0.86 and z < 0.0) else 0
    viewer, _ = profile_mesh('SM_PaletteM_Viewer_SC', Rv, vpts, [12.0, 6.0, 1.0, 0.8, 1.0], vslot, nth=300)
    m_frame, _ = principled('M_PalM_ViewerFrame', srgb(COL['Body']), 0.62, spec=0.28, sss=0.08, bump=0.2)
    lc = tuple(0.35 * a + 0.65 * c for a, c in zip(srgb(COL['Lens']), srgb(KEY_COLORS[SEL['color']])))
    m_screen, bs = principled('M_PalM_ViewerScreen', lc, 0.55, spec=0.25, sss=0.3, emis=lc, emis_str=0.25)
    hexc = '#%02X%02X%02X' % tuple(int(255 * (v ** (1 / 2.2))) for v in lc)
    add_decal(m_screen, bs, hexc, os.path.join(ICONS, f"icon_{BRUSH_ICONS[SEL['brush']]}.png"), 58.0, 58.0, -45.0, ink_glow=0.6, up_min=0.5)
    for mm in (m_frame, m_screen, m_gap):
        viewer.data.materials.append(mm)
    viewer.location = (VIEW['cx'] * 0.001, 0, zr * 0.001); viewer.parent = root
    REPORT['build_s'] = round(time.time() - t0, 1)
    world('#3F4451', '#9AA3BD', 0.16)
    lights = [area('KEY', (-1.1, -0.9, 1.2), 1.2, 75, (1.0, 0.975, 0.95)),
              area('FILL', (1.2, -0.7, 0.3), 1.5, 16, (0.8, 0.86, 1.0)),
              area('RIM', (0.4, 1.3, 0.7), 1.0, 60, (0.9, 0.93, 1.0))]
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    views = {
        '1': ('tres_cuartos', (0.0, -0.95, 0.75), (0.012, 0.0, 0.006), 85),
        '2': ('desde_arriba', (0.012, -0.03, 1.25), (0.012, 0.0, 0.0), 85),
        '3': ('perfil', (0.0, -1.4, 0.07), (0.012, 0.0, 0.014), 115),
        '4': ('detalle', (0.17, -0.36, 0.24), (0.07, -0.01, 0.02), 85),
        '5': ('sin_luz', (0.0, -0.95, 0.75), (0.012, 0.0, 0.006), 85),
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
        p = os.path.join(OUT, f'paleta_mosaico_{k}_{nm}.png'); sc.render.filepath = p
        t1 = time.time(); bpy.ops.render.render(write_still=True)
        REPORT.setdefault('renders', {})[nm] = round(time.time() - t1, 1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '..', 'PaletteMosaic.blend'))
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('PAL_REPORT ' + json.dumps(REPORT))
