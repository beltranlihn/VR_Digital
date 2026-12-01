# export_contenedor.py — deja el CONTENEDOR y el HUD nuevo LISTOS PARA IMPORTAR en Unreal (Quest 3) → ParaImportar/ContenedorHUD
# (Beltrán, 2026-11-23: "guarda este modelo listo para que el director lo integre"). Sin las esferas: entran desde Unreal.
#
# Por cada uno (contenedor | hud):
#   SK_<X>_SC.fbx       malla baja con esqueleto (raíz) + MORPH TARGETS de la aparición y del peso + animaciones:
#                       A_<X>_Armado_SC (1,6 s) · A_<X>_Desarmado_SC (1,2 s) · A_<X>_Peso_SC (0,7 s)
#                       dos secciones: el cuerpo (M_<X>_SC, texturas) y las gotas de carga (M_<X>Carga_SC, contrato de UV)
#   SM_<X>_Piezas_SC.fbx  las piezas sueltas armadas (estáticas), mismo origen
#   T_<X>_BC.png / _N.png  color (juntas + espalda) · normal (DirectX) horneados desde el modelo alto (SDF)
# La APARICIÓN: cada pieza crece desde el centro como en la vista previa (nada se estira). Con malla fija se hace con
# morph targets por cuadros clave: los vértices que todavía no "nacieron" se juntan sobre el frente de crecimiento
# (caras de área 0: no se ven) y el frente avanza. Entre dos cuadros clave, mezcla lineal.
# Uso: blender -b -P export_contenedor.py -- <contenedor|hud|ambos>
import bpy, bmesh, os, sys, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'QuestExport')))
import gen_contenedor2 as G
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
WHICH = argv[0] if argv else 'ambos'
DST = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'ContenedorHUD'))
RC = 0.256 / 7.5             # m: el HUD nuevo mide lo mismo que el de hoy (25,6 cm locales); el contenedor, igual de grande
TEX = 2048
THK = 0.10
REPORT = {}
FPS = Q.FPS                  # 60
D_ARM, D_DES, D_PESO = 1.6, 1.2, 0.7


def cl(x):
    return np.clip(x, 0.0, 1.0)


def ease(x):
    x = cl(x); return 1 - (1 - x) ** 3


def backe(x, k=0.7):
    x = cl(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def sint(fs, k=0.004):
    d = fs[0]
    for x in fs[1:]:
        d = G.smax(d, x, k)
    return d


# ------------------------------------------------------------------ piezas (SDF en unidades RC; forma final, vacía)
def defs(kind):
    if kind == 'disc':
        pods = [0.0]; full = G.body_sdf('disc', pods, [0.0]); L = 1.0
    else:
        pods = [-G.HUD_D, G.HUD_D]; full = G.body_sdf('hud', pods, [0.0, 0.0]); L = G.HUD_D + 1.0
    J = lambda p: G.joint_z(p, kind)
    zb = lambda p: G.SLAB_B + G.SLAB_TILT * p[:, 0] / L
    zc, rr = G.cradle(0.0)
    zc1, rr1 = G.cradle(1.0)
    sh_i = lambda p, cx: G.sd_sphere(p, (cx, 0, zc), rr) - THK
    # 🔴 el hueco que dejan el aro/canto/espalda llega hasta la CUNA HONDA (w = 1): así la membrana tiene dónde bajar con el
    # peso (si no, la atraviesa la espalda maciza y salen anillos oscuros). Queda tapado por la membrana.
    cav_i = lambda p, cx: np.minimum(sh_i(p, cx), G.sd_sphere(p, (cx, 0, zc1), rr1) - THK - 0.01)
    shell = lambda p: np.min([cav_i(p, cx) for cx in pods], axis=0)
    rpod = lambda p, cx: np.sqrt((p[:, 0] - cx) ** 2 + p[:, 1] ** 2)
    rmin = lambda p: np.min([rpod(p, cx) for cx in pods], axis=0)
    P = []
    xs = (-1.08, 1.08) if kind == 'disc' else (-G.HUD_D - 1.08, G.HUD_D + 1.08)
    for i, cx in enumerate(pods):
        nm = 'Membrana' if kind == 'disc' else ('MembranaIzq', 'MembranaDer')[i]
        P.append(dict(name=nm, f=(lambda cx_: lambda p: sint([full(p), sh_i(p, cx_), rpod(p, cx_) - G.MEM_J]))(cx),
                      lo=(cx - 1.0, -1.0, -0.78), hi=(cx + 1.0, 1.0, 0.22), pod=cx))
    if kind == 'hud':
        P.append(dict(name='Marco', f=lambda p: sint([full(p), J(p) - p[:, 2], G.MEM_J - rmin(p)]),
                      lo=(xs[0], -1.08, -0.10), hi=(xs[1], 1.08, 0.22)))
    else:
        # contenedor solo: con la membrana vacía el plato se come casi toda la cara → cara + canto = un solo ARO
        # (la junta inclinada sigue dibujada en el color)
        P.append(dict(name='Aro', f=lambda p: sint([full(p), zb(p) - p[:, 2], -shell(p)]),
                      lo=(xs[0], -1.08, -0.32), hi=(xs[1], 1.08, 0.22)))
    if kind == 'hud':
        P.append(dict(name='Canto', f=lambda p: sint([full(p), p[:, 2] - J(p), zb(p) - p[:, 2], -shell(p)]),
                      lo=(xs[0], -1.08, -0.32), hi=(xs[1], 1.08, 0.08)))
    P.append(dict(name='Espalda', f=lambda p: sint([full(p), p[:, 2] - zb(p), -shell(p)]),
                  lo=(xs[0], -1.08, -0.80), hi=(xs[1], 1.08, -0.12)))
    return dict(kind=kind, pods=pods, full=full, J=J, zb=zb, P=P, L=L)


def radial_profile(f, cx, rs):
    p, _ = G.trace_front(f, np.column_stack([cx + rs, np.zeros_like(rs)]))
    return p[:, 2]


# ------------------------------------------------------------------ colapsos (frente de crecimiento) en unidades RC
def collapse_radial(V, cx, rgrow, prof_r, prof_z, depth_max, zfloor=None):
    """Vértices más allá de rgrow (desde el centro cx) se juntan sobre el círculo rgrow, conservando su hondura bajo la
    superficie de arriba (así el borde del disco que crece tiene su espesor)."""
    V = V.copy(); dx = V[:, 0] - cx; r = np.hypot(dx, V[:, 1])
    out = r > rgrow
    if out.any():
        ztop_r = np.interp(r[out], prof_r, prof_z); ztop_g = np.interp(rgrow, prof_r, prof_z)
        d = np.clip(ztop_r - V[out, 2], 0, depth_max)
        s = np.where(r[out] > 1e-9, rgrow / np.maximum(r[out], 1e-9), 0)
        V[out, 0] = cx + dx[out] * s; V[out, 1] = V[out, 1] * s
        V[out, 2] = ztop_g - d
        if zfloor is not None:
            V[out, 2] = np.maximum(V[out, 2], zfloor(V[out]))
    return V


def to_outline(W, kind, z):
    """Cada vértice a su punto más cercano del contorno (círculo o píldora), a la altura z: caras de área 0."""
    W = W.copy()
    qx = np.clip(W[:, 0], -G.HUD_D, G.HUD_D) if kind == 'hud' else np.zeros(len(W))
    dx = W[:, 0] - qx; dy = W[:, 1]; d = np.maximum(np.hypot(dx, dy), 1e-9)
    W[:, 0] = qx + dx / d; W[:, 1] = dy / d; W[:, 2] = z
    return W


def shapes_container(D, V, pid, t, prof):
    """Posición de cada vértice (RC) en el tiempo t del armado. pid: 1 membrana · 2 cara · 3 canto · 4 espalda."""
    V = V.copy()
    pr, pz = prof
    m = pid == 1
    if m.any():
        V[m] = collapse_radial(V[m], 0.0, G.MEM_J * float(ease(t / 0.35)), pr, pz, THK + 0.05)
    m = pid == 2                                               # aro: hilo en el borde de la membrana → crece hacia
    if m.any():                                                # afuera y se levanta; después baja el canto
        rf = G.MEM_J + (1.25 - G.MEM_J) * float(ease((t - 0.15) / 0.45))
        s = float(ease((t - 0.40) / 0.40))
        W = V[m].copy(); r0 = np.hypot(W[:, 0], W[:, 1]); inner = r0 < G.MEM_J
        if inner.any():                                # el núcleo de adentro (bajo la membrana) crece hacia adentro con el canto
            rn = G.MEM_J - (G.MEM_J - r0[inner]) * s
            W[inner, 0] *= rn / np.maximum(r0[inner], 1e-9); W[inner, 1] *= rn / np.maximum(r0[inner], 1e-9)
        W = collapse_radial(W, 0.0, rf, pr, pz, 0.6)
        Jv = D['J'](W); up = W[:, 2] > Jv
        W[up, 2] = Jv[up] + (W[up, 2] - Jv[up]) * float(backe((t - 0.18) / 0.45))
        W[:, 2] = np.maximum(W[:, 2], Jv - (Jv - D['zb'](W) + 0.02) * s)
        V[m] = W
    for p_, t0, dur, depth in ((4, 0.55, 0.45, 0.62),):
        m = pid == p_
        if m.any():
            s = float(ease((t - t0) / dur)); W = V[m]
            zcut = (D['J'](W) - (D['J'](W) - D['zb'](W) + 0.02) * s) if p_ == 3 else (D['zb'](W) - depth * s)
            W[:, 2] = np.maximum(W[:, 2], zcut)
            V[m] = W
    return V


def shapes_hud(D, V, pid, t, prof):
    """pid: 1 membrana izq · 2 membrana der · 5 marco · 3 canto · 4 espalda · 6 lámina."""
    V = V.copy(); pr, pz = prof
    for p_, cx in ((1, -G.HUD_D), (2, G.HUD_D)):
        m = pid == p_
        if m.any():
            V[m] = collapse_radial(V[m], cx, G.MEM_J * float(ease((t - 0.45) / 0.35)), pr, pz, THK + 0.05)
    m = pid == 6                                               # lámina: gota → disco → píldora ∩ ventana
    if m.any():
        b = (G.WIN_HY + 0.05) * float(ease(t / 0.28)); a = 2.2 * float(ease((t - 0.12) / 0.38))
        W = V[m]; qx = np.clip(W[:, 0], -a, a); dx = W[:, 0] - qx; dy = W[:, 1]; d = np.hypot(dx, dy)
        o = d > b; sc_ = np.where(d[o] > 1e-9, b / np.maximum(d[o], 1e-9), 0)
        W[o, 0] = qx[o] + dx[o] * sc_; W[o, 1] = dy[o] * sc_; V[m] = W
    m = pid == 5                                               # marco: crece desde la ventana hacia el contorno
    if m.any():
        g = 3.0 * float(ease((t - 0.22) / 0.50)); W = V[m].copy()
        for _ in range(14):
            w2 = G.window2d(W); o = w2 > g + 1e-4
            if not o.any():
                break
            e = 1e-3; gx = (G.window2d(W[o] + [e, 0, 0]) - G.window2d(W[o] - [e, 0, 0])) / (2 * e)
            gy = (G.window2d(W[o] + [0, e, 0]) - G.window2d(W[o] - [0, e, 0])) / (2 * e)
            n2 = np.maximum(gx * gx + gy * gy, 1e-6)
            W[o, 0] -= 0.8 * (w2[o] - g) * gx / n2; W[o, 1] -= 0.8 * (w2[o] - g) * gy / n2
        moved = np.linalg.norm(W[:, :2] - V[m][:, :2], axis=1) > 1e-6
        ztop_front = G.FACE_Z + G.DOME
        W[moved, 2] = np.clip(W[moved, 2], D['J'](W[moved]), ztop_front)
        Jv = D['J'](W); W[:, 2] = Jv + (W[:, 2] - Jv) * float(backe((t - 0.25) / 0.45))
        V[m] = W
    for p_, t0, dur, depth in ((3, 0.55, 0.40, None), (4, 0.65, 0.40, 0.62)):
        m = pid == p_
        if m.any():
            s = float(ease((t - t0) / dur)); W = V[m]
            zcut = (D['J'](W) - (D['J'](W) - D['zb'](W) + 0.02) * s) if p_ == 3 else (D['zb'](W) - depth * s)
            W[:, 2] = np.maximum(W[:, 2], zcut)
            V[m] = W
    return V


def drop_timing(kind, k):
    # 🔴 cada gota tarda 0,36 s (crece 0,32 y sube con 0,06 de retraso): la ÚLTIMA tiene que terminar en 1,6 s, si no el
    # último cuadro del armado no es la pose armada
    return (0.80 + 0.11 * k) if kind == 'disc' else (0.90 + 0.085 * k)


# ------------------------------------------------------------------ armar un asset
def build_asset(kind):
    T0 = time.time()
    X = 'Contenedor' if kind == 'disc' else 'HUD2'
    rep = REPORT.setdefault(X, {})
    D = defs(kind)
    sc = bpy.context.scene
    mats = {'Cuerpo': G.body_material(), 'Lente': G.glass_edge('M_HUD2Lamina_SC', G.COL['Lente'], 0.16, 0.45, 0.9)}
    # 1) piezas altas (metros) con sus atributos de juntas
    pid_of = {'Membrana': 1, 'MembranaIzq': 1, 'MembranaDer': 2, 'Aro': 2, 'Marco': 5, 'Canto': 3, 'Espalda': 4}
    TARGET = {'Membrana': 3000, 'MembranaIzq': 2600, 'MembranaDer': 2600, 'Aro': 3600, 'Marco': 5000, 'Canto': 2400, 'Espalda': 3200}
    highs, lows = [], []
    h = 0.007 if kind == 'disc' else 0.010
    for pc in D['P']:
        Vh, Qh = G.surface_nets(pc['f'], pc['lo'], pc['hi'], h)
        attrs = G.band_attrs(Vh, D['kind'] if kind == 'hud' else 'disc', D['pods'], [0.0] * len(D['pods']))
        hi_ = G.mesh_from('HIGH_' + pc['name'], Vh * RC, Qh, [mats['Cuerpo']])
        G.add_attrs(hi_, *attrs)
        highs.append(hi_)
        lo_, n0, n1 = Q.decimate_copy(hi_, 'LOW_' + pc['name'], TARGET[pc['name']])
        Q.set_point_attr(lo_, 'PID', float(pid_of[pc['name']]))
        lows.append(lo_); rep.setdefault('tris', {})[pc['name']] = [n0, n1]
    body = Q.join(lows, f'SK_{X}_SC')
    Q.unwrap(body, 0.004)
    mt = Q.bake_material(body, f'M_{X}_SC')
    sc.cycles.samples = 8
    t0 = time.time()
    img_bc = Q.new_image(f'T_{X}_BC', TEX, data=False)
    Q.bake(body, highs, img_bc, 'DIFFUSE', 0.0012, 0.004, pass_filter={'COLOR'})
    img_n = Q.new_image(f'T_{X}_N', TEX)
    Q.bake(body, highs, img_n, 'NORMAL', 0.0012, 0.004)
    bc = Q.pixels(img_bc); bc[..., 3] = 1.0
    nn = Q.pixels(img_n); nn[..., 1] = 1.0 - nn[..., 1]; nn[..., 3] = 1.0          # DirectX
    p_bc, p_n = os.path.join(DST, f'T_{X}_BC.png'), os.path.join(DST, f'T_{X}_N.png')
    Q.save_png(img_bc, p_bc, bc); Q.save_png(img_n, p_n, nn)
    rep['bake_s'] = round(time.time() - t0, 1)
    nt = mt.node_tree; bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ib = nt.nodes['BAKE_IMG']; ib.image = bpy.data.images.load(p_bc, check_existing=False)
    nt.links.new(ib.outputs['Color'], bsdf.inputs['Base Color'])
    for o in highs:
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    # 2) lámina (HUD): pieza propia, translúcida
    lam = None
    if kind == 'hud':
        fg = lambda q: np.maximum(G.window2d(q) + 0.012, np.abs(q[:, 2] - G.GLASS_Z) - 0.006)
        Vg, Qg = G.surface_nets(fg, (-2.4, -0.9, G.GLASS_Z - 0.04), (2.4, 0.9, G.GLASS_Z + 0.04), 0.02)
        lam_hi = G.mesh_from(f'HIGH_{X}_Lamina', Vg * RC, Qg, [mats['Lente']])
        lam, _, _ = Q.decimate_copy(lam_hi, f'SK_{X}_Lamina', 900)          # placa delgada: liviana
        bpy.data.objects.remove(lam_hi, do_unlink=True); bpy.context.view_layer.update()
        lam.data.materials[0].name = f'M_{X}Lamina_SC'
        Q.set_point_attr(lam, 'PID', 6.0)
        Q.unwrap(lam)
    # 3) gotas: malla aparte con el contrato de UV (U = etapa + avance, V = 0 borde → 1 lomo)
    cx_d = 0.0 if kind == 'disc' else G.HUD_D
    full = D['full']
    dV, dF, dUV = [], [], []
    for k in range(5):
        Vd, Fd, tt = G.drop_verts(k, full, cx=cx_d)
        n0 = sum(len(v) for v in dV)
        dV.append(Vd); dF.append(Fd + n0)
        fr = np.repeat(np.linspace(0.0, 1.0, G.NRA)[:, None], G.NCU, 1).ravel()
        dUV.append(np.column_stack([k + np.clip(tt, 0, 0.9999), fr]))
    DV = np.concatenate(dV); DF = np.concatenate(dF); DUV = np.concatenate(dUV)
    drops = G.mesh_from(f'SK_{X}_Gotas', DV * RC, DF, [bpy.data.materials.new(f'M_{X}Carga_SC')])
    uv = drops.data.uv_layers.new(name='UV0')
    li = np.zeros(len(drops.data.loops), np.int32); drops.data.loops.foreach_get('vertex_index', li)
    uv.data.foreach_set('uv', DUV[li].astype(np.float32).ravel())
    # 4) morph targets: cuadros clave de la aparición por pieza + el peso
    import gen_contenedor2  # noqa
    prof_r = np.linspace(0, 1.35, 300)
    prof0 = (prof_r, radial_profile(G.body_sdf('disc', [0.0], [0.0]), 0.0, prof_r))
    prof1 = (prof_r, radial_profile(G.body_sdf('disc', [0.0], [1.0]), 0.0, prof_r))
    # huesos INTERRUPTOR: la pieza está en escala 0 (invisible) hasta su turno y pasa a 1 en el cuadro en que empieza a
    # crecer (los morphs hacen el crecimiento). Así no se ve una lámina aplanada antes de tiempo.
    SW = {'espalda': (4, 0.55)} if kind == 'disc' else {'canto': (3, 0.55), 'espalda': (4, 0.65)}
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.02)]
    for bn in SW:
        bones.append(dict(name=bn, matrix=Matrix.Identity(4), length=0.01, parent='root'))
    rig = Q.build_rig(f'SK_{X}_SC_Rig', bones)
    objs = [body, drops] + ([lam] if lam else [])
    for ob in objs:
        pidv = Q.get_point_attr(ob.data, 'PID') if 'PID' in ob.data.attributes else np.full(len(ob.data.vertices), 9.0)
        wts = {'root': np.ones(len(ob.data.vertices))}
        for bn, (pp, _) in SW.items():
            sel = np.abs(pidv - pp) < 0.5
            wts[bn] = sel.astype(float); wts['root'] = wts['root'] * (~sel)
        Q.skin(ob, rig, wts)
    base = {ob.name: Q.get_co(ob.data) / RC for ob in objs}
    pids = {ob.name: (Q.get_point_attr(ob.data, 'PID') if 'PID' in ob.data.attributes else np.full(len(ob.data.vertices), 9.0)) for ob in objs}
    shapes_fn = shapes_container if kind == 'disc' else shapes_hud
    # ventanas de tiempo de cada pieza (inicio, fin) y cuántos cuadros clave
    if kind == 'disc':
        win = {'membrana': ([1], 0.0, 0.35, 8), 'aro': ([2], 0.15, 0.80, 11), 'espalda': ([4], 0.55, 1.00, 6)}
    else:
        win = {'lamina': ([6], 0.0, 0.50, 9), 'marco': ([5], 0.22, 0.72, 9), 'membranas': ([1, 2], 0.45, 0.80, 7),
               'canto': ([3], 0.55, 0.95, 6), 'espalda': ([4], 0.65, 1.05, 6)}
    keys = []                                       # (nombre, prop, tiempos, índice)
    for ob in objs:
        ob.shape_key_add(name='Basis', from_mix=False)
    def add_key(name, per_obj):
        for ob in objs:
            sk = ob.shape_key_add(name=name, from_mix=False)
            co = per_obj.get(ob.name, base[ob.name]) * RC
            sk.data.foreach_set('co', co.astype(np.float32).ravel())
            sk.slider_min, sk.slider_max = 0.0, 1.5
            drv = sk.driver_add('value').driver; drv.type = 'AVERAGE'
            var = drv.variables.new(); var.name = 'w'; var.type = 'SINGLE_PROP'
            var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = f'["{name}"]'
        rig[name] = 0.0
    timeline = {}
    for nm, (pl, ta, tb, nk) in win.items():
        times = list(np.linspace(ta, tb, nk))[:-1]            # el último es la forma final (= base)
        timeline[nm] = (times, tb)
        for i, tk in enumerate(times):
            per = {}
            for ob in objs:
                Vb = base[ob.name]; pid = pids[ob.name]; sel = np.isin(pid, pl)
                if not sel.any():
                    continue
                Vt = shapes_fn(D, Vb, pid, tk, prof0)
                W = Vb.copy(); W[sel] = Vt[sel]; per[ob.name] = W
            add_key(f'{nm}_{i}', per)
    # gotas (forma exacta: misma topología con 'grow')
    for k in range(5):
        t0 = drop_timing(kind, k)
        times = list(np.linspace(t0, t0 + 0.36, 6))[:-1]
        timeline[f'gota{k}'] = (times, t0 + 0.36)
        for i, tk in enumerate(times):
            gg = float(ease((tk - t0) / 0.32)); hg = max(float(ease((tk - t0 - 0.06) / 0.30)), 0.02)
            W = base[drops.name].copy()
            Vk, _, _ = G.drop_verts(k, full, cx=cx_d, grow=max(gg, 1e-3), hgrow=hg)
            n0 = sum(len(dV[j]) for j in range(k)); W[n0:n0 + len(Vk)] = Vk
            if gg < 1e-3:                                     # todavía no nació: colapsada en su cola
                W[n0:n0 + len(Vk)] = Vk.mean(0)
            add_key(f'gota{k}_{i}', {drops.name: W})
    # el PESO: la membrana cede (w 0 → 1) — para el contenedor solo y, en el HUD, uno por lado
    def peso_key(name, side_cx, pid_sel):
        per = {}
        Vb = base[body.name]; pid = pids[body.name]; sel = np.isin(pid, pid_sel)
        W = Vb.copy(); r = np.hypot(W[sel, 0] - side_cx, W[sel, 1])
        fall = 1 - np.clip((r - 0.72) / (G.MEM_J - 0.72), 0, 1) ** 2 * (3 - 2 * np.clip((r - 0.72) / (G.MEM_J - 0.72), 0, 1))
        W[sel, 2] += (np.interp(r, prof1[0], prof1[1]) - np.interp(r, prof0[0], prof0[1])) * fall
        per[body.name] = W
        if abs(side_cx - cx_d) < 1e-6:
            fullw = G.body_sdf('disc', [0.0], [1.0]) if kind == 'disc' else G.body_sdf('hud', D['pods'], [0.0, 1.0])
            Wd = np.concatenate([G.drop_verts(k, fullw, cx=cx_d)[0] for k in range(5)])
            per[drops.name] = Wd
        add_key(name, per)
    if kind == 'disc':
        peso_key('peso', 0.0, [1])
    else:
        peso_key('peso_izq', -G.HUD_D, [1]); peso_key('peso_der', G.HUD_D, [2])
    for ob in objs:
        ob.data.shape_keys.use_relative = True
    # 5) animaciones
    def props_at(t, peso=0.0):
        out = {}
        for nm, (times, tend) in timeline.items():
            ws = np.zeros(len(times))
            if t <= times[0]:
                ws[0] = 1.0
            elif t < tend:
                tt_ = list(times) + [tend]
                i = max(j for j in range(len(times)) if tt_[j] <= t)
                a = (t - tt_[i]) / (tt_[i + 1] - tt_[i])
                ws[i] = 1 - a
                if i + 1 < len(times):
                    ws[i + 1] = a
            for i, wv in enumerate(ws):
                out[f'{nm}_{i}'] = float(wv)
        for pk in ('peso', 'peso_izq', 'peso_der'):
            if pk in rig.keys():
                out[pk] = float(peso)
        return out
    sc.render.fps = FPS
    def pose(t):
        out = {'root': Matrix.Identity(4)}
        for bn, (_, t0) in SW.items():
            sc_ = 1.0 if t >= t0 - 1e-6 else 1e-4
            out[bn] = Matrix.Diagonal((sc_, sc_, sc_, 1.0))
        return out
    ident = lambda f: pose(99.0)
    order = [['root'], list(SW.keys())]
    nA, nD, nP = int(D_ARM * FPS), int(D_DES * FPS), int(D_PESO * FPS)
    Q.key_action(rig, f'A_{X}_Armado_SC', nA, lambda f: pose(f / FPS), order, lambda f: props_at(f / FPS))
    Q.key_action(rig, f'A_{X}_Desarmado_SC', nD, lambda f: pose(D_ARM * (1 - f / nD)), order, lambda f: props_at(D_ARM * (1 - f / nD)))
    def peso_curve(u):
        return float(ease(u / 0.55)) if u < 0.55 else 1.0 + 0.06 * math.sin(math.pi * min(1.0, (u - 0.55) / 0.45))
    Q.key_action(rig, f'A_{X}_Peso_SC', nP, ident, order, lambda f: props_at(99.0, peso_curve(f / nP)))
    rep['huesos'] = [b['name'] for b in bones]
    for k_ in list(rig.keys()):
        if isinstance(rig[k_], float):
            rig[k_] = 0.0
    rep['morphs'] = len(body.data.shape_keys.key_blocks) - 1
    rep['tris_total'] = sum(Q.tri_count(o.data) for o in objs)
    # 6) FBX: esqueleto + mallas (con morphs y animaciones) · piezas estáticas
    for o in list(sc.objects):
        o.hide_set(o not in objs + [rig])
    Q.export_fbx(os.path.join(DST, f'SK_{X}_SC.fbx'), [rig] + objs, anim=True)
    statics = []
    for ob in objs:
        so = bpy.data.objects.new(ob.name.replace('SK_', 'SM_') + '_Est', ob.data.copy()); Q.link(so)
        so.shape_key_clear(); statics.append(so)
    Q.export_fbx(os.path.join(DST, f'SM_{X}_Piezas_SC.fbx'), statics, anim=False)
    # 7) datos para el LEEME
    co = Q.get_co(body.data)
    rep['tamano_cm'] = [round(float(co[:, i].max() - co[:, i].min()) * 100, 2) for i in range(3)]
    rep['timeline'] = {k: [round(float(x), 3) for x in v[0]] + [round(float(v[1]), 3)] for k, v in timeline.items()}
    rep['s'] = round(time.time() - T0, 1)
    return dict(rig=rig, objs=objs, statics=statics)


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException:
        pass
    os.makedirs(DST, exist_ok=True); os.makedirs(os.path.join(DST, 'preview'), exist_ok=True)
    out = {}
    for kind in (('disc', 'hud') if WHICH == 'ambos' else (('disc',) if WHICH == 'contenedor' else ('hud',))):
        out[kind] = build_asset(kind)
        for o in out[kind]['objs'] + [out[kind]['rig']] + out[kind]['statics']:
            o.hide_set(True); o.hide_render = True
    for o in bpy.data.objects:
        o.hide_set(False); o.hide_render = False
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'ContenedorHUD_Quest.blend'))
    json.dump(REPORT, open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('CE_REPORT ' + json.dumps(REPORT)[:6000])
