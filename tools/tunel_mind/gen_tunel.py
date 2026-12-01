"""gen_tunel.py - el tunel de Mind en Blender (2026-11-23), al estilo del entorno de Breath: malla limpia offline + poses
horneadas que se mezclan en el VS. Corre headless:

  "C:/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup --python tools/tunel_mind/gen_tunel.py -- <out_dir> [step=pose_a|poses] [res=0.1]

Pared = METABALLS reales de Blender: esferas en una cascara alrededor del eje X (el asiento en el origen, mirando +X), que
se funden como metaball. Al ser volumen 3D, las burbujas pueden ser redondas de verdad (con cuello), no un relieve.
Poses: las MISMAS esferas desplazadas / respirando. La pose A se remalla en quads limpios; las otras son esa malla proyectada
sobre su forma (shape keys, misma topologia) -> se mezclan en el vertex shader como las lomas de Breath.
"""
import bpy, bmesh, math, random, sys, os, time, json
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('out_tunel')
KV = dict(a.split('=', 1) for a in ARGS[1:] if '=' in a)
STEP = KV.get('step', 'pose_a')
RES = float(KV.get('res', '0.1'))
os.makedirs(OUT, exist_ok=True)

P = dict(
    R0=2.4,            # radio nominal del lumen (m)
    X0=-6.0, X1=26.0,  # tramo de tunel que se modela
    CELL=1.7,          # paso de la grilla de burbujas grandes (m)
    RS=(0.85, 1.55),   # radio de las burbujas grandes
    IN=(0.22, 0.85),   # cuanto entra cada burbuja hacia el centro (fraccion de su radio)
    SMALL=0.5,         # escala de la segunda grilla (burbujas chicas)
    SMALL_KEEP=0.33,   # fraccion de celdas chicas que tienen burbuja (el resto vacias: menos 'coliflor')
    STIFF=float(KV.get('stiff', '1.1')), THRESH=float(KV.get('thresh', '0.6')),   # rigidez baja = uniones blandas, liquidas
    SEED=7,
)


def balls_for_pose(pose, P=P):
    """Lista de (x, y, z, radio) de la pose. Las mismas esferas en todas las poses (mismo orden), movidas y respirando."""
    rnd = random.Random(P['SEED'])
    out = []
    R0 = P['R0']
    for layer, (cell, rsr) in enumerate(((P['CELL'], P['RS']), (P['CELL'] * P['SMALL'], (P['RS'][0] * P['SMALL'], P['RS'][1] * P['SMALL'])))):
        n_around = max(6, round(2 * math.pi * (R0 + 0.5) / cell))
        n_along = int((P['X1'] - P['X0'] + 4) / cell)
        for j in range(n_along):
            for i in range(n_around):
                h = [rnd.random() for _ in range(8)]
                if layer == 1 and h[7] > P['SMALL_KEEP']:
                    continue
                # pose 0 = A; cada pose mueve con su propia fase
                ph = [h[4] * 6.283 + pose * 2.1, h[5] * 6.283 + pose * 1.7, h[6] * 6.283 + pose * 2.6]
                am = 1.0 if layer == 0 else 0.5         # las chicas se mueven la mitad: sus cuellos no cambian de forma
                drift_t = am * 0.15 * math.sin(ph[0]) if pose else 0.0
                drift_x = am * 0.15 * math.sin(ph[1]) if pose else 0.0
                breathe = 1.0 + (am * 0.12 * math.sin(ph[2]) if pose else 0.0)
                deep = 0.0 if not pose else am * 0.13 * math.sin(ph[0] + ph[2])
                th = (i + 0.5 + (h[0] - 0.5) * 0.8 + drift_t) * 2 * math.pi / n_around + layer * 0.37
                x = P['X0'] - 2 + (j + 0.5 + (h[1] - 0.5) * 0.8 + drift_x) * cell
                rs = (rsr[0] + (rsr[1] - rsr[0]) * h[2] ** 1.5) * breathe
                inn = P['IN'][0] + (P['IN'][1] - P['IN'][0]) * h[3] + deep
                rc = R0 + rs * (1.0 - inn)
                out.append((x, rc * math.cos(th), rc * math.sin(th), rs))
    balls_for_pose.n_moving = len(out)
    # cascara exterior DENSA: un fondo continuo detras de las burbujas (sin huecos: la piel de adentro queda separada de la
    # de afuera)
    sp = 0.55
    rr = random.Random(99)
    n_around = round(2 * math.pi * (R0 + 1.3) / sp)
    for j in range(int((P['X1'] - P['X0'] + 4) / sp)):
        for i in range(n_around):
            th = (i + 0.5 * (j % 2) + (rr.random() - 0.5) * 0.6) * 2 * math.pi / n_around
            x = P['X0'] - 2 + (j + (rr.random() - 0.5) * 0.6) * sp
            rad = R0 + 1.35 + (rr.random() - 0.5) * 0.2
            out.append((x, rad * math.cos(th), rad * math.sin(th), 1.0))
    return out


def metaball_mesh(balls, name, res=RES):
    mb = bpy.data.metaballs.new(name + '_MB')
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = P['THRESH']
    for (x, y, z, r) in balls:
        el = mb.elements.new(type='BALL')
        el.co = (x, y, z)
        el.radius = r
        el.stiffness = P['STIFF']
    ob = bpy.data.objects.new(name + '_MBo', mb)
    bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    bpy.data.metaballs.remove(mb)
    me.name = name
    return me


def taubin(bm, iters, lam=0.5, mu=-0.53):
    """Suavizado de Taubin (lambda/mu): quita la marca de la grilla del polygonizer SIN encoger las formas. Borde fijo."""
    bnd = set(v for v in bm.verts if v.is_boundary)
    vs = [v for v in bm.verts if v not in bnd and v.link_edges]
    for it in range(iters * 2):
        f = lam if it % 2 == 0 else mu
        newco = []
        for v in vs:
            avg = Vector((0, 0, 0))
            for e in v.link_edges:
                avg += e.other_vert(v).co
            avg /= len(v.link_edges)
            newco.append(v.co + (avg - v.co) * f)
        for v, c in zip(vs, newco):
            v.co = c


def inner_skin(me):
    """Recorta el tramo [X0, X1] y se queda con la piel INTERIOR (la componente conexa mas cercana al eje)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    for co, no in ((Vector((P['X0'], 0, 0)), Vector((-1, 0, 0))), (Vector((P['X1'], 0, 0)), Vector((1, 0, 0)))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
    bm.faces.ensure_lookup_table()
    # componentes conexas
    seen = set(); comps = []
    for f in bm.faces:
        if f.index in seen:
            continue
        stack = [f]; comp = []
        seen.add(f.index)
        while stack:
            g = stack.pop(); comp.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen:
                        seen.add(h.index); stack.append(h)
        comps.append(comp)
    def med_r(comp):
        rs = sorted(math.hypot(f.calc_center_median().y, f.calc_center_median().z) for f in comp[::max(1, len(comp) // 400)])
        return rs[len(rs) // 2]
    # la piel interior = la componente MAS GRANDE cuya mediana de radio esta en la zona del lumen (no la cascara exterior,
    # no un fragmento suelto)
    cands = [c for c in comps if med_r(c) < P['R0'] + 0.9]
    keep = set(f.index for c in cands for f in c)        # la piel interior + las bolitas sueltas que flotan en el lumen
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    # normales hacia el eje (hacia el lumen)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.faces.ensure_lookup_table()
    c = bm.faces[len(bm.faces) // 2].calc_center_median()
    if bm.faces[len(bm.faces) // 2].normal.dot(Vector((0, -c.y, -c.z))) < 0:
        for f in bm.faces:
            f.normal_flip()
    # suavizado laplaciano suave: borra la marca de la grilla del polygonizer sin cambiar la forma (borde fijo)
    taubin(bm, int(KV.get('smooth', '14')))
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me, len(comps)


# ---------------------------------------------------------------- render (imita el lab: unlit dos colores + pliegues + niebla)
def lin(c):
    return tuple(((x / 255 + 0.055) / 1.055) ** 2.4 if x / 255 > 0.04045 else x / 255 / 12.92 for x in c)


def look_material():
    m = bpy.data.materials.new('M_TunelLook')
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    for n in list(N):
        N.remove(n)
    out = N.new('ShaderNodeOutputMaterial')
    geo = N.new('ShaderNodeNewGeometry')
    # luz desde el nucleo del fondo: L = normalize(toAxis*0.45 + (-0.85, 0, 0.3)) (como el lab)
    sep = N.new('ShaderNodeSeparateXYZ'); Lk.new(geo.outputs['Position'], sep.inputs[0])
    toax = N.new('ShaderNodeCombineXYZ'); Lk.new(sep.outputs['Y'], toax.inputs['Y']); Lk.new(sep.outputs['Z'], toax.inputs['Z'])
    toaxn = N.new('ShaderNodeVectorMath'); toaxn.operation = 'NORMALIZE'; Lk.new(toax.outputs[0], toaxn.inputs[0])
    sc = N.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = -0.45; Lk.new(toaxn.outputs[0], sc.inputs[0])
    add = N.new('ShaderNodeVectorMath'); add.operation = 'ADD'; add.inputs[1].default_value = (-0.85, 0.0, 0.30); Lk.new(sc.outputs[0], add.inputs[0])
    Ln = N.new('ShaderNodeVectorMath'); Ln.operation = 'NORMALIZE'; Lk.new(add.outputs[0], Ln.inputs[0])
    dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; Lk.new(geo.outputs['Normal'], dot.inputs[0]); Lk.new(Ln.outputs[0], dot.inputs[1])
    dif = N.new('ShaderNodeMapRange'); dif.inputs['From Min'].default_value = -0.04; dif.inputs['From Max'].default_value = 1.0
    dif.interpolation_type = 'SMOOTHSTEP'; Lk.new(dot.outputs['Value'], dif.inputs['Value'])
    ramp = N.new('ShaderNodeMix'); ramp.data_type = 'RGBA'
    ramp.inputs['A'].default_value = (*lin((95, 88, 175)), 1); ramp.inputs['B'].default_value = (*lin((222, 210, 245)), 1)
    Lk.new(dif.outputs['Result'], ramp.inputs['Factor'])
    # luz en las divisiones: oclusion -> color calido
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.45; ao.samples = 8
    inv = N.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; Lk.new(ao.outputs['AO'], inv.inputs[1])
    pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.5; Lk.new(inv.outputs[0], pw.inputs[0])
    gm = N.new('ShaderNodeMath'); gm.operation = 'MULTIPLY'; gm.inputs[1].default_value = 0.8; Lk.new(pw.outputs[0], gm.inputs[0])
    glow = N.new('ShaderNodeMix'); glow.data_type = 'RGBA'; glow.inputs['B'].default_value = (*lin((250, 232, 238)), 1)
    Lk.new(gm.outputs[0], glow.inputs['Factor']); Lk.new(ramp.outputs['Result'], glow.inputs['A'])
    # niebla clara por distancia
    cam = N.new('ShaderNodeCameraData')
    fog = N.new('ShaderNodeMath'); fog.operation = 'MULTIPLY'; fog.inputs[1].default_value = -0.05; Lk.new(cam.outputs['View Distance'], fog.inputs[0])
    ex = N.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; Lk.new(fog.outputs[0], ex.inputs[0])
    fa = N.new('ShaderNodeMath'); fa.operation = 'SUBTRACT'; fa.inputs[0].default_value = 1.0; Lk.new(ex.outputs[0], fa.inputs[1])
    fmix = N.new('ShaderNodeMix'); fmix.data_type = 'RGBA'; fmix.inputs['B'].default_value = (*lin((225, 214, 240)), 1)
    Lk.new(fa.outputs[0], fmix.inputs['Factor']); Lk.new(glow.outputs['Result'], fmix.inputs['A'])
    em = N.new('ShaderNodeEmission'); Lk.new(fmix.outputs['Result'], em.inputs['Color'])
    Lk.new(em.outputs[0], out.inputs['Surface'])
    return m


def setup_render(w=1280, h=720):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'GPU'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
        for d in prefs.devices: d.use = True
    except Exception:
        pass
    sc.cycles.samples = 24
    sc.cycles.use_denoising = True
    sc.render.resolution_x = w; sc.render.resolution_y = h
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('W'); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs['Color'].default_value = (*lin((225, 214, 240)), 1)
    cam = bpy.data.cameras.new('CamSeat'); cam.lens_unit = 'FOV'; cam.angle = math.radians(84)
    co = bpy.data.objects.new('CamSeat', cam); sc.collection.objects.link(co); sc.camera = co
    return co


def aim(cam, yaw, pitch, pos=(0, 0, 0)):
    cam.location = pos
    d = Vector((math.cos(math.radians(pitch)) * math.cos(math.radians(yaw)), math.cos(math.radians(pitch)) * math.sin(math.radians(yaw)), math.sin(math.radians(pitch))))
    cam.rotation_euler = d.to_track_quat('-Z', 'Z').to_euler()


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def pose_meshes_and_keys(n_poses=4, target_faces=70000):
    """Pose A -> malla base adaptativa (decimada). Poses B.. -> la MISMA malla llevada a su forma: cada vertice se mueve con el
    campo de desplazamiento de las esferas (cuanto se movio y respiro cada una) y despues se ajusta a la superficie real."""
    balls = [balls_for_pose(k) for k in range(n_poses)]
    nmov = balls_for_pose.n_moving
    meA = metaball_mesh(balls[0], 'Tunel_A')
    meA, _ = inner_skin(meA)
    ob = bpy.data.objects.new('SM_TunelMind', meA); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    # reduccion CON PESO: completa cerca del asiento (x de -3 a 7 m), cada vez mas reducida lejos (la niebla tapa el detalle)
    vg = ob.vertex_groups.new(name='keep')
    for v in meA.vertices:
        x = v.co.x
        w = 1.0 if -3.0 <= x <= 7.0 else max(0.0, 1.0 - (x - 7.0) / 16.0) if x > 7.0 else max(0.0, 1.0 - (-3.0 - x) / 4.0)
        vg.add([v.index], w, 'REPLACE')
    tv = int(KV.get('tverts', '0'))          # 0 = sin reduccion (la resolucion del metaball fija la cantidad)
    dec = ob.modifiers.new('dec', 'DECIMATE'); dec.ratio = 1.0 if tv <= 0 else min(1.0, tv / max(len(meA.vertices), 1))
    dec.vertex_group = 'keep'; dec.vertex_group_factor = 4.0
    dec.invert_vertex_group = True     # el peso del Decimate indica QUE se reduce: invertido, 'keep' = 1 protege
    bpy.ops.object.modifier_apply(modifier='dec')
    ob.vertex_groups.clear()
    me = ob.data
    for p in me.polygons:
        p.use_smooth = True
    base = [v.co.copy() for v in me.vertices]
    ob.shape_key_add(name='A', from_mix=False)
    stats = []
    import numpy as np
    B0 = np.array([b[:3] for b in balls[0][:nmov]]); R0b = np.array([b[3] for b in balls[0][:nmov]])
    V = np.array([tuple(c) for c in base])
    # vecinos por grilla (las esferas son ~1000: distancia directa por bloques)
    for k in range(1, n_poses):
        Bk = np.array([b[:3] for b in balls[k][:nmov]]); Rk = np.array([b[3] for b in balls[k][:nmov]])
        disp = np.zeros_like(V); wsum = np.zeros(len(V))
        for s0 in range(0, len(B0), 64):
            c0 = B0[s0:s0 + 64]; r0 = R0b[s0:s0 + 64]
            d = V[:, None, :] - c0[None]                       # (nv, nb, 3)
            dist = np.linalg.norm(d, axis=2)
            w = np.exp(-(dist / (r0[None] * 1.1)) ** 2)         # influencia de cada esfera
            mv = (Bk[s0:s0 + 64] - c0)[None] + d * ((Rk[s0:s0 + 64] / r0) - 1.0)[None, :, None]
            disp += (w[:, :, None] * mv).sum(1); wsum += w.sum(1)
        guess = V + disp / np.maximum(wsum, 1e-6)[:, None] * np.minimum(wsum, 1.0)[:, None]
        meK = metaball_mesh(balls[k], f'Tunel_{chr(65 + k)}')
        meK, _ = inner_skin(meK)
        bmk = bmesh.new(); bmk.from_mesh(meK)
        bvh = BVHTree.FromBMesh(bmk)
        # ajuste A LO LARGO DE LA NORMAL (no al punto mas cercano: ese puede estar en otra capa y pliega la malla)
        me.vertices.foreach_get('co', np.zeros(len(V) * 3))     # (asegura el layout)
        nrm0 = np.array([tuple(v.normal) for v in me.vertices])
        corr = np.zeros_like(V); ok = np.zeros(len(V), bool)
        for i, g in enumerate(guess):
            gv = Vector(g); nv = Vector(nrm0[i]); best = None
            for sgn in (1.0, -1.0):
                hit, hn, idx, dd = bvh.ray_cast(gv - nv * 0.0 * sgn, nv * sgn, 0.35)
                if hit is not None and hn.dot(nv) > 0.3 and (best is None or dd < best[1]):
                    best = (hit, dd)
            if best is not None:
                corr[i] = np.array(best[0]) - g; ok[i] = True
        # suavizar las correcciones sobre la malla (vecinos no tiran en direcciones opuestas)
        E = np.array([tuple(e.vertices) for e in me.edges])
        for it in range(24):
            acc = np.zeros_like(corr); cnt = np.zeros(len(V))
            np.add.at(acc, E[:, 0], corr[E[:, 1]]); np.add.at(acc, E[:, 1], corr[E[:, 0]])
            np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
            avg = acc / np.maximum(cnt, 1)[:, None]
            corr = np.where(ok[:, None], 0.5 * corr + 0.5 * avg, avg)
        final = guess + corr
        # paso final corto: llevar exactamente a la superficie (a lo largo de la normal) donde el error es chico
        out = []; snapped = 0; far = 0
        for i, g in enumerate(final):
            gv = Vector(g); nv = Vector(nrm0[i]); best = None
            for sgn in (1.0, -1.0):
                hit, hn, idx, dd = bvh.ray_cast(gv, nv * sgn, 0.06)
                if hit is not None and hn.dot(nv) > 0.5 and (best is None or dd < best[1]):
                    best = (hit, dd)
            if best is not None:
                out.append(best[0]); snapped += 1
            else:
                out.append(gv); far += 1
        bmk.free(); bpy.data.meshes.remove(meK)
        # relajado final (Taubin sobre la pose): cierra los desgarros donde un cuello cambio de forma
        Pk = np.array([tuple(c) for c in out])
        bndv = set()
        for e in me.edges:
            pass
        for it in range(8):
            f = 0.5 if it % 2 == 0 else -0.53
            acc = np.zeros_like(Pk); cnt = np.zeros(len(Pk))
            np.add.at(acc, E[:, 0], Pk[E[:, 1]]); np.add.at(acc, E[:, 1], Pk[E[:, 0]])
            np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
            Pk = Pk + (acc / np.maximum(cnt, 1)[:, None] - Pk) * f
        out = [Vector(c) for c in Pk]
        sk = ob.shape_key_add(name=chr(65 + k), from_mix=False)
        for i, c in enumerate(out):
            sk.data[i].co = c
        # calidad: triangulos que se dan vuelta respecto de la base
        flips = 0
        for p in me.polygons:
            vs = p.vertices
            if len(vs) < 3:
                continue
            a0, a1, a2 = (base[vs[0]], base[vs[1]], base[vs[2]])
            b0, b1, b2 = (out[vs[0]], out[vs[1]], out[vs[2]])
            if (a1 - a0).cross(a2 - a0).dot((b1 - b0).cross(b2 - b0)) < 0:
                flips += 1
        stats.append(dict(pose=chr(65 + k), snapped=snapped, unsnapped=far, flipped=flips))
    return ob, stats


if __name__ == '__main__':
    t0 = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if STEP == 'pose_a':
        balls = balls_for_pose(0)
        me = metaball_mesh(balls, 'TunelA')
        me, ncomp = inner_skin(me)
        ob = bpy.data.objects.new('TunelA', me); bpy.context.scene.collection.objects.link(ob)
        ob.data.materials.append(look_material())
        cam = setup_render()
        for k, (yaw, pitch) in enumerate(((0, -3), (40, 8), (-35, -15))):
            aim(cam, yaw, pitch); render(os.path.join(OUT, f'poseA_v{k}.png'))
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'tunel_poseA.blend'))
        print('RESULT', json.dumps(dict(balls=len(balls), verts=len(me.vertices), faces=len(me.polygons), comps=ncomp, secs=round(time.time() - t0, 1))))
    elif STEP == 'export':
        # binario para el lab WebGPU (y para Unreal despues): por pose posicion + normal + cavidad (los pliegues)
        import numpy as np, struct
        bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'tunel_poses.blend'))
        ob = bpy.data.objects['SM_TunelMind']; keys = ob.data.shape_keys.key_blocks; me0 = ob.data
        n = len(me0.vertices)
        # triangulos (indices) de la malla base
        tm = me0.copy(); bm = bmesh.new(); bm.from_mesh(tm); bmesh.ops.triangulate(bm, faces=bm.faces[:])
        tri = np.array([[v.index for v in f.verts] for f in bm.faces], np.uint32); bm.free(); bpy.data.meshes.remove(tm)
        E = np.array([tuple(e.vertices) for e in me0.edges])
        P_all = []; N_all = []; C_all = []
        dg = bpy.context.evaluated_depsgraph_get()
        for k in range(len(keys)):
            for kb in keys[1:]: kb.value = 0.0
            if k > 0: keys[k].value = 1.0
            dg.update()
            mev = ob.evaluated_get(dg).to_mesh()
            Pk = np.zeros(n * 3, np.float32); mev.vertices.foreach_get('co', Pk); Pk = Pk.reshape(n, 3)
            Nk = np.zeros(n * 3, np.float32); mev.vertices.foreach_get('normal', Nk); Nk = Nk.reshape(n, 3)
            ob.evaluated_get(dg).to_mesh_clear()
            # cavidad: el promedio de los vecinos queda DEL LADO de la normal en un pliegue (concavo) -> positivo
            acc = np.zeros_like(Pk); cnt = np.zeros(n)
            np.add.at(acc, E[:, 0], Pk[E[:, 1]]); np.add.at(acc, E[:, 1], Pk[E[:, 0]])
            np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1)
            Lv = acc / np.maximum(cnt, 1)[:, None] - Pk
            el = np.linalg.norm(Pk[E[:, 0]] - Pk[E[:, 1]], axis=1).mean()
            cav = (Lv * Nk).sum(1) / (el * el) * 0.02
            for it in range(10):                         # ensanchar: un pliegue es una zona, no una arista
                a2 = np.zeros(n); np.add.at(a2, E[:, 0], cav[E[:, 1]]); np.add.at(a2, E[:, 1], cav[E[:, 0]])
                cav = 0.5 * cav + 0.5 * a2 / np.maximum(cnt, 1)
            C_all.append(np.clip(cav * 4.0, -1, 1)); P_all.append(Pk); N_all.append(Nk)
        for kb in keys[1:]: kb.value = 0.0
        # interleaved por vertice: 4 x pos (f32x3) | 4 x normal (snorm8x4, w = cavidad) -> 48 + 16 = 64 bytes
        rec = np.zeros(n, dtype=[('p', np.float32, (4, 3)), ('nc', np.int8, (4, 4))])
        for k in range(4):
            rec['p'][:, k, :] = P_all[k]
            rec['nc'][:, k, :3] = np.clip(np.round(N_all[k] * 127), -127, 127)
            rec['nc'][:, k, 3] = np.clip(np.round(C_all[k] * 127), -127, 127)
        head = json.dumps(dict(n=int(n), ntri=int(len(tri)), poses=4, stride=64, x0=P['X0'], x1=P['X1'], R0=P['R0'])).encode()
        head += b' ' * ((4 - len(head) % 4) % 4)
        dst = KV.get('dst', os.path.join(OUT, 'tunel.bin'))
        with open(dst, 'wb') as f:
            f.write(b'TUNL'); f.write(struct.pack('<I', len(head))); f.write(head)
            f.write(rec.tobytes()); f.write(tri.tobytes())
        print('RESULT', json.dumps(dict(n=int(n), ntri=int(len(tri)), mb=round(os.path.getsize(dst) / 1e6, 1),
                                        cav=[round(float(np.percentile(c, q)), 3) for c in C_all[:1] for q in (5, 50, 95)])))
    elif STEP == 'morph':
        # recorre A -> B -> C -> D -> A mezclando las shape keys (lo mismo que hara el vertex shader)
        bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'tunel_poses.blend'))
        ob = bpy.data.objects['SM_TunelMind']; keys = ob.data.shape_keys.key_blocks
        sc = bpy.context.scene; sc.render.resolution_x = 640; sc.render.resolution_y = 360; sc.cycles.samples = 12
        cam = sc.camera; aim(cam, 20, 2)
        seq = [0, 1, 2, 3, 0]; steps = int(KV.get('steps', '10')); fr = 0
        for a_, b_ in zip(seq[:-1], seq[1:]):
            for st in range(steps):
                t = st / steps; t = t * t * (3 - 2 * t)
                for kb in keys[1:]:
                    kb.value = 0.0
                # mezcla relativa a la base A: w_a = 1 - t, w_b = t
                if a_ > 0: keys[a_].value = 1 - t
                if b_ > 0: keys[b_].value = t
                render(os.path.join(OUT, 'morph', f'm{fr:03d}.png')); fr += 1
        print('RESULT', json.dumps(dict(frames=fr, secs=round(time.time() - t0, 1))))
    elif STEP == 'poses':
        ob, stats = pose_meshes_and_keys()
        ob.data.materials.append(look_material())
        cam = setup_render(960, 540)
        keys = ob.data.shape_keys.key_blocks
        for k in range(len(keys)):
            for kb in keys[1:]:
                kb.value = 0.0
            if k > 0:
                keys[k].value = 1.0
            for v, (yaw, pitch) in enumerate(((0, -3), (40, 8))):
                aim(cam, yaw, pitch); render(os.path.join(OUT, f'pose{keys[k].name}_v{v}.png'))
        for kb in keys[1:]:
            kb.value = 0.0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'tunel_poses.blend'))
        print('RESULT', json.dumps(dict(verts=len(ob.data.vertices), faces=len(ob.data.polygons), stats=stats, secs=round(time.time() - t0, 1))))
