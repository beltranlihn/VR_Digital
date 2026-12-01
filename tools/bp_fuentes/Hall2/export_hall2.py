# export_hall2.py — deja el Hall v9 LISTO PARA IMPORTAR en Unreal (Quest 3) → ParaImportar/Hall2/
# Lo llama gen_hall2.py con HL_EXPORT=1, ya armada la escena (sin Alma: entra desde Unreal).
#
# La obra es unlit y el proyecto tiene r.MobileHDR=False (sin tonemapper): lo que se ve es el color emisivo tal cual.
# Por eso cada pieza iluminada lleva UNA textura con su LUZ FINAL horneada en Cycles (difuso directo + indirecto +
# emisión, sin brillos que dependen de la vista) y YA pasada por el mismo look del render (AgX Medium High Contrast,
# exposición −0,35) y con dither para que el degradado no haga bandas en 8 bits. En Unreal: Unlit, Emissive = textura.
#
# Piezas (todas con origen en el centro del piso del Hall, salvo la puerta, que lleva su origen en su centro):
#   Boveda (muro + cove + bóveda + aro del óculo + paso de la puerta + labio)  · textura
#   Piso                                                                         · textura (UV plana)
#   Base (el plato de la foto, 2,5 m)                                            · textura (con su luz rasante)
#   Capsula (fachada + labios + título)                                          · textura
#   Exterior (la cúpula negra)                                                   · negro unlit
#   Puerta (hoja de vidrio esmerilado, corre +X)                                 · material de vidrio del proyecto
#   LineasLuz (anillos del encofrado: cintas finas; UV1.x = número de anillo)    · emisivo animable (la ola)
#   Puntos (los pasantes del encofrado) · CirculoPiso · Cielo (disco del óculo) · Haz (cono del haz de luz)
import bpy, bmesh, os, sys, math, json, time, traceback
import numpy as np
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'QuestExport')))
import quest_export as Q

PKG = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'Hall2'))
BAKE_SAMPLES = int(os.environ.get('HL_BAKE_SAMPLES', '1024'))
TEX = int(os.environ.get('HL_TEX', '2048'))
PRE = 'SM_Hall2_'


def hexlin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def keep_faces(src, name, keep):
    me = src.data.copy(); me.name = name
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in keep], context='FACES')
    bm.to_mesh(me); bm.free()
    ob = Q.link(bpy.data.objects.new(name, me)); ob.matrix_world = src.matrix_world.copy()
    return ob


def orient(ob, mode, ref=(0.0, 0.0, 2.5)):
    """Normales explícitas (el render de Cycles pinta las dos caras y lo escondía; el horneado y Unreal usan UNA):
    'in'  = hacia el punto ref (interior del Hall: la bóveda es "estrellada" desde ahí) · 'out' = lejos de ref ·
    '+Z' / '-Y' = fijas · 'closed' = hacia afuera de cada sólido cerrado."""
    bm = bmesh.new(); bm.from_mesh(ob.data); P_ = Vector(ref)
    if mode == 'closed':
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    else:
        for f in bm.faces:
            if mode in ('in', 'out'):
                d = (P_ - f.calc_center_median()).dot(f.normal)
                bad = d < 0 if mode == 'in' else d > 0
            elif mode == '+Z':
                bad = f.normal.z < 0
            else:
                bad = f.normal.y > 0
            if bad:
                f.normal_flip()
    bm.to_mesh(ob.data); bm.free(); ob.data.update()


def apply_tf(ob):
    """Transformación a la malla: el objeto queda en el origen con identidad."""
    if ob.type != 'MESH':
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me.name = ob.name
        mats = [m for m in ob.data.materials]
        nob = Q.link(bpy.data.objects.new(ob.name + '_m', me)); nob.matrix_world = ob.matrix_world.copy()
        for m in mats:
            if m and m.name not in [x.name for x in me.materials if x]:
                me.materials.append(m)
        ob.hide_render = True; ob.hide_viewport = True
        ob = nob
    ob.data = ob.data.copy()
    ob.data.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    return ob


def uv_planar(ob, axes=(0, 1), scale=None, name='UV0'):
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name=name)
    co = Q.get_co(me)
    a, b = co[:, axes[0]], co[:, axes[1]]
    s = scale or max(a.max() - a.min(), b.max() - b.min())
    u = (a - (a.max() + a.min()) / 2) / s + 0.5; v = (b - (b.max() + b.min()) / 2) / s + 0.5
    vi = np.zeros(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', vi)
    uv.data.foreach_set('uv', np.stack([u[vi], v[vi]], 1).astype(np.float32).ravel())


def smart_uv(ob, margin=0.012):
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UV0')
    Q.select_only([ob], ob)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=margin, area_weight=0.0)
    bpy.ops.object.mode_set(mode='OBJECT')


def set_loop_uv(ob, U, V, wrap_u=None, wrap_v=None):
    """UV por vértice → por loop. wrap_u=(periodo, umbral): en las caras que cruzan la costura se suma el período a los
    valores chicos (con el wrap de la textura el muestreo queda continuo)."""
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name='UV0')
    data = np.zeros((len(me.loops), 2), dtype=np.float32)
    for p in me.polygons:
        li = list(p.loop_indices); vi = [me.loops[l].vertex_index for l in li]
        us = [U[v] for v in vi]; vs = [V[v] for v in vi]
        if wrap_u and max(us) - min(us) > wrap_u[1]:
            us = [x + wrap_u[0] if x < min(us) + wrap_u[1] and x < (max(us) + min(us)) / 2 else x for x in us]
        if wrap_v and max(vs) - min(vs) > wrap_v[1]:
            vs = [x + wrap_v[0] if x < (max(vs) + min(vs)) / 2 else x for x in vs]
        for l, a, b in zip(li, us, vs):
            data[l] = (a, b)
    uv.data.foreach_set('uv', data.ravel())


def uv_revolve(ob, prof, v0, v1, theta0=-math.pi / 2):
    """Bóveda: u = ángulo (costura en theta0 = la puerta, a la espalda de quien está sentado), v = recorrido del perfil."""
    P = np.array(prof, float); seg = np.diff(P, axis=0); sL = np.linalg.norm(seg, axis=1)
    cum = np.concatenate([[0], np.cumsum(sL)]); L = cum[-1]
    co = Q.get_co(ob.data); rz = np.stack([np.hypot(co[:, 0], co[:, 1]), co[:, 2]], 1)
    best_s = np.zeros(len(co)); best_d = np.full(len(co), 1e9)
    for k in range(len(seg)):
        t = np.clip(((rz - P[k]) @ seg[k]) / (sL[k] ** 2 + 1e-12), 0, 1)
        d = np.linalg.norm(rz - (P[k] + t[:, None] * seg[k]), axis=1)
        m = d < best_d; best_d[m] = d[m]; best_s[m] = cum[k] + t[m] * sL[k]
    U = ((np.arctan2(co[:, 1], co[:, 0]) - theta0) % (2 * math.pi)) / (2 * math.pi)
    U[U > 1.0 - 1e-5] = 0.0          # 🔴 la columna de la costura: exacta en 0 (si caía en 0,99999 la cara salía de la textura)
    V = v0 + (v1 - v0) * best_s / L
    set_loop_uv(ob, U, V, wrap_u=(1.0, 0.5))
    return float(best_d.max())


def uv_tunnel(ob, zc, u0, u1, v0, v1):
    co = Q.get_co(ob.data)
    th = ((np.arctan2(co[:, 2] - zc, co[:, 0]) + math.pi / 2) % (2 * math.pi)) / (2 * math.pi)   # costura abajo
    y = co[:, 1]; V = v0 + (v1 - v0) * (y - y.min()) / (y.max() - y.min())
    set_loop_uv(ob, u0 + (u1 - u0) * th, V, wrap_u=(u1 - u0, (u1 - u0) / 2))


def uv_tube(ob, n_around, u0, u1, v0, v1):
    """Tubo barrido (vértices i·n + k): u = a lo largo, v = alrededor."""
    nv = len(ob.data.vertices); N = nv // n_around
    idx = np.arange(nv); i = idx // n_around; k = idx % n_around
    set_loop_uv(ob, u0 + (u1 - u0) * i / N, v0 + (v1 - v0) * k / n_around,
                wrap_u=(u1 - u0, (u1 - u0) / 2), wrap_v=(v1 - v0, (v1 - v0) / 2))


def blur(px, it=2, wrap=False):
    """Caja 3×3 dos veces (≈ gaussiana suave): saca el grano del horneado sin cruzar islas (el margen es de 24 px)."""
    for _ in range(it):
        p = np.pad(np.pad(px, ((0, 0), (1, 1), (0, 0)), mode='wrap' if wrap else 'edge'), ((1, 1), (0, 0), (0, 0)), mode='edge')
        px = (p[:-2, :-2] + p[:-2, 1:-1] + p[:-2, 2:] + p[1:-1, :-2] + p[1:-1, 1:-1] + p[1:-1, 2:] +
              p[2:, :-2] + p[2:, 1:-1] + p[2:, 2:]) / 9.0
    return px


def dilate(px, iters=64, wrap=False):
    """Rellena TODO lo que no se horneó (alfa 0) con el promedio de los vecinos horneados, hacia afuera.
    🔴 Sin esto, entre islas muy juntas sobrevivía una franja negra que el suavizado y el filtrado de la textura
    metían en el borde: grietas oscuras en escalera sobre la base y la bóveda."""
    col = px[..., :3] * (px[..., 3:4] > 0.5); a = (px[..., 3] > 0.5).astype(np.float32)
    for _ in range(iters):
        if a.min() > 0.5:
            break
        if wrap:
            pc = np.pad(np.pad(col * a[..., None], ((0, 0), (1, 1), (0, 0)), mode='wrap'), ((1, 1), (0, 0), (0, 0)))
            pa = np.pad(np.pad(a, ((0, 0), (1, 1)), mode='wrap'), ((1, 1), (0, 0)))
        else:
            pc = np.pad(col * a[..., None], ((1, 1), (1, 1), (0, 0))); pa = np.pad(a, 1)
        sc_ = np.zeros_like(col); sa = np.zeros_like(a)
        for dy in (0, 1, 2):
            for dx in (0, 1, 2):
                sc_ += pc[dy:dy + a.shape[0], dx:dx + a.shape[1]]; sa += pa[dy:dy + a.shape[0], dx:dx + a.shape[1]]
        new = (a < 0.5) & (sa > 0)
        col[new] = sc_[new] / sa[new][:, None]; a[new] = 1.0
    px[..., :3] = col; px[..., 3] = 1.0
    return px


def bake_light(sc, ob, tex_name, rep, size=None, wrap=False):
    W_, H_ = size or (TEX, TEX)
    img = bpy.data.images.new(tex_name, W_, H_, alpha=True, float_buffer=True)
    img.pixels.foreach_set(np.zeros(W_ * H_ * 4, dtype=np.float32))     # alfa 0 = "no horneado"
    nodes = []
    for m in ob.data.materials:
        if m is None or m.node_tree is None:        # (el booleano deja un hueco de material para las caras del corte)
            continue
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n
        nodes.append((m, n))
    Q.select_only([ob], ob)
    t0 = time.time()
    bpy.ops.object.bake(type='COMBINED', pass_filter={'EMIT', 'DIRECT', 'INDIRECT', 'DIFFUSE'}, margin=24,
                        margin_type='ADJACENT_FACES', use_clear=False, target='IMAGE_TEXTURES')
    # 🔴 EXTEND dejaba GRIETAS oscuras en escalera en los bordes de las islas; ADJACENT_FACES rellena el margen con la
    # cara vecina en 3D (continuidad a través de la costura)
    for m, n in nodes:
        m.node_tree.nodes.remove(n)
    px = Q.pixels(img)
    rep_cov = float((px[..., 3] > 0.5).mean())
    px = dilate(px, wrap=wrap)
    raw_med = float(np.median(px[..., :3][px[..., :3].sum(-1) > 1e-4])) if (px[..., :3].sum(-1) > 1e-4).any() else 0.0
    px[..., :3] = blur(px[..., :3], wrap=wrap); px[..., 3] = 1.0
    img.pixels.foreach_set(px.ravel()); img.update()
    path = os.path.join(PKG, tex_name + '.png')
    img.save_render(path, scene=sc)          # 🔴 con el look del render (AgX, contraste, exposición) + dither
    rep[tex_name] = dict(s=round(time.time() - t0, 1), mediana_lineal=round(raw_med, 4), cubierto=round(rep_cov, 3))
    return path


def single_material(ob, mname):
    m = bpy.data.materials.get(mname) or bpy.data.materials.new(mname)
    ob.data.materials.clear(); ob.data.materials.append(m)
    ob.data.polygons.foreach_set('material_index', np.zeros(len(ob.data.polygons), dtype=np.int32))


def export_fbx(ob, name):
    Q.select_only([ob], ob)
    path = os.path.join(PKG, name + '.fbx')
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True, global_scale=1.0,
                             apply_scale_options='FBX_SCALE_NONE', object_types={'MESH'}, mesh_smooth_type='FACE',
                             use_tspace=False, use_mesh_modifiers=True, colors_type='NONE', add_leaf_bones=False,
                             bake_anim=False, path_mode='STRIP')
    return path


def ue_box(ob):
    co = Q.get_co(ob.data)
    mn, mx = co.min(0), co.max(0)
    # Blender (x, y, z) m → Unreal (x, −y, z) cm
    return dict(min_cm=[round(mn[0] * 100, 1), round(-mx[1] * 100, 1), round(mn[2] * 100, 1)],
                max_cm=[round(mx[0] * 100, 1), round(-mn[1] * 100, 1), round(mx[2] * 100, 1)],
                tamano_cm=[round((mx[0] - mn[0]) * 100, 1), round((mx[1] - mn[1]) * 100, 1), round((mx[2] - mn[2]) * 100, 1)])


def ribbons_lineas(ctx, K):
    """Las líneas de luz como CINTAS de 1 cm pegadas a la bóveda (8 mm adentro). UV0 = (largo 0..1, ancho 0..1);
    UV1 = (número de anillo, 0..1 de abajo hacia arriba) → la ola de luz se arma en el material."""
    IC = ctx['IC'](False)
    D = np.array([(r, z) for (r, z, m) in IC[20:]])
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    tgd = np.gradient(D, axis=0); tgd /= np.linalg.norm(tgd, axis=1, keepdims=True)
    nin = np.stack([-tgd[:, 1], tgd[:, 0]], 1)
    SV = list(np.arange(0.6, sl[-1] - 0.3, 0.55)); N = len(SV); SEG = 192
    verts, faces, uv0, uv1, rings = [], [], [], [], []
    for i, sv in enumerate(SV):
        r_ = float(np.interp(sv, sl, D[:, 0])); z_ = float(np.interp(sv, sl, D[:, 1]))
        tr = float(np.interp(sv, sl, tgd[:, 0])); tz = float(np.interp(sv, sl, tgd[:, 1]))
        nx = float(np.interp(sv, sl, nin[:, 0])); nz = float(np.interp(sv, sl, nin[:, 1]))
        c = (r_ + nx * 0.008, z_ + nz * 0.008)       # (8 mm: la pared de 128 lados queda hasta 2,4 mm adentro del círculo)
        lo = (c[0] - tr * 0.005, c[1] - tz * 0.005); hi = (c[0] + tr * 0.005, c[1] + tz * 0.005)
        base = len(verts)
        for k in range(SEG + 1):
            th = 2 * math.pi * k / SEG
            verts.append((lo[0] * math.cos(th), lo[0] * math.sin(th), lo[1]))
            verts.append((hi[0] * math.cos(th), hi[0] * math.sin(th), hi[1]))
        for k in range(SEG):
            a = base + 2 * k
            faces.append((a, a + 2, a + 3, a + 1))
        rings.append(dict(anillo=i, radio_m=round(r_, 3), altura_m=round(z_, 3)))
    me = bpy.data.meshes.new(PRE + 'LineasLuz_SC'); me.from_pydata(verts, [], faces); me.update()
    # que miren hacia el centro del cuarto
    p0 = me.polygons[0]; ctr = p0.center
    if p0.normal.dot(Vector((-ctr.x, -ctr.y, 0)).normalized()) < 0:
        for p in me.polygons:
            p.flip()
    l0 = me.uv_layers.new(name='UV0'); l1 = me.uv_layers.new(name='UV1')
    for p in me.polygons:
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            ring = vi // (2 * (SEG + 1)); k = (vi % (2 * (SEG + 1))) // 2; side = vi % 2
            l0.data[li].uv = (k / SEG, side)
            l1.data[li].uv = (float(ring), ring / max(1, N - 1))
    ob = Q.link(bpy.data.objects.new(PRE + 'LineasLuz_SC', me))
    return ob, rings


def discos_puntos(ctx, K):
    """Los pasantes del encofrado: discos de Ø 3,2 cm (8 lados) pegados a la superficie, mirando al cuarto."""
    IC = ctx['IC'](False)
    D = np.array([(r, z) for (r, z, m) in IC[20:]])
    sl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))])
    tgd = np.gradient(D, axis=0); tgd /= np.linalg.norm(tgd, axis=1, keepdims=True)
    nin = np.stack([-tgd[:, 1], tgd[:, 0]], 1)
    rows = []
    for zt in (1.7, 4.4):
        sv = float(np.interp(zt, D[:, 1], sl))
        rows.append((float(np.interp(sv, sl, D[:, 0])), zt, float(np.interp(sv, sl, nin[:, 0])), float(np.interp(sv, sl, nin[:, 1])), 0.42, True))
    rows.append((K['OCULUS_R'], K['APEX'] + K['RIM_H'] * 0.55, -1.0, 0.0, 0.38, False))
    bm = bmesh.new(); n_ = 0
    for (r_, z_, nx, nz, step, skip_door) in rows:
        n = int(2 * math.pi * r_ / step)
        for k in range(n):
            th = 2 * math.pi * (k + 0.5) / n
            if skip_door and math.sin(th) < -0.97 and z_ < 4.0:
                continue
            nrm = Vector((nx * math.cos(th), nx * math.sin(th), nz)).normalized()
            pos = Vector(((r_ + nx * 0.008) * math.cos(th), (r_ + nx * 0.008) * math.sin(th), z_ + nz * 0.008))
            rot = nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            res = bmesh.ops.create_circle(bm, cap_ends=True, radius=0.016, segments=8, matrix=Matrix.Translation(pos) @ rot)
            n_ += 1
    me = bpy.data.meshes.new(PRE + 'Puntos_SC'); bm.to_mesh(me); bm.free()
    ob = Q.link(bpy.data.objects.new(PRE + 'Puntos_SC', me))
    uv_planar(ob, (0, 1))
    return ob, n_


def run(ctx):
    rep = ctx['report'].setdefault('export', {})
    K = ctx['K']; M = ctx['M']
    os.makedirs(PKG, exist_ok=True); os.makedirs(os.path.join(PKG, 'preview'), exist_ok=True)
    sc = bpy.context.scene
    sc.cycles.samples = BAKE_SAMPLES
    sc.render.dither_intensity = 1.0
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
    sc.render.image_settings.color_depth = '8'
    shell, tun, fac, leaf, base = ctx['shell'], ctx['tun'], ctx['fac'], ctx['leaf'], ctx['base']
    T0 = time.time()

    # ---------- piezas
    # base: más liviana para el visor (la misma forma; 192 × 32 en vez de 480 × 56)
    import base_param
    S = K['BASE_S']
    NTH = 192
    vb, fb, _ = base_param.base_geometry(nth=NTH, nu=32)
    mb = bpy.data.meshes.new(PRE + 'Base_SC'); mb.from_pydata([(x * S, y * S, z * S) for (x, y, z) in vb], [], fb); mb.update()
    # UV polar SIN costuras visibles: u = fila (ángulo), v = recorrido de esa fila normalizado (disco → labio → canto)
    nr = (len(vb) - 1) // NTH
    rc = np.array(vb[:-1]).reshape(NTH, nr, 3)
    cumr = np.concatenate([np.zeros((NTH, 1)), np.cumsum(np.linalg.norm(np.diff(rc, axis=1), axis=2), axis=1)], 1)
    # (v con margen: en v = 0 el filtrado de la textura, que repite, mezclaba con la última fila → punto oscuro en el centro)
    Vb = np.append(0.006 + 0.988 * (cumr / cumr[:, -1:]).ravel(), 1.0); Ub = np.append(np.repeat(np.arange(NTH), nr) / NTH, 0.0)
    _tmp = Q.link(bpy.data.objects.new('__b', mb)); set_loop_uv(_tmp, Ub, Vb, wrap_u=(1.0, 0.5))
    bpy.data.objects.remove(_tmp, do_unlink=True)
    bmx = bmesh.new(); bmx.from_mesh(mb); bmesh.ops.remove_doubles(bmx, verts=bmx.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces[:]); bmx.to_mesh(mb); bmx.free()
    for p in mb.polygons:
        p.use_smooth = True
    # sin la cara de abajo (apoya en el piso, no se ve): le liberaba un cuarto de la textura
    bmx = bmesh.new(); bmx.from_mesh(mb)
    bmesh.ops.delete(bmx, geom=[f for f in bmx.faces if f.normal.z < -0.9 and f.calc_center_median().z < 0.01], context='FACES')
    bmx.to_mesh(mb); bmx.free()
    for m in base.data.materials:
        mb.materials.append(m)
    old = base.data; base.data = mb; bpy.data.meshes.remove(old); base.name = PRE + 'Base_SC'

    piso = keep_faces(shell, PRE + 'Piso_SC', {1}); orient(piso, '+Z')
    bov = keep_faces(shell, '__bov', {0, 5}); orient(bov, 'in')
    ext = keep_faces(shell, PRE + 'Exterior_SC', {2, 3, 4}); orient(ext, 'out')
    orient(tun, 'in')
    prof = [(r, z) for (r, z, m) in ctx['IC'](True)[17:]]          # del arranque del cove al borde del aro
    rep['uv_boveda_desvio_m'] = round(uv_revolve(bov, prof, 0.006, 0.88), 4)
    uv_tunnel(tun, K['DOOR_ZC'], 0.0, 0.48, 0.90, 0.99)
    parts = [bov, tun]
    lipo = bpy.data.objects.get('H2_LabioPuertaInt')
    if lipo:
        orient(lipo, 'closed')
        uv_tube(lipo, 16, 0.5, 0.98, 0.90, 0.99)
        parts.append(lipo)
    bov = Q.join(parts, PRE + 'Boveda_SC')
    shell.hide_render = True; shell.hide_viewport = True
    cap_parts = [fac] + [bpy.data.objects[n] for n in ('H2_LabioFachada', 'H2_AroVano') if n in bpy.data.objects]
    for o in cap_parts:
        orient(o, 'closed')
    tit = bpy.data.objects.get('H2_Titulo')
    if tit:
        tit = apply_tf(tit); orient(tit, '-Y'); cap_parts.append(tit)
    cap = Q.join(cap_parts, PRE + 'Capsula_SC')
    # exterior negro: solo silueta → liviano
    ext = apply_tf(ext)
    md = ext.modifiers.new('dec', 'DECIMATE'); md.ratio = 0.25
    Q.select_only([ext], ext); bpy.ops.object.modifier_apply(modifier='dec')
    # cielo, haz, puerta
    sky = apply_tf(ctx['sky']); sky.name = PRE + 'Cielo_SC'
    beam = apply_tf(ctx['beam']); beam.name = PRE + 'Haz_SC'
    co = Q.get_co(beam.data); zmn, zmx = co[:, 2].min(), co[:, 2].max()
    while beam.data.uv_layers:
        beam.data.uv_layers.remove(beam.data.uv_layers[0])
    luv = beam.data.uv_layers.new(name='UV0')
    for p in beam.data.polygons:
        for li in p.loop_indices:
            v = co[beam.data.loops[li].vertex_index]
            luv.data[li].uv = ((math.atan2(v[1], v[0]) / (2 * math.pi)) % 1.0, (v[2] - zmn) / (zmx - zmn))
    leaf.location = (0, 0, 0)
    leaf = apply_tf(leaf); leaf.name = PRE + 'Puerta_SC'
    lc = Q.get_co(leaf.data); ctr = (lc.min(0) + lc.max(0)) / 2
    leaf.data.transform(Matrix.Translation(Vector(-ctr)))
    uv_planar(leaf, (0, 2))
    # líneas de luz, puntos y círculo del piso: geometría nueva y liviana (las tubas del render eran pesadas)
    for o in list(bpy.data.objects):
        if o.name.startswith(('H2_Encofrado', 'H2_Puntos')):
            o.hide_render = True; o.hide_viewport = True
    lin, rings = ribbons_lineas(ctx, K)
    pts, n_pts = discos_puntos(ctx, K)
    circ = bpy.data.objects.get('H2_CirculoPiso')
    circ = apply_tf(circ); circ.name = PRE + 'CirculoPiso_SC'; uv_planar(circ, (0, 1)); orient(circ, '+Z')
    orient(leaf, 'closed')

    rep['normales'] = {o.name: round(float(np.mean([((Vector((0, 0, 2.5)) - p.center).dot(p.normal) > 0) for p in o.data.polygons])), 3)
                       for o in (bov, ext)}
    rep['normales']['piso_+Z'] = round(float(np.mean([p.normal.z > 0 for p in piso.data.polygons])), 3)
    # ---------- UV
    uv_planar(piso, (0, 1))
    smart_uv(cap)                                  # (la bóveda y la base ya llevan UV paramétrica)
    uv_planar(ext, (0, 1)); uv_planar(sky, (0, 1))

    # ---------- horneado: solo lo que aporta luz o la tapa (sin la hoja, el haz, las cintas, puntos ni círculo)
    for o in (leaf, beam, lin, pts, circ):
        o.hide_render = True
    bk = rep.setdefault('horneado', {})
    tex = {}
    for o, tn, sz, wr in ((piso, 'T_Hall2_Piso_Luz', None, False), (bov, 'T_Hall2_Boveda_Luz', (2 * TEX, TEX // 2), True),
                          (base, 'T_Hall2_Base_Luz', (TEX, TEX // 2), True), (cap, 'T_Hall2_Capsula_Luz', None, False)):
        tex[o.name] = os.path.basename(bake_light(sc, o, tn, bk, sz, wr))
    for o in (leaf, beam, lin, pts, circ):
        o.hide_render = False

    # ---------- materiales limpios y FBX
    single_material(bov, 'M_Hall2_Boveda_SC'); single_material(piso, 'M_Hall2_Piso_SC')
    single_material(base, 'M_Hall2_Base_SC'); single_material(cap, 'M_Hall2_Capsula_SC')
    single_material(ext, 'M_Hall2_Negro_SC'); single_material(leaf, 'M_Hall2_Vidrio_SC')
    single_material(lin, 'M_Hall2_LineaLuz_SC'); single_material(pts, 'M_Hall2_Punto_SC')
    single_material(circ, 'M_Hall2_CirculoPiso_SC'); single_material(sky, 'M_Hall2_Cielo_SC')
    single_material(beam, 'M_Hall2_Haz_SC')
    pieces = [(bov, 'textura'), (piso, 'textura'), (base, 'textura'), (cap, 'textura'), (ext, 'negro'),
              (leaf, 'vidrio'), (lin, 'emisivo animable'), (pts, 'color'), (circ, 'color'), (sky, 'emisivo'), (beam, 'haz')]
    info = {}
    for o, kind in pieces:
        export_fbx(o, o.name)
        info[o.name] = dict(tris=Q.tri_count(o.data), material=o.data.materials[0].name, tipo=kind,
                            textura=tex.get(o.name), **ue_box(o))
    open_m = K['LEAF_OPEN']
    doc = dict(
        fecha='2026-11-22', origen='centro del piso del Hall (0,0,0); la entrada mira a +Y en Unreal (−Y en Blender)',
        conversion='Blender (x, y, z) m → Unreal (x·100, −y·100, z·100) cm',
        piezas=info,
        puerta=dict(pivote_cm=[round(ctr[0] * 100, 1), round(-ctr[1] * 100, 1), round(ctr[2] * 100, 1)],
                    apertura='desliza +X (Unreal +X) %.2f m hasta esconderse detrás del título' % open_m,
                    recorrido_cm=[round(open_m * 100, 1), 0, 0], duracion_s=2.0, curva='smoothstep'),
        lineas_luz=dict(anillos=rings, ola=dict(formula='I = 1 + 6·Σ exp(−((t − t0 − 0,09·anillo)/0,22)²), t0 ∈ {0, 2,4} s desde que se cruza la puerta',
                                                 color='#FFD3A0', base=1.6)),
        puntos=n_pts, base=dict(ancho_m=round(2 * S, 2), escala_desde_unidad=S),
        horneado=dict(muestras=BAKE_SAMPLES, textura_px=TEX, look='AgX Medium High Contrast, exposición −0,35, dither 1'),
    )
    json.dump(doc, open(os.path.join(PKG, 'piezas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # .blend de revisión con solo las piezas exportadas
    keep = {o.name for o, _ in pieces}
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.name not in keep:
            o.hide_render = True; o.hide_viewport = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(PKG, 'Hall2_Quest.blend'), copy=True)
    rep['piezas'] = {k: v['tris'] for k, v in info.items()}
    rep['tris_total'] = sum(v['tris'] for v in info.values())
    rep['s'] = round(time.time() - T0, 1)
