"""TK-56 opcion 2 — el claro de Mind como CORREDOR PERIODICO que avanza (copia de tools/tunel_mind_v2/gen_scape.py).

Cada capa es periodica en X con periodo PER: las masas se componen en una celda [0, PER) y se replican en x + k*PER.
MAT desliza la malla en el VS con fmod(AdvanceCm*k, PER): el ojo, en coordenadas de la malla, recorre x en [0, PER).
Densidad: la arista se calcula con la MENOR distancia a la que ese vertice llega a estar del ojo durante un ciclo.
Una capa por proceso:  blender -b --factory-startup --python gen_rep.py -- <outdir> seed=5 layers=near
"""
import bpy, bmesh, sys, os, math, json, random, time
import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('out_scape')
KV = dict(a.split('=', 1) for a in ARGS[1:] if '=' in a)
SEED = int(KV.get('seed', '5'))
QUAL = float(KV.get('q', '1.0'))          # multiplica la arista objetivo (1 = el criterio de medio pixel)
ONLY = KV.get('layers', '')
FAST = KV.get('fast', '0') == '1'             # vista previa de la composicion: malla gruesa, pocas pasadas (~1 min)
HERE = os.path.dirname(os.path.abspath(__file__))
STATS_DIR = os.path.join(HERE, 'out')
os.makedirs(OUT, exist_ok=True); os.makedirs(STATS_DIR, exist_ok=True)

T = 0.6                                   # umbral de las metaballs
MIN_DIST = 2.3                            # ningun lobulo a menos de esto del ojo al componer (m); se verifica >= 1.9 al final
GLOW_POS = (16.0, -0.8, 2.0)              # la luz del fondo (para hornear la sombra entre masas). -Y = izquierda
RES = dict(near=0.065, nearback=0.06, floor=0.12, mid=0.07, far=0.45, shell=0.70, drops=0.028)   # poligonizador (fino)
EMIN = dict(near=0.04, nearback=0.045, floor=0.07, mid=0.045, far=0.30, shell=0.50, drops=0.03)   # arista minima por capa
LAM = dict(near=5.5, nearback=6.5, floor=7.0, mid=4.6, far=12.0, shell=16.0, drops=4.6)       # longitud de onda del oleaje (m), FIJA por capa
BACK_K = dict(near=1.0, nearback=1.2, floor=1.0, mid=1.0, far=1.0, shell=1.6, drops=1.0)         # menos densidad donde no se mira
# RECORTE de presupuesto (24-11, paquete para Unreal): multiplica la arista final de la capa (1 = sin recorte; 1,5 = ~0,45x vertices)
LQ = dict(near=1.0, nearback=1.55, floor=1.0, mid=1.0, far=1.25, shell=1.5, drops=1.0)
for _k in list(LQ):
    if ('lq_' + _k) in KV: LQ[_k] = float(KV['lq_' + _k])
LAYERS = ['near', 'floor', 'mid', 'far', 'drops']
PER = float(KV.get('per', '24.0'))          # el periodo L (m)
KM = tuple(int(v) for v in KV.get('km', '-1,0,1,2,3').split(','))   # copias que se mallan (v2: hasta k=3, la copia k=2 queda completa)
KS = (-2, -1, 0, 1, 2, 3, 4)                 # copias que se usan para hornear sombra/oclusion/mascara (datos periodicos)
GLOW_AHEAD = (16.0, -0.8, 2.0)              # la luz va SIEMPRE 16 m por delante del vertice (periodica)


def wrapv(v):
    dx = ((v.x + PER / 2) % PER) - PER / 2
    return Vector((dx, v.y, v.z))


def wlen(a, b):
    return wrapv(a - b).length


def rho(p):
    return math.hypot(p.y, p.z)
if FAST:
    RES = {k: v * (2.0 if k != 'drops' else 1.5) for k, v in RES.items()}
RESK = float(KV.get('resk', '1.0'))            # poligonizador mas grueso (el remallado colapsa igual hasta la arista objetivo)
RES = {k: v * RESK for k, v in RES.items()}
PASSES = int(KV.get('passes', '6' if FAST else '24'))

rng = random.Random(SEED)
PRIMS = []                                # dict(kind, a, b, r, s, fam, mass, R, ta, tb, ph)
MASS = [0]


def q_of(s):
    return math.sqrt(1.0 - (T / s) ** (1.0 / 3.0))     # radio visible / radio del elemento (bola sola)


def D(theta, phi):
    """Direccion a 'theta' grados del eje +X; 'phi' gira alrededor del eje (0 derecha, 90 arriba, 180 izquierda, -90 abajo)."""
    a, r = math.radians(theta), math.radians(phi)
    return Vector((math.cos(a), math.sin(a) * math.cos(r), math.sin(a) * math.sin(r)))


def rand_unit():
    while True:
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.05 < v.length < 1.0:
            return v.normalized()


FAT = set(x for x in KV.get('fat', '').split(',') if x)   # v3 (24-11): capas sin esferitas con cuello y con lobulos mas gordos


def ball(c, r, fam, mass, s=3.0, R=None, t=0.0, ph=0.0, **kw):
    PRIMS.append(dict(kind='ball', a=Vector(c), b=Vector(c), r=r, s=s, fam=fam, mass=mass, R=R or r, ta=t, tb=t, ph=ph, **kw))


def caps(a, b, r, fam, mass, s=2.2, R=None, ta=0.0, tb=0.0, ph=0.0, **kw):
    PRIMS.append(dict(kind='caps', a=Vector(a), b=Vector(b), r=r, s=s, fam=fam, mass=mass, R=R or r, ta=ta, tb=tb, ph=ph, **kw))


def axis_clear(c, r, x_from=1.0):
    """Distancia libre entre la bola y el corredor central (el eje +X). Negativo = lo invade."""
    return math.hypot(c.y / 1.25, c.z) - r           # corredor un poco mas ancho que alto


def hits(p, r, fams, gap=0.12):
    """Toca alguna bola de OTRA capa? Dos capas son mallas distintas: si se cruzan queda un filo duro (no se funden)."""
    for q in PRIMS:
        if q['fam'] in fams and q['kind'] == 'ball' and wlen(p, q.get('ca', q['a'])) < r + q.get('cr', q['r']) + gap:
            return True
    return False


def mass(center, R, fam, n_sec=3, n_small=1, corridor=2.6, s_main=3.0, min_dist=MIN_DIST, avoid=()):
    """Una masa = bola principal + lobulos fundidos (del lado del corredor) + bolitas con cuello."""
    MASS[0] += 1
    mid = MASS[0]
    c = Vector(center)
    ph = rng.random()
    ball(c, R, fam, mid, s=s_main, R=R, ph=ph)
    to_axis = Vector((0.0, -c.y, -c.z))
    to_axis = to_axis.normalized() if to_axis.length > 1e-3 else Vector((1, 0, 0))
    placed = [(c, R)]
    tries = 0
    while len(placed) < 1 + n_sec and tries < 80:
        tries += 1
        u = (rand_unit() + to_axis * 0.35).normalized()
        r = R * rng.uniform(0.34, 0.62)
        fpos = rng.uniform(0.74, 0.95)
        p = c + u * (R + r) * fpos
        if rho(p) - r < min_dist or axis_clear(p, r) < corridor or hits(p, r, avoid):
            continue
        if any((p - pc).length < 0.45 * (r + pr) for pc, pr in placed[1:]):
            continue
        if fam in FAT:
            # mismo sorteo, llevado a los rangos nuevos: lobulo >= 0,45 R y mas cerca del centro (union mas gorda).
            # Si el lobulo nuevo invade el corredor o toca otra capa, queda el original. Choques: con el original (ca/cr).
            r2 = R * (0.45 + (r / R - 0.34) / 0.28 * 0.17)
            p2 = c + u * (R + r2) * (0.62 + (fpos - 0.74) / 0.21 * 0.20)
            if rho(p2) - r2 >= min_dist and axis_clear(p2, r2) >= corridor and not hits(p2, r2, avoid):
                ball(p2, r2, fam, mid, s=s_main, R=R, ph=ph, ca=p, cr=r)
            else:
                ball(p, r, fam, mid, s=s_main, R=R, ph=ph)
        else:
            ball(p, r, fam, mid, s=s_main, R=R, ph=ph)
        placed.append((p, r))
    k = 0
    tries = 0
    while k < n_small and tries < 60:
        tries += 1
        pc, pr = rng.choice(placed)
        u = (to_axis * 0.8 + rand_unit() * 0.7).normalized()
        if u.dot(-Vector((0, pc.y, pc.z)).normalized()) > 0.45:                    # no apuntan al asiento: de frente se ven como un boton claro
            continue
        r = max(R * rng.uniform(0.13, 0.22), 0.14)
        p = pc + u * (pr + r) * rng.uniform(1.08, 1.22)
        if rho(p) - r < min_dist or axis_clear(p, r) < corridor - 0.5 or hits(p, r, avoid):
            continue
        if any((p - qc).length < (r + qr) * 0.98 for qc, qr in placed if qc is not pc):
            continue
        gh = fam in FAT                                         # v3: la esferita y su cuello se sortean (la composicion no
        ball(p, r, fam, mid, s=2.0, R=R, ph=ph, ghost=gh)      # cambia) pero no se mallan ni hornean
        caps(pc + u * pr * 0.92, p, max(r * 0.36, 0.09), fam, mid, s=2.0, R=R, ph=ph, ghost=gh)      # el cuello (>= 3 celdas del poligonizador: mas fino se estrangula)
        placed.append((p, r))
        k += 1
    return mid, placed


def layout():
    """Una celda del corredor, x en [0, PER). Los choques se miden con la distancia periodica (wlen)."""
    W = lambda x: x % PER
    # ---- suelo: lomas enormes y bajas, altura pareja a lo largo del corredor
    nf = int(round(PER / 3.0))
    for i in range(nf):
        x = W(i * PER / nf + rng.uniform(-1.0, 1.0))
        y = rng.uniform(-9, 9)
        R = rng.uniform(3.8, 6.5)
        MASS[0] += 1
        ball((x, y, -3.5 + rng.uniform(-0.25, 0.25) - R), R, 'floor', MASS[0], s=4.0, R=R, ph=rng.random())
    # ---- paredes cercanas (lo que era el marco): elipticas, mas abiertas a los lados que arriba/abajo
    got = []
    def wall(n, sectors, eH, eV, R_rng):
        k = 0; tries = 0
        while k < n and tries < 2000:
            tries += 1
            R = rng.uniform(*R_rng)
            ph = rng.choice(sectors) + rng.uniform(-13, 13)
            c2 = math.cos(math.radians(ph)) ** 2
            edge = rng.uniform(*eV) * (1 - c2) + rng.uniform(*eH) * c2
            rr = edge + R
            c = Vector((rng.uniform(0, PER), rr * math.cos(math.radians(ph)), rr * math.sin(math.radians(ph))))
            if rr - R < MIN_DIST + 0.2 or any(wlen(c, gc) < (R + gr) * 1.05 for gc, gr in got) or hits(c, R, ('floor',)):
                continue
            got.append((c, R))
            mass(c, R, 'near', n_sec=rng.choice((2, 3, 3)), n_small=rng.choice((0, 1, 1, 2)), corridor=2.3, s_main=5.0, avoid=('floor',))
            k += 1
    wall(int(KV.get('n_near_a', '14')), (0, 180, 90, 48, 132, -38, -142), (3.5, 4.3), (2.6, 3.1), (1.25, 2.0))
    wall(int(KV.get('n_near_b', '10')), (22, 158, 70, 112, -20, -160, 180, 0), (5.0, 6.6), (4.2, 5.2), (1.7, 2.9))
    # ---- masas medias: entre las paredes, fuera del corredor; con lobulos y bolas con cuello
    n = 0; tries = 0; mids = []
    while n < int(KV.get('n_mid', '24')) and tries < 3000:
        tries += 1
        x = rng.uniform(0, PER)
        ph = rng.uniform(-180, 180)
        R = rng.uniform(0.75, 1.85)
        rr = rng.uniform(3.6, 8.0) + R * 0.6
        c = Vector((x, 1.25 * rr * math.cos(math.radians(ph)), rr * math.sin(math.radians(ph))))
        if axis_clear(c, R) < 3.1 or any(wlen(c, m[0]) < (R + m[1]) * 1.25 for m in mids) or hits(c, R, ('floor', 'near')):
            continue
        mid, placed = mass(c, R, 'mid', n_sec=rng.choice((1, 2, 2, 3)), n_small=rng.choice((1, 1, 2)), corridor=2.9, avoid=('floor', 'near'))
        mids.append((c, R, mid, placed))
        n += 1
    # ---- masas lejanas ALREDEDOR del corredor (costados, arriba, abajo): la profundidad al girar la cabeza
    n = 0; tries = 0; fars = []
    while n < int(KV.get('n_far', '16')) and tries < 3000:
        tries += 1
        x = rng.uniform(0, PER)
        ph = rng.uniform(-180, 180)
        R = rng.uniform(2.4, 6.5)
        rr = rng.uniform(9.0, 22.0) + R
        c = Vector((x, rr * math.cos(math.radians(ph)), rr * math.sin(math.radians(ph))))
        if any(wlen(c, m[0]) < (R + m[1]) * 0.8 for m in fars) or hits(c, R, ('floor', 'mid', 'near')):
            continue
        mid, placed = mass(c, R, 'far', n_sec=rng.choice((1, 2, 3)), n_small=0, corridor=3.2, min_dist=6.0, avoid=('floor', 'mid', 'near'))
        fars.append((c, R, mid, placed))
        n += 1
    # ---- gotas con tallo curvo: nacen de masas medias y de las lejanas mas cercanas, apuntan al corredor
    hosts = mids + [f for f in fars if rho(f[0]) < 18]
    n = 0; tries = 0
    while n < int(KV.get('n_drops', '14')) and tries < 3000:
        tries += 1
        c, R, mid, placed = rng.choice(hosts)
        pc, pr = rng.choice(placed)
        far_k = 1.0 + max(rho(pc) - 6.0, 0.0) * 0.07
        to_axis = Vector((rng.uniform(-0.6, 0.2), -pc.y, -pc.z)).normalized()
        u = (to_axis * 0.9 + rand_unit() * 0.75).normalized()
        L = rng.uniform(0.7, 2.1) * far_k
        rb = rng.uniform(0.13, 0.30) * far_k
        rs = max(0.04, rb * rng.uniform(0.13, 0.18))
        root = pc + u * pr * 0.9
        bend = rand_unit() * 0.30 * L
        p1 = root + u * L * 0.34 + bend * 0.55
        p2 = root + u * L * 0.68 + bend
        tip = root + u * L + bend * 0.75
        if axis_clear(tip, rb) < 2.7:
            continue
        if any(p['fam'] in ('mid', 'far', 'drops', 'near') and p['kind'] == 'ball' and p.get('ca', p['a']) != pc and wlen(tip, p.get('ca', p['a'])) < p.get('cr', p['r']) + rb * 2.2 for p in PRIMS):
            continue
        MASS[0] += 1
        did = MASS[0]
        ph = rng.random()
        hp = next((q for q in PRIMS if q['kind'] == 'ball' and q['fam'] != 'drops' and (q.get('ca', q['a']) - pc).length < 1e-6), None)
        if hp is not None:
            PRIMS.append(dict(hp, fam='drops', mass=did, host=hp['fam'], ta=0.0, tb=0.0, ph=ph))
        caps(root, p1, rs, 'drops', did, R=rb, ta=0.0, tb=0.34, ph=ph)
        caps(p1, p2, rs, 'drops', did, R=rb, ta=0.34, tb=0.68, ph=ph)
        caps(p2, tip, rs, 'drops', did, R=rb, ta=0.68, tb=1.0, ph=ph)
        ball(tip, rb, 'drops', did, s=2.4, R=rb, t=1.0, ph=ph)
        if rng.random() < 0.3:
            u2 = (u + rand_unit() * 0.9).normalized()
            tip2 = p2 + u2 * L * 0.45
            caps(p2, tip2, rs * 0.9, 'drops', did, R=rb, ta=0.68, tb=1.0, ph=ph)
            ball(tip2, rb * 0.6, 'drops', did, s=2.4, R=rb, t=1.0, ph=ph)
        n += 1


def replicate(base, ks):
    out = []
    for k in ks:
        off = Vector((k * PER, 0, 0))
        for p in base:
            out.append(dict(p, a=p['a'] + off, b=p['b'] + off, mass=p['mass'] + 100000 * (k + 10), cell=k))
    return out


# ------------------------------------------------------------------ el campo de Blender, exacto, en numpy
def arrays(prims):
    A = np.array([p['a'][:] for p in prims], np.float64); B = np.array([p['b'][:] for p in prims], np.float64)
    Rv = np.array([p['r'] for p in prims]); S = np.array([p['s'] for p in prims])
    Re = Rv / np.array([q_of(p['s']) for p in prims])         # radio del ELEMENTO
    return A, B, Rv, Re, S


def seg_dist(p, A, B):
    """p (c,3) contra M segmentos -> (vector desde el punto mas cercano (c,M,3), parametro t (c,M))."""
    AB = B - A
    L2 = np.maximum((AB * AB).sum(1), 1e-12)
    pa = p[:, None, :] - A[None]
    t = np.clip((pa * AB[None]).sum(2) / L2[None], 0, 1)
    return pa - t[..., None] * AB[None], t


def field(P, fa, grad=True, chunk=5000):
    """F = suma s (1 - d2/r2)^3 - T (positivo adentro). Devuelve F y su gradiente."""
    A, B, Rv, Re, S = fa
    n = len(P)
    F = np.empty(n); G = np.zeros((n, 3))
    for s in range(0, n, chunk):
        dv, _ = seg_dist(P[s:s + chunk], A, B)
        u = np.clip(1.0 - (dv * dv).sum(2) / (Re * Re)[None], 0, None)
        F[s:s + chunk] = (S[None] * u ** 3).sum(1) - T
        if grad:
            w = S[None] * 3.0 * u * u * (-2.0) / (Re * Re)[None]
            G[s:s + chunk] = (w[..., None] * dv).sum(1)
    return F, G


def project(P, fa, iters=4, max_step=0.25):
    """Newton hasta la isosuperficie. Devuelve posiciones y normal exterior (= -gradiente normalizado)."""
    P = P.copy()
    for _ in range(iters):
        F, G = field(P, fa)
        g2 = np.maximum((G * G).sum(1), 1e-12)
        step = -(F / g2)[:, None] * G
        ln = np.linalg.norm(step, axis=1)
        step *= np.minimum(1.0, max_step / np.maximum(ln, 1e-12))[:, None]
        P += step
    F, G = field(P, fa)
    N = -G / np.maximum(np.linalg.norm(G, axis=1), 1e-12)[:, None]
    return P, N, F


def soft_owner(P, prims, sigma=0.10, chunk=6000):
    """Por vertice, con pesos suaves sobre las primitivas de su capa: radio local, radio de la masa, fase, tallo; y la masa duena."""
    A, B, Rv, Re, S = arrays(prims)
    RM = np.array([p['R'] for p in prims]); PH = np.array([p['ph'] for p in prims])
    TA = np.array([p['ta'] for p in prims]); TB = np.array([p['tb'] for p in prims]); MS = np.array([p['mass'] for p in prims])
    n = len(P)
    rloc = np.empty(n); rm = np.empty(n); ph = np.empty(n); tt = np.empty(n); om = np.empty(n, np.int64)
    for s in range(0, n, chunk):
        dv, t = seg_dist(P[s:s + chunk], A, B)
        d = np.linalg.norm(dv, axis=2) - Rv[None]
        i = d.argmin(1)
        w = np.exp(-(d - d.min(1)[:, None]) / sigma); ws = w.sum(1)
        rloc[s:s + chunk] = (w * Rv[None]).sum(1) / ws
        rm[s:s + chunk] = (w * RM[None]).sum(1) / ws
        tt[s:s + chunk] = (w * (TA[None] + (TB - TA)[None] * t)).sum(1) / ws
        ph[s:s + chunk] = PH[i]; om[s:s + chunk] = MS[i]
    return rloc, rm, ph, tt, om


def sdf_hard(P, sa, exclude_mass=None, chunk=6000):
    """Distancia a la union DURA (radios visibles). Si exclude_mass (n,) se da, cada vertice ignora las primitivas de su masa."""
    A, B, Rv, MS = sa
    out = np.empty(len(P))
    for s in range(0, len(P), chunk):
        dv, _ = seg_dist(P[s:s + chunk], A, B)
        d = np.linalg.norm(dv, axis=2) - Rv[None]
        if exclude_mass is not None:
            d = np.where(MS[None] == exclude_mass[s:s + chunk, None], 1e9, d)
        out[s:s + chunk] = d.min(1)
    return out


# ------------------------------------------------------------------ malla
def family_mesh(fam, res):
    if KV.get('from_bin'):                              # TK-56d: seguir colapsando una malla ya hecha (mas rapido que rehacerla)
        import struct
        b = open(os.path.join(KV['from_bin'], 'claro_%s.bin' % fam), 'rb').read()
        hl = struct.unpack('<I', b[4:8])[0]; head = json.loads(b[8:8 + hl]); off = 8 + hl
        vt = np.frombuffer(b, _dt, head['n'], off)
        tri = np.frombuffer(b, '<u4', head['ntri'] * 3, off + head['n'] * 40).reshape(-1, 3).astype(np.int32)
        me = bpy.data.meshes.new('SM_Claro_' + fam)
        me.vertices.add(len(vt)); me.vertices.foreach_set('co', vt['pos'].astype(np.float32).ravel())
        me.loops.add(len(tri) * 3); me.loops.foreach_set('vertex_index', tri.ravel())
        me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start', (np.arange(len(tri)) * 3).astype(np.int32))
        me.polygons.foreach_set('loop_total', np.full(len(tri), 3, np.int32)); me.update(calc_edges=True)
        return me
    mb = bpy.data.metaballs.new(fam + '_MB')
    mb.resolution = res; mb.render_resolution = res; mb.threshold = T
    for p in PRIMS:
        if p['fam'] != fam or p.get('ghost'):
            continue
        if p['kind'] == 'ball':
            el = mb.elements.new(type='BALL'); el.co = p['a']
        else:
            el = mb.elements.new(type='CAPSULE')
            d = p['b'] - p['a']
            el.co = (p['a'] + p['b']) * 0.5
            el.size_x = d.length * 0.5
            el.rotation = d.normalized().to_track_quat('X', 'Z')
        el.radius = p['r'] / q_of(p['s']); el.stiffness = p['s']
    ob = bpy.data.objects.new(fam + '_MBo', mb)
    bpy.context.scene.collection.objects.link(ob)
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob); bpy.data.metaballs.remove(mb)
    me.name = 'SM_Claro_' + fam
    return me


def get_co(me):
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    return co.reshape(-1, 3).astype(np.float64)


def set_co(me, co):
    me.vertices.foreach_set('co', co.astype(np.float32).ravel()); me.update()


def get_edges(me):
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed)
    return ed.reshape(-1, 2)


def cull_backfaces(me, margin):
    """Triangula y borra las caras que nunca miran al asiento (con margen para el movimiento de la cabeza)."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    C = np.array([f.calc_center_median()[:] for f in bm.faces]); Nf = np.array([f.normal[:] for f in bm.faces])
    vis = np.zeros(len(C), bool)
    for ex in np.linspace(0.0, PER, 9):
        V = np.array([ex, 0.0, 0.0])[None] - C
        vis |= (Nf * V).sum(1) >= -margin * np.linalg.norm(V, axis=1)
    dead = [bm.faces[i] for i in np.where(~vis)[0]]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()


def eye_of(P):
    """El punto del recorrido del ojo (x en [0, PER] sobre el eje) mas cercano: ahi el vertice esta en su distancia minima."""
    E = np.zeros_like(P); E[:, 0] = np.clip(P[:, 0], 0.0, PER)
    return E


def d_eff(P):
    return np.maximum(np.linalg.norm(P - eye_of(P), axis=1), 1.9)


def target_edge(P, fam, prims):
    rloc, _, _, _, _ = soft_owner(P, prims)
    e = QUAL * np.sqrt(0.0028 * rloc * d_eff(P))
    return np.clip(e, EMIN[fam] * QUAL, 2.5)


def remesh(me, fam, prims, fa, passes=None):
    passes = passes or PASSES
    """Colapsa aristas cortas hasta la arista objetivo; reproyecta al campo cada vez. Por pasada, un conjunto de aristas
    que no comparten vertice NI vecino: ninguna arista vecina se alarga dos veces (si no, quedaban aristas del doble
    del objetivo y las bolitas se veian facetadas)."""
    for it in range(passes):
        P = get_co(me)
        ed = get_edges(me)
        n = len(P)
        tg = target_edge(P, fam, prims)
        L = np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1)
        tge = 0.5 * (tg[ed[:, 0]] + tg[ed[:, 1]])
        # CURVATURA: el radio local de la bola no ve las junturas (alli la piel se dobla rapido aunque las bolas sean
        # grandes). Radio de curvatura por arista = L / angulo entre las normales del campo; la arista objetivo usa el
        # menor de los dos radios. Sin esto las junturas quedaban en triangulos grandes: sombra y normal en escalones.
        _, G = field(P, fa)
        Nn = -G / np.maximum(np.linalg.norm(G, axis=1), 1e-12)[:, None]
        cang = np.clip((Nn[ed[:, 0]] * Nn[ed[:, 1]]).sum(1), -1, 1)
        rc = L / np.maximum(np.arccos(cang), 1e-3)
        Pm = 0.5 * (P[ed[:, 0]] + P[ed[:, 1]]); dm = d_eff(Pm)
        tge = np.minimum(tge, np.maximum(QUAL * np.sqrt(0.0028 * rc * dm), EMIN[fam] * QUAL * 0.6))
        # SILUETA vista desde el asiento: donde la piel se pone de canto, el borde se ve facetado -> la mitad de arista
        vdir = (Pm - eye_of(Pm)) / dm[:, None]
        sil = np.abs(((Nn[ed[:, 0]] + Nn[ed[:, 1]]) * 0.5 * vdir).sum(1))
        if fam not in ('far', 'shell'):                # lo lejano lo tapa la niebla
            _thr = float(KV.get('sil_thr', '0.35')); _mn = float(KV.get('sil_min', '0.5'))     # v4: silueta mas fina (TK-56d)
            tge = np.where(sil < _thr, tge * (_mn + (1.0 - _mn) * sil / _thr), tge)
        tge = tge * LQ[fam]
        ratio = L / tge
        cand = np.where(ratio < 0.70)[0]
        if len(cand) < 0.003 * len(ed):
            break
        cand = cand[np.argsort(ratio[cand])]
        src = np.concatenate([ed[:, 0], ed[:, 1]]); dst = np.concatenate([ed[:, 1], ed[:, 0]])
        o = np.argsort(src, kind='stable'); nb = dst[o].tolist()
        ip = np.concatenate([[0], np.cumsum(np.bincount(src, minlength=n))]).tolist()
        blocked = bytearray(n)
        picked = []
        e0 = ed[cand, 0].tolist(); e1 = ed[cand, 1].tolist(); ci = cand.tolist()
        for k in range(len(ci)):
            a = e0[k]; b = e1[k]
            if blocked[a] or blocked[b]:
                continue
            blocked[a] = 1; blocked[b] = 1
            for j in range(ip[a], ip[a + 1]): blocked[nb[j]] = 1
            for j in range(ip[b], ip[b + 1]): blocked[nb[j]] = 1
            picked.append(ci[k])
        bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table()
        bmesh.ops.collapse(bm, edges=[bm.edges[i] for i in picked], uvs=False)
        bm.to_mesh(me); bm.free(); me.update()
        P2, _, _ = project(get_co(me), fa, iters=3)
        set_co(me, P2)
    # limpieza: caras degeneradas y vertices sueltos
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    # ASTILLAS: el colapso deja abanicos de triangulos largos y finos; la normal interpolada sobre ellos pinta rayas de
    # luz (se vio en el borde de las bolitas). Girar aristas hacia triangulos parejos (no mueve vertices).
    def _minang(bm_):
        import math as _m
        out = []
        for f in bm_.faces:
            if len(f.verts) != 3: continue
            a_, b_, c_ = (v.co for v in f.verts)
            angs = []
            for p0, p1, p2 in ((a_, b_, c_), (b_, c_, a_), (c_, a_, b_)):
                u_, w_ = p1 - p0, p2 - p0
                if u_.length < 1e-9 or w_.length < 1e-9: angs.append(0.0); continue
                angs.append(u_.angle(w_))
            out.append(min(angs))
        return np.degrees(np.array(out))
    m0 = _minang(bm)
    bm.edges.ensure_lookup_table()
    for _ in range(3):
        bmesh.ops.beautify_fill(bm, faces=bm.faces[:], edges=[e for e in bm.edges if not e.is_boundary], method='ANGLE')
    m1 = _minang(bm)
    print('SLIVERS', json.dumps(dict(p01_before=round(float(np.percentile(m0, 1)), 2), p01_after=round(float(np.percentile(m1, 1)), 2),
                                     under5_before=int((m0 < 5).sum()), under5_after=int((m1 < 5).sum()))))
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()


ALPHA = [None]


def set_alpha(P, ed):
    """Difusion de los datos en metros, no en saltos de arista: un vertice con arista le se mezcla con 0,5*(h/le)^2 por
    pasada (h = arista fina de la capa). Asi una copia gruesa y una fina del mismo periodo hornean el MISMO campo suavizado
    (si no, al saltar el fmod la sombra de una masa cambiaba de golpe)."""
    Le = np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1)
    le = np.zeros(len(P)); cnt = np.zeros(len(P))
    np.add.at(le, ed[:, 0], Le); np.add.at(le, ed[:, 1], Le); np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
    le = le / np.maximum(cnt, 1)
    h = float(np.percentile(le, 5))
    ALPHA[0] = 0.5 * np.minimum(1.0, (h / np.maximum(le, 1e-6)) ** 2)


def blur_attr(a, ed, it):
    n = len(a)
    al = ALPHA[0] if ALPHA[0] is not None and len(ALPHA[0]) == n else 0.5
    deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1); deg = np.maximum(deg, 1)
    for _ in range(it):
        acc = np.zeros(n); np.add.at(acc, ed[:, 0], a[ed[:, 1]]); np.add.at(acc, ed[:, 1], a[ed[:, 0]])
        a = (1.0 - al) * a + al * acc / deg
    return a


REBAKE = KV.get('rebake', '')
_dt = np.dtype([('pos', '<f4', 3), ('nrm', '<i2', 4), ('col', 'u1', 4), ('ext', '<f4', 3), ('aux', 'u1', 4)])


def load_for_rebake(fam, fa):
    """Malla ya hecha (posiciones e indices del .bin de REBAKE); normales del campo; labio de las gotas sin volver a hundirlo."""
    import struct
    b = open(os.path.join(REBAKE, 'claro_%s.bin' % fam), 'rb').read()
    hl = struct.unpack('<I', b[4:8])[0]; head = json.loads(b[8:8 + hl]); off = 8 + hl
    vt = np.frombuffer(b, _dt, head['n'], off)
    tri = np.frombuffer(b, '<u4', head['ntri'] * 3, off + head['n'] * 40).reshape(-1, 3).astype(np.int64)
    P = vt['pos'].astype(np.float64)
    e = np.sort(np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), axis=1)
    eu, cnt = np.unique(e, axis=0, return_counts=True)
    ed = eu.astype(np.int64)
    _, G = field(P, fa); N = -G / np.maximum(np.linalg.norm(G, axis=1), 1e-12)[:, None]
    lip = np.zeros(len(P))
    if fam == 'drops':
        bv = np.unique(eu[cnt == 1])
        set_alpha(P, ed)
        if len(bv):
            lip[bv] = 1.0; lip = blur_attr(lip, ed, 2); lip = np.clip(lip * 3.0, 0, 1)
    return P, tri, ed, N, lip


def cut_host_copies(me, prims):
    """Borra de la capa de gotas lo que esta sobre o dentro de la capa anfitriona real (la copia de su bola): queda el
    tallo, la gota y el cuello, que sale suave de la masa. El borde del corte cae donde las dos pieles coinciden."""
    P = get_co(me)
    dmin = np.full(len(P), 9.0)
    for hf in sorted({q['host'] for q in prims if q.get('host')}):
        hfa = arrays([q for q in SOLID if q['fam'] == hf])
        F, G = field(P, hfa)
        dmin = np.minimum(dmin, -F / np.maximum(np.linalg.norm(G, axis=1), 1e-9))     # ~ distancia hacia afuera
    dead_v = set(np.where(dmin < 0.012)[0].tolist())
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in dead_v], context='VERTS')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me); bm.free(); me.update()
    print('CUT', len(dead_v), 'of', len(P))


def build_layer(fam, solid_arr):
    t0 = time.time()
    fa = arrays([p for p in PRIMS if p['fam'] == fam])          # el campo de la malla (copias mallas)
    prims = [p for p in SOLID if p['fam'] == fam]              # datos y arista: todas las copias (periodico)
    if REBAKE:
        P, tri, ed, N, lip = load_for_rebake(fam, fa)
        raw_v = cull_v = len(P); F0 = Fr = field(P, fa, grad=False)[0]; flipped_frac = 0.0; me = None
    else:
        me = family_mesh(fam, RES[fam])
        raw_v = len(me.vertices)
        F0, _ = field(get_co(me), fa, grad=False)                  # control: el campo en numpy debe ser ~0 en la malla de Blender
        cull_backfaces(me, float(KV.get('margin_' + fam, 0.65 if fam in ('near', 'nearback', 'floor') else 0.35 if fam in ('mid', 'drops') else 0.15)))      # margen: la cabeza se mueve y el oleaje inclina la piel
        cull_v = len(me.vertices)
        P, _, _ = project(get_co(me), fa, iters=3); set_co(me, P)
        if fam == 'drops':
            cut_host_copies(me, prims)
        remesh(me, fam, prims, fa)
        P, N, Fr = project(get_co(me), fa, iters=4)
        set_co(me, P)
        ed = get_edges(me)
        tri = np.empty(len(me.polygons) * 3, np.int32); me.polygons.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
        # que la cara mire hacia afuera (misma orientacion que la normal del campo)
        fn = np.cross(P[tri[:, 1]] - P[tri[:, 0]], P[tri[:, 2]] - P[tri[:, 0]])
        nsum = N[tri[:, 0]] + N[tri[:, 1]] + N[tri[:, 2]]
        flip = (fn * nsum).sum(1) < 0
        area = 0.5 * np.linalg.norm(fn, axis=1)
        flipped_frac = float(area[flip].sum() / max(area.sum(), 1e-9))
        if flipped_frac > 0.5:                                    # la malla entera viene al reves: se da vuelta el orden
            tri = tri[:, ::-1].copy(); flipped_frac = 1.0 - flipped_frac
        # el BORDE del corte de las gotas (donde se borro la copia de la anfitriona) queda HUNDIDO 3 cm en la masa real:
        # si no, el labio se veia como una medialuna brillante
        lip = np.zeros(len(P))
        if fam == 'drops':
            bmb = bmesh.new(); bmb.from_mesh(me); bmb.verts.ensure_lookup_table()
            bidx = np.array([v.index for v in bmb.verts if v.is_boundary], np.int64); bmb.free()
            if len(bidx):
                lip[bidx] = 1.0
                lip = blur_attr(lip, ed, 2); lip = np.clip(lip * 3.0, 0, 1)
                P = P - N * (0.03 * lip)[:, None]
                set_co(me, P)
    set_alpha(P, ed)                                   # difusion en METROS: igual en cada copia aunque la densidad cambie
    # ---- datos por vertice
    rloc, rm, ph, tt, om = soft_owner(P, prims)
    occ = np.zeros(len(P))
    for h, w in ((0.10, 1.0), (0.28, 0.9), (0.65, 0.7), (1.4, 0.5)):
        hh = h * (1.0 if fam not in ('far', 'shell') else 3.0)
        occ += w * np.clip(hh - sdf_hard(P + N * hh, solid_arr), 0, hh) / hh
    ao = np.exp(-0.75 * occ)
    thin = np.clip(1.0 - (rloc - 0.05) / 0.45, 0, 1) ** 1.5
    Ld = np.zeros_like(P); Ld[:, 0] = GLOW_AHEAD[0]; Ld[:, 1] = GLOW_AHEAD[1] - P[:, 1]; Ld[:, 2] = GLOW_AHEAD[2] - P[:, 2]
    Ld /= np.linalg.norm(Ld, axis=1)[:, None]
    sh = np.ones(len(P))
    for tt_ in (0.5, 1.1, 2.0, 3.4, 5.5, 8.5):
        sh = np.minimum(sh, np.clip(0.5 + 2.2 * sdf_hard(P + Ld * tt_, solid_arr, exclude_mass=om) / tt_, 0, 1))
    sh = blur_attr(sh, ed, 8); ao = blur_attr(ao, ed, 2); thin = blur_attr(thin, ed, 2)
    # MASCARA del oleaje: dos capas son mallas distintas; si el oleaje (cada capa con su longitud de onda) las junta, se
    # cruzan con un filo duro. Cerca de otra capa la piel no ondula: a < 0.15 m queda quieta, a > 0.65 m ondula entera.
    oth = [q for q in SOLID if q['fam'] != fam and not q.get('host')]
    if oth:
        osa = (np.array([q['a'][:] for q in oth], np.float64), np.array([q['b'][:] for q in oth], np.float64),
               np.array([q['r'] for q in oth]), np.array([q['mass'] for q in oth]))
        d_oth = sdf_hard(P, osa)
    else:
        d_oth = np.full(len(P), 9.0)
    mask = np.clip((d_oth - 0.15) / 0.5, 0, 1); mask = mask * mask * (3 - 2 * mask)
    mask = blur_attr(mask, ed, 4)
    inside_other = int((d_oth < 0.0).sum()); near_other = int((d_oth < 0.15).sum())
    # radio para la amplitud del oleaje: el de la masa, acotado por el local (una bolita no se infla como su duena),
    # y MUY suavizado sobre la malla: un escalon de amplitud entre dos lobulos arrugaba la union
    ampr = blur_attr(np.minimum(rm, 2.5 * rloc), ed, 24)
    stalk = np.clip(tt, 0, 1) if fam == 'drops' else np.zeros(len(P))
    # CONCAVIDAD (pliegues): en un pliegue concavo la piel queda de canto como en una silueta y el borde iluminado se
    # encendia en estrias. Curvatura ~ 4 (Laplaciano . normal) / arista^2 (1/m, + concavo); 0 = plano o convexo,
    # 1 = pliegue de radio <= ~0,35 m. El PS apaga el borde con esto.
    acc = np.zeros_like(P); cnt = np.zeros(len(P)); le = np.zeros(len(P))
    np.add.at(acc, ed[:, 0], P[ed[:, 1]]); np.add.at(acc, ed[:, 1], P[ed[:, 0]])
    np.add.at(cnt, ed[:, 0], 1); np.add.at(cnt, ed[:, 1], 1)
    Le = np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1)
    np.add.at(le, ed[:, 0], Le); np.add.at(le, ed[:, 1], Le)
    cnt = np.maximum(cnt, 1); le = le / cnt
    kap = 4.0 * ((acc / cnt[:, None] - P) * N).sum(1) / np.maximum(le * le, 1e-6)
    kap = blur_attr(kap, ed, 3)
    concav = np.clip((kap - 0.4) / 2.5, 0, 1)
    concav = blur_attr(concav, ed, 3)
    concav = np.maximum(concav, lip)               # tampoco borde iluminado en el labio
    # ---- binario
    n = len(P)
    vt = np.zeros(n, dtype=[('pos', '<f4', 3), ('nrm', '<i2', 4), ('col', 'u1', 4), ('ext', '<f4', 3), ('aux', 'u1', 4)])
    vt['pos'] = P
    vt['nrm'][:, :3] = np.round(N * 32767).astype(np.int16); vt['nrm'][:, 3] = np.round(stalk * 32767).astype(np.int16)
    vt['col'] = np.round(np.clip(np.stack([sh, ao, thin, mask], 1), 0, 1) * 255).astype(np.uint8)
    vt['ext'] = np.stack([ampr, np.full(len(P), LAM[fam]), ph], 1)
    vt['aux'][:, 0] = np.round(concav * 255).astype(np.uint8)
    L = np.linalg.norm(P[ed[:, 0]] - P[ed[:, 1]], axis=1)
    dist = np.hypot(P[:, 1], P[:, 2])
    info = dict(name=fam, per=PER, km=list(KM), n=int(n), ntri=int(len(tri)), stride=40, concav_p95=float(np.percentile(concav, 95)), concav_frac=float((concav > 0.3).mean()), prims=len(prims), res=RES[fam],
                raw_verts=int(raw_v), cull_verts=int(cull_v),
                bmin=[float(x) for x in P.min(0)], bmax=[float(x) for x in P.max(0)],
                min_dist=float(dist.min()), edge_p50=float(np.median(L)), edge_p05=float(np.percentile(L, 5)), edge_p95=float(np.percentile(L, 95)),
                field_resid_blender_p99=float(np.percentile(np.abs(F0), 99)), field_resid_final_max=float(np.abs(Fr).max()),
                flipped_area=flipped_frac, inside_other=inside_other, near_other=near_other, secs=round(time.time() - t0, 1))
    head = json.dumps(info).encode()
    head += b' ' * ((4 - len(head) % 4) % 4)
    with open(os.path.join(OUT, 'claro_%s.bin' % fam), 'wb') as f:
        f.write(b'CLRO'); f.write(np.uint32(len(head)).tobytes()); f.write(head)
        f.write(vt.tobytes()); f.write(tri.astype('<u4').tobytes())
    if me is not None:
        bpy.data.meshes.remove(me)
    print('LAYER', json.dumps(info))
    return info


def main():
    global SOLID
    layout()
    base = [p for p in PRIMS if not p.get('ghost')]
    print('GHOSTS', sum(1 for p in PRIMS if p.get('ghost')), 'FAT_LOBES', sum(1 for p in PRIMS if 'ca' in p))
    SOLID = replicate(base, KS)
    PRIMS[:] = replicate(base, KM)
    solid_arr = (np.array([p['a'][:] for p in SOLID], np.float64), np.array([p['b'][:] for p in SOLID], np.float64),
                 np.array([p['r'] for p in SOLID]), np.array([p['mass'] for p in SOLID]))
    with open(os.path.join(OUT, 'cell_prims.json'), 'w') as f:
        json.dump([dict(kind=p['kind'], fam=p['fam'], a=list(p['a']), b=list(p['b']), r=p['r']) for p in base], f)
    todo = [l for l in LAYERS if not ONLY or l in ONLY.split(',')]
    for fam in todo:
        build_layer(fam, solid_arr)
    print('BASE_PRIMS', len(base), {f: sum(1 for p in base if p['fam'] == f) for f in LAYERS})


SOLID = []
main()
