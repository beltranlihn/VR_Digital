"""Entorno de Mind v2, PRUEBA DE ESTUDIO: "claro de masas" (masas sueltas por capas en vez de un tubo de una sola piel).

Blender 5.2 headless:
  blender.exe -b --factory-startup --python tools/tunel_mind_v2/gen_claro.py -- <outdir> <docsdir> [seed=5] [views=ref,vr] [t=0]

Que hace:
  1. Compone la escena por reglas (sembrado): marco cercano (masas de 1,5-2,6 m a 4-6 m), suelo de lomas, masas medias con
     bolas con cuello, pared lejana, gotas con tallo y una neurona DE RELLENO (solo para ver el encuadre; no es la aprobada).
  2. Poligoniza cada capa con metaballs de Blender (una familia por capa, cada una con su resolucion), suaviza (Taubin) y
     descarta las caras que nunca miran al asiento.
  3. Hornea POR VERTICE lo que en Unreal iria en el vertex color: R = sombra de la luz del fondo (entre masas),
     G = oclusion de contacto, B = "delgadez" (para la translucidez falsa).
  4. Sombrea con un grafo SOLO EMISIVO (unlit) que es la misma formula que iria en el Custom PS de Unreal: luz envolvente
     posicional + rampa de 3 tonos + borde rasante + translucidez falsa + niebla hacia el color de la bruma en la direccion
     de la mirada. Sin luces, sin rebotes: lo que se ve es la formula.
  5. Escribe stats.json (vertices y triangulos por capa, antes y despues del descarte) y las capturas.

Convencion: ojo del espectador en el origen, mira hacia +X, izquierda +Y, arriba +Z. Metros.
"""
import bpy, bmesh, sys, os, math, json, random
import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('out_claro')
DOCS = os.path.abspath(ARGS[1]) if len(ARGS) > 1 else OUT
KV = dict(a.split('=', 1) for a in ARGS[2:] if '=' in a)
SEED = int(KV.get('seed', '5'))
VIEWS = KV.get('views', 'ref,vr').split(',')
TIME = float(KV.get('t', '0'))          # segundos: mueve el oleaje y la cinta de gotas (prueba de movimiento)
TAG = KV.get('tag', '')
os.makedirs(OUT, exist_ok=True)

T = 0.6                                  # umbral de las metaballs


def q_of(s):
    """Radio visible / radio del elemento para una bola sola de rigidez s (campo de Blender: s(1-d2/r2)^3 = T)."""
    return math.sqrt(1.0 - (T / s) ** (1.0 / 3.0))


# ------------------------------------------------------------------ parametros del look (sRGB hex -> lineal al usarlos)
LOOK = dict(
    ColShadow='#1D1A3A', ColMid='#43366A', ColLit='#7E6499', ColRim='#C4A2CC', ColSSS='#B98DB6',
    HazeGlow='#A688B0', HazeFar='#5A4B80', HazeDark='#262247',
    GlowPos=(16.0, 0.8, 2.0),            # la luz del fondo, como PUNTO (m): da el borde claro del lado del claro
    GlowDir=(0.985, 0.075, 0.155),       # direccion del resplandor de la bruma
    GlowPow=9.0, GlowAmt=0.9, GlowStretch=0.45,
    Wrap=0.75, AmbTop=0.10, AmbBot=0.07, OccAmt=0.9, ShadowAmt=0.35,
    RimPow=2.6, RimAmt=1.0, SSSAmt=0.5,
    FogStart=3.5, FogDist=26.0, FogMax=0.95,
)
RES = dict(near=float(KV.get('near', '0.12')), nearback=0.20, floor=0.30, mid=0.15, far=0.90, drops=0.04, neuron=0.03)
MIN_DIST = 1.9                            # ninguna superficie a menos de esto del ojo (m)

rng = random.Random(SEED)
PRIMS = []                                # dict(kind, a, b, r, s, fam, mass)
MASS = [0]


def lin(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def D(theta, phi):
    """Direccion a 'theta' grados del eje +X; 'phi' gira alrededor del eje (0 izquierda, 90 arriba, 180 derecha, -90 abajo)."""
    a, r = math.radians(theta), math.radians(phi)
    return Vector((math.cos(a), math.sin(a) * math.cos(r), math.sin(a) * math.sin(r)))


def rand_unit():
    while True:
        v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
        if 0.05 < v.length < 1.0:
            return v.normalized()


def ball(c, r, fam, mass, s=3.0):
    PRIMS.append(dict(kind='ball', a=Vector(c), b=Vector(c), r=r, s=s, fam=fam, mass=mass))


def caps(a, b, r, fam, mass, s=2.2):
    PRIMS.append(dict(kind='caps', a=Vector(a), b=Vector(b), r=r, s=s, fam=fam, mass=mass))


def axis_clear(c, r, x_from=1.0):
    """Distancia libre entre la bola y el corredor central (el eje +X). Negativo = lo invade."""
    if c.x < x_from - r:
        return 99.0
    return math.hypot(c.y, c.z) - r


def mass(center, R, fam, n_sec=3, n_small=1, corridor=2.6, flat=1.0, s_main=3.0):
    """Una masa = bola principal + lobulos fundidos + bolitas con cuello que miran al corredor."""
    MASS[0] += 1
    mid = MASS[0]
    c = Vector(center)
    ball(c, R, fam, mid, s=s_main)
    to_axis = Vector((0.4, -c.y, -c.z))
    to_axis = to_axis.normalized() if to_axis.length > 1e-3 else Vector((1, 0, 0))
    placed = [(c, R)]
    tries = 0
    while len(placed) < 1 + n_sec and tries < 80:
        tries += 1
        u = (rand_unit() + to_axis * 0.55).normalized()        # los lobulos, mas del lado del corredor: borde festoneado
        r = R * rng.uniform(0.34, 0.62)
        p = c + u * (R + r) * rng.uniform(0.74, 0.95)
        if p.length - r < MIN_DIST or axis_clear(p, r) < corridor:
            continue
        if any((p - pc).length < 0.75 * (r + pr) * 0.6 for pc, pr in placed[1:]):
            continue
        ball(p, r, fam, mid, s=s_main)
        placed.append((p, r))
    k = 0
    tries = 0
    while k < n_small and tries < 60:
        tries += 1
        pc, pr = rng.choice(placed)
        u = (to_axis * 0.8 + rand_unit() * 0.7).normalized()
        r = R * rng.uniform(0.13, 0.22)
        p = pc + u * (pr + r) * rng.uniform(1.08, 1.22)
        if p.length - r < MIN_DIST or axis_clear(p, r) < corridor - 0.5:
            continue
        if any((p - qc).length < (r + qr) * 0.98 for qc, qr in placed if qc is not pc):
            continue
        ball(p, r, fam, mid, s=2.0)
        caps(pc + u * pr * 0.92, p, r * 0.36, fam, mid, s=2.0)      # el cuello
        placed.append((p, r))
        k += 1
    return mid, placed


def layout():
    # ---- marco cercano: 8 masas alrededor del eje, a distancias DISTINTAS (sin anillo cerrado), mas 4 detras
    def ring(n, d_rng, R_rng, edge_rng, th_back=None):
        got = []
        tries = 0
        while len(got) < n and tries < 400:
            tries += 1
            d = rng.uniform(*d_rng); R = rng.uniform(*R_rng)
            if th_back is None:
                th = rng.uniform(*edge_rng) + math.degrees(math.asin(min(R / d, 0.95)))   # borde interior a 'edge' grados del eje
            else:
                th = rng.uniform(*th_back)
            ph = rng.uniform(-180, 180)
            c = D(th, ph) * d
            if d - R < MIN_DIST + 0.3 or any((c - gc).length < (R + gr) * 1.05 for gc, gr in got):
                continue
            got.append((c, R))
            mass(c, R, 'near' if th_back is None else 'nearback', n_sec=rng.choice((2, 3, 3)), n_small=rng.choice((0, 1, 1, 2)), corridor=2.3, s_main=5.0)
        return got
    ring(9, (3.8, 5.0), (1.05, 1.6), (29, 38))       # sub-capa A: el marco, cerca del borde de la vista
    ring(10, (5.6, 8.2), (1.4, 2.3), (19, 27))       # sub-capa B: detras y mas adentro: siluetas que se solapan
    ring(9, (4.5, 8.0), (1.6, 2.8), None, th_back=(92, 165))   # detras del asiento
    # ---- suelo: lomas enormes y bajas que se alejan (solo se ven las cimas)
    for i in range(13):
        x = -6 + i * 3.6 + rng.uniform(-1.2, 1.2)
        y = rng.uniform(-8, 8)
        R = rng.uniform(3.5, 7.0)
        top = -rng.uniform(1.9, 2.5) if x < 6 else (-rng.uniform(1.4, 2.3) if x < 18 else -rng.uniform(1.0, 3.0))
        MASS[0] += 1
        ball((x, y, top - R), R, 'floor', MASS[0], s=4.0)
    # ---- masas medias: 6-16 m, fuera del corredor; con lobulos y bolas con cuello
    n = 0
    tries = 0
    mids = []
    while n < 22 and tries < 900:
        tries += 1
        x = rng.uniform(6.5, 20.0)
        ph = rng.uniform(-180, 180)
        R = rng.uniform(0.75, 1.85)
        rho = rng.uniform(3.3, 7.5) + R * 0.6
        c = Vector((x, rho * math.cos(math.radians(ph)), rho * math.sin(math.radians(ph))))
        if rho - R < 2.9 or any((c - m[0]).length < (R + m[1]) * 1.25 for m in mids):
            continue
        mid, placed = mass(c, R, 'mid', n_sec=rng.choice((1, 2, 2, 3)), n_small=rng.choice((1, 1, 2)), corridor=2.7)
        mids.append((c, R, mid, placed))
        n += 1
    # ---- pared lejana: 16-60 m, masas grandes; el corredor se abre con la distancia (el claro)
    n = 0
    tries = 0
    fars = []
    while n < 30 and tries < 900:
        tries += 1
        x = rng.uniform(16.0, 60.0)
        ph = rng.uniform(-180, 180)
        R = rng.uniform(2.0, 6.0) * (1.0 + 0.012 * x)
        rho = rng.uniform(0.0, 22.0) + R + 2.6 + 0.07 * (x - 16.0)
        c = Vector((x, rho * math.cos(math.radians(ph)), rho * math.sin(math.radians(ph))))
        if any((c - m[0]).length < (R + m[1]) * 0.8 for m in fars):
            continue
        mid, placed = mass(c, R, 'far', n_sec=rng.choice((1, 2, 3)), n_small=0, corridor=3.0)
        fars.append((c, R, mid, placed))
        n += 1
    # ---- gotas con tallo: nacen de masas medias y lejanas cercanas, apuntan al corredor
    hosts = mids + [f for f in fars if f[0].x < 30]
    n = 0
    tries = 0
    while n < 16 and tries < 800:
        tries += 1
        c, R, mid, placed = rng.choice(hosts)
        pc, pr = rng.choice(placed)
        far_k = 1.0 + max(pc.x - 10.0, 0.0) * 0.07           # las lejanas, mas grandes: se tienen que ver
        to_axis = Vector((rng.uniform(-0.6, 0.2), -pc.y, -pc.z)).normalized()
        u = (to_axis * 0.9 + rand_unit() * 0.75).normalized()
        L = rng.uniform(0.7, 2.1) * far_k
        rb = rng.uniform(0.13, 0.30) * far_k
        rs = max(0.035, rb * rng.uniform(0.13, 0.18))
        root = pc + u * pr * 0.9
        bend = (rand_unit() * 0.28 * L)
        mid_p = root + u * L * 0.5 + bend
        tip = root + u * L + bend * 0.4
        if axis_clear(tip, rb) < 2.6 or tip.x < 8.0:
            continue
        if any(p['fam'] in ('mid', 'far', 'drops') and p['kind'] == 'ball' and p['a'] != pc and (tip - p['a']).length < p['r'] + rb * 2.2 for p in PRIMS):
            continue
        MASS[0] += 1
        did = MASS[0]
        caps(root, mid_p, rs, 'drops', did)
        caps(mid_p, tip, rs, 'drops', did)
        ball(tip, rb, 'drops', did, s=2.4)
        if rng.random() < 0.3:                                # rama con una segunda gota mas chica
            u2 = (u + rand_unit() * 0.9).normalized()
            tip2 = mid_p + u2 * L * 0.55
            caps(mid_p, tip2, rs * 0.85, 'drops', did)
            ball(tip2, rb * 0.6, 'drops', did, s=2.4)
        n += 1
    # ---- neurona de RELLENO (no es la aprobada): cuerpo + brazos ahusados con bulbo, a 7,5 m
    MASS[0] += 1
    nid = MASS[0]
    nc = Vector((7.5, 0.15, 0.05))
    ball(nc, 0.62, 'neuron', nid, s=2.4)
    ball(nc + Vector((0.1, 0.32, -0.12)), 0.45, 'neuron', nid, s=2.4)
    r2 = random.Random(11)
    for i in range(8):
        g = 2.39996 * i
        zz = 1 - 2 * (i + 0.5) / 8
        u = Vector((zz * 0.55, math.cos(g) * math.sqrt(1 - zz * zz), math.sin(g) * math.sqrt(1 - zz * zz))).normalized()
        L = r2.uniform(1.0, 2.2)
        side = u.cross(Vector((0.3, 0.5, 0.8))).normalized() * r2.uniform(-0.35, 0.35) * L
        p0 = nc + u * 0.45
        p1 = nc + u * (0.45 + L * 0.35) + side * 0.5
        p2 = nc + u * (0.45 + L * 0.7) + side
        p3 = nc + u * (0.45 + L) + side * 0.8
        caps(p0, p1, 0.075, 'neuron', nid)
        caps(p1, p2, 0.05, 'neuron', nid)
        caps(p2, p3, 0.04, 'neuron', nid)
        ball(p3, r2.uniform(0.12, 0.27), 'neuron', nid, s=2.4)


# ------------------------------------------------------------------ malla por familia
def family_mesh(fam, res):
    mb = bpy.data.metaballs.new(fam + '_MB')
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = T
    for p in PRIMS:
        if p['fam'] != fam:
            continue
        q = q_of(p['s'])
        if p['kind'] == 'ball':
            el = mb.elements.new(type='BALL')
            el.co = p['a']
        else:
            el = mb.elements.new(type='CAPSULE')
            d = p['b'] - p['a']
            el.co = (p['a'] + p['b']) * 0.5
            el.size_x = d.length * 0.5
            el.rotation = d.normalized().to_track_quat('X', 'Z')
        el.radius = p['r'] / q
        el.stiffness = p['s']
    ob = bpy.data.objects.new(fam + '_MBo', mb)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(mb)
    me.name = 'SM_Claro_' + fam
    return me


def taubin_np(me, iters=8, lam=0.5, mu=-0.53):
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(np.float64)
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1); deg = np.maximum(deg, 1)[:, None]
    for it in range(iters * 2):
        f = lam if it % 2 == 0 else mu
        acc = np.zeros_like(co)
        np.add.at(acc, ed[:, 0], co[ed[:, 1]]); np.add.at(acc, ed[:, 1], co[ed[:, 0]])
        co += (acc / deg - co) * f
    me.vertices.foreach_set('co', co.astype(np.float32).ravel())
    me.update()


def cull_backfaces(me, margin=0.25):
    """Borra las caras que nunca miran al asiento (ojo en el origen, con margen para el movimiento de la cabeza)."""
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    dead = []
    for f in bm.faces:
        c = f.calc_center_median()
        if f.normal.dot(-c) < -margin * c.length:
            dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(me); bm.free()
    me.update()


def sdf_np(P, prims):
    """Distancia a la union DURA de las primitivas (radios visibles). P (n,3) -> (n,)."""
    A = np.array([p['a'][:] for p in prims]); B = np.array([p['b'][:] for p in prims]); R = np.array([p['r'] for p in prims])
    AB = B - A
    L2 = np.maximum((AB * AB).sum(1), 1e-9)
    out = np.full(len(P), 1e9)
    for s in range(0, len(P), 20000):
        p = P[s:s + 20000]
        pa = p[:, None, :] - A[None]
        t = np.clip((pa * AB[None]).sum(2) / L2[None], 0, 1)
        d = np.linalg.norm(pa - t[..., None] * AB[None], axis=2) - R[None]
        out[s:s + 20000] = d.min(1)
    return out


def bake_vertex_data(me, fam):
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(np.float64)
    no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3).astype(np.float64)
    solid = [p for p in PRIMS if p['fam'] != 'neuron'] if fam != 'neuron' else PRIMS
    # G: oclusion de contacto (pliegues entre lobulos y entre masas vecinas)
    occ = np.zeros(n)
    for h, w in ((0.10, 1.0), (0.28, 0.9), (0.65, 0.7), (1.4, 0.5)):
        occ += w * np.clip(h - sdf_np(co + no * h, solid), 0, h) / h
    ao = np.exp(-0.75 * occ)
    # B: delgadez = radio de la primitiva duena (chica = traslucida)
    own = [p for p in PRIMS if p['fam'] == fam]
    A = np.array([p['a'][:] for p in own]); B = np.array([p['b'][:] for p in own]); R = np.array([p['r'] for p in own])
    Mid = np.array([p['mass'] for p in own])
    AB = B - A; L2 = np.maximum((AB * AB).sum(1), 1e-9)
    owner_r = np.empty(n); owner_m = np.empty(n, np.int64)
    for s in range(0, n, 20000):
        p = co[s:s + 20000]
        pa = p[:, None, :] - A[None]
        t = np.clip((pa * AB[None]).sum(2) / L2[None], 0, 1)
        d = np.linalg.norm(pa - t[..., None] * AB[None], axis=2) - R[None]
        i = d.argmin(1)
        wgt = np.exp(-(d - d.min(1)[:, None]) / 0.10)
        owner_r[s:s + 20000] = (wgt * R[None]).sum(1) / wgt.sum(1); owner_m[s:s + 20000] = Mid[i]
    thin = np.clip(1.0 - (owner_r - 0.05) / 0.75, 0, 1) ** 1.5
    # R: sombra de la luz del fondo, solo ENTRE masas (la propia no se da sombra: eso ya lo hace la luz envolvente)
    gp = np.array(LOOK['GlowPos'])
    Ld = gp[None] - co; Ld /= np.linalg.norm(Ld, axis=1)[:, None]
    sh = np.ones(n)
    masses = np.array([p['mass'] for p in solid])
    for um in np.unique(owner_m):
        sel = np.where(owner_m == um)[0]
        others = [p for p, m in zip(solid, masses) if m != um]
        if not len(sel) or not others:
            continue
        v = np.ones(len(sel))
        for tt in (0.5, 1.1, 2.0, 3.4, 5.5, 8.5):
            v = np.minimum(v, np.clip(0.5 + 2.2 * sdf_np(co[sel] + Ld[sel] * tt, others) / tt, 0, 1))
        sh[sel] = v
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2)
    deg = np.zeros(n); np.add.at(deg, ed[:, 0], 1); np.add.at(deg, ed[:, 1], 1); deg = np.maximum(deg, 1)
    def blur(a, it):
        for _ in range(it):
            acc = np.zeros(n); np.add.at(acc, ed[:, 0], a[ed[:, 1]]); np.add.at(acc, ed[:, 1], a[ed[:, 0]])
            a = 0.5 * a + 0.5 * acc / deg
        return a
    sh = blur(sh, 10); ao = blur(ao, 2); thin = blur(thin, 3)
    col = np.stack([sh, ao, thin, np.ones(n)], 1).astype(np.float32)
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', col.ravel())
    return dict(ao_mean=float(ao.mean()), sh_mean=float(sh.mean()), thin_mean=float(thin.mean()))


def animate_np(me, t, fam):
    """Prueba del movimiento (lo que en Unreal seria el WPO): oleaje de baja frecuencia a lo largo de la normal cuya fase
    viaja hacia el espectador (-X). No cambia la topologia."""
    if t == 0.0 or fam == 'neuron':
        return
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3).astype(np.float64)
    no = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3).astype(np.float64)
    adv = 0.55 * t                                               # avance integrado (m): 0,55 m/s
    amp = dict(near=0.20, nearback=0.20, floor=0.22, mid=0.11, far=0.40, drops=0.03)[fam]     # <= ~10 % del radio tipico
    lam = dict(near=4.2, nearback=4.2, floor=6.0, mid=4.6, far=11.0, drops=4.6)[fam]        # >= ~3 radios: si no, se arruga
    k = 2 * math.pi / lam
    x = co[:, 0] + adv
    d = np.sin(k * x + 1.3 * np.sin(k * 0.6 * co[:, 1] + 0.4 * t)) * np.cos(k * 0.7 * co[:, 2] + 0.25 * t + 1.1 * np.sin(k * 0.5 * x))
    d += 0.5 * np.sin(k * 1.9 * x + 2.0 + k * 1.3 * co[:, 1]) * np.sin(k * 1.6 * co[:, 2] - 0.3 * t)
    co += no * (amp * d)[:, None]
    me.vertices.foreach_set('co', co.astype(np.float32).ravel())
    me.update()


# ------------------------------------------------------------------ material: SOLO emisivo, la formula del PS
class G:
    def __init__(s, nt):
        s.nt = nt; s.N = nt.nodes; s.L = nt.links

    def _set(s, inp, v):
        if isinstance(v, bpy.types.NodeSocket):
            s.L.new(v, inp)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and inp.type == 'RGBA':
            inp.default_value = (*v, 1.0)
        else:
            inp.default_value = v

    def m(s, op, a, b=None, c=None, clamp=False):
        n = s.N.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        s._set(n.inputs[0], a)
        if b is not None: s._set(n.inputs[1], b)
        if c is not None: s._set(n.inputs[2], c)
        return n.outputs[0]

    def vm(s, op, a, b=None, scale=None):
        n = s.N.new('ShaderNodeVectorMath'); n.operation = op
        s._set(n.inputs[0], a)
        if b is not None: s._set(n.inputs[1], b)
        if scale is not None: s._set(n.inputs['Scale'], scale)
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs['Vector']

    def mix(s, f, a, b):
        n = s.N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.clamp_factor = True
        s._set(n.inputs[0], f); s._set(n.inputs[6], a); s._set(n.inputs[7], b)
        return n.outputs[2]

    def sat(s, a):
        return s.m('ADD', a, 0.0, clamp=True)


def haze(g, dv):
    """Color de la bruma en la direccion de la mirada 'dv': oscura en la periferia, clara y rosada hacia el claro, con el
    resplandor estirado en vertical. Es a la vez el 'cielo' y el color al que tiende la niebla (asi no hay costura)."""
    K = LOOK
    st = (1.0, 1.0, K['GlowStretch'])
    gd = Vector(K['GlowDir']).normalized()
    gds = Vector((gd.x, gd.y, gd.z * K['GlowStretch'])).normalized()
    dvs = g.vm('NORMALIZE', g.vm('MULTIPLY', dv, st))
    ca = g.vm('DOT_PRODUCT', dvs, tuple(gds))
    core = g.m('POWER', g.sat(ca), K['GlowPow'])
    wide = g.m('MULTIPLY', g.m('ADD', g.m('MULTIPLY', g.vm('DOT_PRODUCT', dv, tuple(gd)), 0.5), 0.5, clamp=True), 1.0)
    wide = g.m('MULTIPLY', wide, wide)
    base = g.mix(wide, lin(K['HazeDark']), lin(K['HazeFar']))
    return g.mix(g.m('MULTIPLY', core, K['GlowAmt']), base, lin(K['HazeGlow']))


def build_material(name, part, tint=1.0):
    K = LOOK
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    g = G(nt)
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    V = geo.outputs['Incoming']                                   # hacia la camara
    dv = g.vm('SCALE', V, scale=-1.0)
    hz = haze(g, dv)
    if part == 'sky':
        col = hz
    else:
        Nn = geo.outputs['Normal']
        Pp = geo.outputs['Position']
        att = nt.nodes.new('ShaderNodeAttribute'); att.attribute_type = 'GEOMETRY'; att.attribute_name = 'Col'
        sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(att.outputs['Color'], sep.inputs[0])
        sh, ao, thin = sep.outputs[0], sep.outputs[1], sep.outputs[2]
        Lp = g.vm('NORMALIZE', g.vm('SUBTRACT', K['GlowPos'], Pp))  # luz POSICIONAL (en Unreal: en el VS, interpolada)
        ndl = g.vm('DOT_PRODUCT', Nn, Lp)
        w = g.m('DIVIDE', g.m('ADD', ndl, K['Wrap']), 1.0 + K['Wrap'], clamp=True)
        w = g.m('MULTIPLY', g.m('MULTIPLY', w, w), g.m('SUBTRACT', 3.0, g.m('MULTIPLY', w, 2.0)))      # termina suave
        w = g.m('MULTIPLY', w, g.m('ADD', 1.0 - K['ShadowAmt'], g.m('MULTIPLY', sh, K['ShadowAmt'])))
        sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(Nn, sx.inputs[0])
        up = g.m('ADD', g.m('MULTIPLY', sx.outputs[2], 0.5), 0.5)
        k = g.m('ADD', w, g.m('MULTIPLY', up, K['AmbTop']))
        k = g.m('ADD', k, g.m('MULTIPLY', g.m('SUBTRACT', 1.0, up), K['AmbBot']))       # rebote rosado del suelo
        k = g.m('MULTIPLY', k, g.m('ADD', 1.0 - K['OccAmt'], g.m('MULTIPLY', ao, K['OccAmt'])))
        k = g.sat(g.m('MULTIPLY', k, tint))
        lo = g.mix(k, lin(K['ColShadow']), lin(K['ColMid']))
        hi = g.mix(k, lin(K['ColMid']), lin(K['ColLit']))
        col = g.mix(k, lo, hi)                                    # rampa de 3 tonos (el matiz gira de azul a rosa)
        ndv = g.sat(g.vm('DOT_PRODUCT', Nn, V))
        rim = g.m('POWER', g.m('SUBTRACT', 1.0, ndv), K['RimPow'])                  # borde ANCHO y suave (no una linea)
        tow = g.m('ADD', g.m('MULTIPLY', ndl, 0.5), 0.5, clamp=True)
        tow = g.m('MULTIPLY', tow, tow)
        rim = g.m('MULTIPLY', g.m('MULTIPLY', rim, tow), g.m('ADD', 0.45, g.m('MULTIPLY', ao, 0.55)))
        col = g.mix(g.m('MULTIPLY', rim, K['RimAmt']), col, lin(K['ColRim']))
        back = g.sat(g.vm('DOT_PRODUCT', dv, Lp))                 # mirando hacia la luz: lo delgado se enciende
        sss = g.m('MULTIPLY', g.m('MULTIPLY', g.m('MULTIPLY', back, back), thin), K['SSSAmt'])
        col = g.mix(sss, col, lin(K['ColSSS']))
        cam = nt.nodes.new('ShaderNodeCameraData')
        dist = cam.outputs['View Distance']
        fog = g.m('SUBTRACT', 1.0, g.m('EXPONENT', g.m('DIVIDE', g.m('MAXIMUM', g.m('SUBTRACT', dist, K['FogStart']), 0.0), -K['FogDist'])))
        col = g.mix(g.m('MULTIPLY', fog, K['FogMax']), col, hz)
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(col, em.inputs['Color'])
    out = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0], out.inputs['Surface'])
    return mat


# ------------------------------------------------------------------ render
def setup_render():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'GPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
        for d in prefs.devices: d.use = True
    except Exception:
        pass
    sc.cycles.samples = 16
    sc.cycles.max_bounces = 0
    sc.cycles.use_denoising = False
    sc.view_settings.view_transform = 'Standard'                  # sin tonemapper, como el APK
    sc.view_settings.look = 'None'
    sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
    sc.world.node_tree.nodes.get('Background').inputs['Color'].default_value = (0, 0, 0, 1)
    cam = bpy.data.cameras.new('CamSeat'); cam.lens_unit = 'FOV'; cam.clip_start = 0.05; cam.clip_end = 2000
    co = bpy.data.objects.new('CamSeat', cam); sc.collection.objects.link(co); sc.camera = co
    return co


def shot(cam, name, yaw, pitch, fov, w, h, pos=(0, 0, 0)):
    sc = bpy.context.scene
    cam.data.angle = math.radians(fov)
    cam.location = pos
    d = Vector((math.cos(math.radians(pitch)) * math.cos(math.radians(yaw)), math.cos(math.radians(pitch)) * math.sin(math.radians(yaw)), math.sin(math.radians(pitch))))
    cam.rotation_euler = d.to_track_quat('-Z', 'Z').to_euler()
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.render.filepath = name if os.path.isabs(name) else os.path.join(DOCS, name)
    bpy.ops.render.render(write_still=True)
    print('RENDER', sc.render.filepath)


def main():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    layout()
    stats = dict(seed=SEED, prims=len(PRIMS), fam={})
    mats = dict(body=build_material('M_Claro', 'mass'), neuron=build_material('M_Claro_Neuron', 'mass', tint=1.25), sky=build_material('M_Claro_Sky', 'sky'))
    for fam, res in RES.items():
        me = family_mesh(fam, res)
        raw_v, raw_f = len(me.vertices), len(me.polygons)
        taubin_np(me, 8 if fam not in ('drops', 'neuron') else 4)
        if fam != 'neuron':
            cull_backfaces(me, 0.25 if fam in ('near', 'nearback', 'floor') else 0.12)
        else:
            bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free()
        animate_np(me, TIME, fam)
        info = bake_vertex_data(me, fam)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        me.materials.append(mats['neuron'] if fam == 'neuron' else mats['body'])
        ob = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(ob)
        stats['fam'][fam] = dict(res=res, prims=sum(1 for p in PRIMS if p['fam'] == fam), raw_verts=raw_v, raw_faces=raw_f,
                                 verts=len(me.vertices), tris=len(me.polygons), **info)
        print('FAM', fam, stats['fam'][fam])
    env = [f for f in stats['fam'] if f != 'neuron']
    stats['env_verts'] = sum(stats['fam'][f]['verts'] for f in env)
    stats['env_tris'] = sum(stats['fam'][f]['tris'] for f in env)
    # cielo: esfera invertida con la bruma (como el Part 2 de Heart y el Part 1 de Valley)
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=400.0)
    sk = bpy.data.meshes.new('SM_Claro_Sky'); bm.to_mesh(sk); bm.free()
    sk.materials.append(mats['sky'])
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('SM_Claro_Sky', sk))
    with open(os.path.join(OUT, 'stats%s.json' % TAG), 'w') as f:
        json.dump(stats, f, indent=1)
    print('STATS', json.dumps({k: v for k, v in stats.items() if k != 'fam'}))
    cam = setup_render()
    if 'ref' in VIEWS:
        shot(cam, 'estudio_v2_prueba%s.png' % TAG, 0, 0, 80, 1672, 941)
    if 'vr' in VIEWS:
        for nm, yaw, pitch in (('frente', 0, 0), ('izq', 65, 0), ('der', -65, 0), ('arriba', 0, 50), ('abajo', 0, -45), ('atras', 180, 0)):
            shot(cam, os.path.join(OUT, 'vr_%s%s.png' % (nm, TAG)), yaw, pitch, 100, 900, 900)
    if 'blend' in VIEWS:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'claro.blend'))


main()
