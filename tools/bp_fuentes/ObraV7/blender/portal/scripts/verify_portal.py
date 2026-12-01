# verify_portal.py — prueba del paquete: abre SK_Portal_SC.fbx en un Blender LIMPIO, le pone materiales que imitan a los de
# Unreal (unlit: color por zona desde UV2.x × sombreado falso; membrana por rho = UV3.x y ArmadoT) y reproduce LAS TOMAS
# IMPORTADAS: armado → pausa → desarmado. Vista Standard (en Quest no hay tonemapper).
#   blender -b --factory-startup -P verify_portal.py -- <dir ParaImportar/Portal> <dir preview>
import bpy, sys, os, math, json, traceback
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
D, OUT = argv[0], argv[1]
R = {}
L_DIR = Vector((-0.55, -0.70, 0.45)).normalized()     # luz falsa (mundo), desde adelante-izquierda-arriba


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def clear(m):
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    return nt, next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')


def uvx(nt, name):
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = name
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs['UV'], s.inputs[0])
    return s.outputs['X']


def mrange(nt, v, a, b, lo=0.0, hi=1.0):
    x = nt.nodes.new('ShaderNodeMapRange'); x.interpolation_type = 'SMOOTHSTEP'
    x.inputs['From Min'].default_value = a; x.inputs['From Max'].default_value = b
    x.inputs['To Min'].default_value = lo; x.inputs['To Max'].default_value = hi
    nt.links.new(v, x.inputs['Value']); return x.outputs['Result']


def math_(nt, op, a, b=None):
    x = nt.nodes.new('ShaderNodeMath'); x.operation = op
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            x.inputs[i].default_value = v
        else:
            nt.links.new(v, x.inputs[i])
    return x.outputs[0]


def mix(nt, fac, a, b):
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'
    nt.links.new(fac, x.inputs['Factor'])
    for sock, v in ((x.inputs['A'], a), (x.inputs['B'], b)):
        if isinstance(v, tuple):
            sock.default_value = (*v, 1)
        else:
            nt.links.new(v, sock)
    return x.outputs['Result']


def mat_stone():
    m = bpy.data.materials.new('PREVIEW_M_Portal'); nt, out = clear(m)
    z = uvx(nt, 'Zona')
    # Zona 0 cara · 1 junta · 2 espalda
    c01 = mix(nt, mrange(nt, z, 0.4, 0.6), srgb('#F4F2EE'), srgb('#4A4744'))
    col = mix(nt, mrange(nt, z, 1.4, 1.6), c01, srgb('#B9CBE6'))
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'
    dp.inputs[1].default_value = tuple(L_DIR)
    nt.links.new(geo.outputs['Normal'], dp.inputs[0])
    sh = math_(nt, 'ADD', math_(nt, 'MULTIPLY', dp.outputs['Value'], 0.315), 0.735)   # [-1,1] -> [0,42; 1,05]
    em = nt.nodes.new('ShaderNodeEmission')
    cm = nt.nodes.new('ShaderNodeVectorMath'); cm.operation = 'SCALE'
    nt.links.new(col, cm.inputs[0]); nt.links.new(sh, cm.inputs['Scale'])
    nt.links.new(cm.outputs[0], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def mat_memb():
    m = bpy.data.materials.new('PREVIEW_M_PortalMembrana'); nt, out = clear(m)
    T = nt.nodes.new('ShaderNodeValue'); T.name = 'ARMADO_T'; T.outputs[0].default_value = 1.5
    rho = uvx(nt, 'Rho')
    rad = math_(nt, 'ADD', math_(nt, 'MULTIPLY', mrange(nt, T.outputs[0], 0.0, 0.20), 0.05),
                math_(nt, 'MULTIPLY', mrange(nt, T.outputs[0], 0.95, 1.45), 0.95))
    # visible donde rho < radio (borde blando de 0,04)
    a = mrange(nt, math_(nt, 'SUBTRACT', rad, rho), -0.005, 0.035)
    col = mix(nt, mrange(nt, rho, 0.0, 1.0), srgb('#FFFFFF'), srgb('#D3DDF4'))
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    nt.links.new(col, em.inputs['Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(a, mx.inputs['Fac']); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m, T


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences
        pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        R['gpu_error'] = repr(ex)
    sc.cycles.samples = 6; sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 0
    sc.render.resolution_x, sc.render.resolution_y = 800, 600
    sc.view_settings.view_transform = 'Standard'
    sc.render.fps = 60
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs['Color'].default_value = (*srgb('#24262C'), 1)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'SK_Portal_SC.fbx'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    meshes = [o for o in new if o.type == 'MESH']
    me = meshes[0]
    R['huesos'] = [b.name for b in arm.data.bones]
    R['acciones'] = [a.name for a in bpy.data.actions]
    R['mallas'] = {o.name: dict(tris=sum(len(p.vertices) - 2 for p in o.data.polygons), uv=[u.name for u in o.data.uv_layers],
                                slots=[m.name for m in o.data.materials], grupos=len(o.vertex_groups)) for o in meshes}
    dg = bpy.context.evaluated_depsgraph_get()
    bb = [arm.matrix_world @ Vector(c) for c in me.bound_box]
    ws = [me.matrix_world @ Vector(c) for c in me.bound_box]
    xs = [v.x for v in ws]; ys = [v.y for v in ws]; zs = [v.z for v in ws]
    ms, mm = mat_stone(), None
    mm, TN = mat_memb()
    names = [m.name for m in me.data.materials]
    for i, nm in enumerate(names):
        me.data.materials[i] = mm if 'Membrana' in nm else ms
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    os.makedirs(OUT, exist_ok=True)

    def assign(name):
        for a_ in bpy.data.actions:
            if name in a_.name and not (name == 'Armado' and 'Desarmado' in a_.name):
                arm.animation_data_create(); arm.animation_data.action = a_
                sl = list(getattr(a_, 'slots', []))
                if sl:
                    try:
                        arm.animation_data.action_slot = sl[0]
                    except BaseException:
                        pass
                return [int(round(x)) for x in a_.frame_range]
        raise RuntimeError('sin toma ' + name)

    k = [0]

    def shot(T, sub='cuadros', tag=None):
        TN.outputs[0].default_value = T
        k[0] += 1
        p = os.path.join(OUT, sub, f'fr_{k[0]:04d}.png') if tag is None else os.path.join(OUT, tag + '.png')
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)

    # 1) recorrido armado → pausa → desarmado, desde donde está el usuario (un poco al costado para leer la hondura)
    cam.location = (-0.9, -4.2, 0.25); look_at(cam, (0, 0, 0)); cd.lens = 30
    f0, f1 = assign('Armado')
    R['rango_armado'] = [f0, f1]
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); shot(f / 60.0)
    for _ in range(15):
        shot(1.5)
    g0, g1 = assign('Desarmado')
    R['rango_desarmado'] = [g0, g1]
    for f in range(g0, g1 + 1, 2):
        sc.frame_set(f); u = (f - g0) / max(1, g1 - g0); shot(1.5 - 1.25 * u)
    for _ in range(10):
        shot(0.0)
    # 2) fotos del armado completo
    assign('Armado'); sc.frame_set(f1)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = me.evaluated_get(dg).to_mesh()
    ws = [me.matrix_world @ v.co for v in ev.vertices]
    R['caja_armado_reimportado_cm'] = [round((max(c[i] for c in ws) - min(c[i] for c in ws)) * 100, 1) for i in range(3)]
    R['centro_caja_cm'] = [round((max(c[i] for c in ws) + min(c[i] for c in ws)) * 50, 1) for i in range(3)]
    me.evaluated_get(dg).to_mesh_clear()
    sc.render.resolution_x, sc.render.resolution_y = 1200, 900
    for tag, loc, tgt, lens in (('foto_usuario', (0.0, -3.4, -0.1), (0, 0, 0), 32),
                                ('foto_tres_cuartos', (-2.7, -3.1, 0.9), (0, 0, 0), 40),
                                ('foto_perfil', (-4.4, -0.6, 0.3), (0, 0, 0), 50),
                                ('foto_detalle', (-1.2, -1.3, 1.25), (-0.62, 0.0, 0.72), 45)):
        cam.location = loc; look_at(cam, tgt); cd.lens = lens
        shot(1.5, tag=tag)
    R['ok'] = True
except BaseException as ex:
    R['error'] = repr(ex); R['tb'] = traceback.format_exc()
with open(os.path.join(OUT, 'verify_report.json'), 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('REPORT', json.dumps(R, ensure_ascii=False)[:2500])
