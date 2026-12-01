# verify_panel.py — prueba del paquete del panel: abre SK_PanelInstr_SC.fbx en un Blender LIMPIO, con materiales que imitan
# los de Unreal (cuerpo unlit: color por zona UV2.x × sombreado falso; lámina blanca translúcida 0,62) y reproduce LAS
# TOMAS IMPORTADAS (morphs). Además: una vista con la textura de prueba en UV0 (¿el texto se lee derecho?) y una con
# culling de caras traseras (como un material de una cara en Unreal).
#   blender -b --factory-startup -P verify_panel.py -- <dir ParaImportar/PanelInstr> <dir preview> <uv_test.png>
import bpy, sys, os, math, json, traceback
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
D, OUT, UVT = argv[0], argv[1], argv[2]
R = {}
L_DIR = Vector((-0.55, -0.70, 0.45)).normalized()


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


def one_sided(nt, shader_out, out, flag):
    """Si flag: las caras traseras no se dibujan (como un material de una cara en Unreal)."""
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    v = nt.nodes.new('ShaderNodeValue'); v.name = 'ONE_SIDED'; v.outputs[0].default_value = 1.0 if flag else 0.0
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(geo.outputs['Backfacing'], mul.inputs[0]); nt.links.new(v.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], mx.inputs['Fac']); nt.links.new(shader_out, mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])


def mat_body():
    m = bpy.data.materials.new('PREVIEW_M_PanelInstr'); nt, out = clear(m)
    u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'Zona'
    s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(u.outputs['UV'], s.inputs[0])

    def step(a, b):
        x = nt.nodes.new('ShaderNodeMapRange'); x.inputs['From Min'].default_value = a; x.inputs['From Max'].default_value = b
        x.clamp = True; nt.links.new(s.outputs['X'], x.inputs['Value']); return x.outputs['Result']

    def mix(fac, a, b):
        x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; nt.links.new(fac, x.inputs['Factor'])
        for sock, v in ((x.inputs['A'], a), (x.inputs['B'], b)):
            if isinstance(v, tuple):
                sock.default_value = (*v, 1)
            else:
                nt.links.new(v, sock)
        return x.outputs['Result']
    c = mix(step(0.4, 0.6), srgb('#F2F0EC'), srgb('#4A4744'))           # 0 marco · 1 junta
    c = mix(step(2.4, 2.6), c, srgb('#E4E0D9'))                           # 3 losa
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; dp.inputs[1].default_value = tuple(L_DIR)
    nt.links.new(geo.outputs['Normal'], dp.inputs[0])
    sh = nt.nodes.new('ShaderNodeMath'); sh.operation = 'MULTIPLY_ADD'; sh.inputs[1].default_value = 0.315; sh.inputs[2].default_value = 0.735
    nt.links.new(dp.outputs['Value'], sh.inputs[0])
    sc_ = nt.nodes.new('ShaderNodeVectorMath'); sc_.operation = 'SCALE'
    nt.links.new(c, sc_.inputs[0]); nt.links.new(sh.outputs[0], sc_.inputs['Scale'])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(sc_.outputs[0], em.inputs['Color'])
    one_sided(nt, em.outputs[0], out, False)
    return m


def mat_lamina(tex=None):
    m = bpy.data.materials.new('PREVIEW_M_PanelInstrLamina'); nt, out = clear(m)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.92
    if tex:
        u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'UV0'
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(tex); ti.name = 'TXT'
        nt.links.new(u.outputs['UV'], ti.inputs['Vector']); nt.links.new(ti.outputs['Color'], em.inputs['Color'])
    else:
        em.inputs['Color'].default_value = (*srgb('#F7F6F3'), 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    mx.inputs['Fac'].default_value = 0.62
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    one_sided(nt, mx.outputs[0], out, False)
    return m


def set_one_sided(mats, flag):
    for m in mats:
        m.node_tree.nodes['ONE_SIDED'].outputs[0].default_value = 1.0 if flag else 0.0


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
    sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.cycles.transparent_max_bounces = 16
    sc.render.resolution_x, sc.render.resolution_y = 960, 600
    sc.view_settings.view_transform = 'Standard'
    sc.render.fps = 60
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (*srgb('#24262C'), 1)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'SK_PanelInstr_SC.fbx'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    me = next(o for o in new if o.type == 'MESH')
    R['acciones'] = [a.name for a in bpy.data.actions]
    R['malla'] = dict(tris=sum(len(p.vertices) - 2 for p in me.data.polygons), uv=[u.name for u in me.data.uv_layers],
                      slots=[m.name for m in me.data.materials],
                      morphs=len(me.data.shape_keys.key_blocks) - 1 if me.data.shape_keys else 0)
    mb, ml = mat_body(), mat_lamina()
    for i, m in enumerate(list(me.data.materials)):
        me.data.materials[i] = ml if 'Lamina' in m.name else mb
    key = me.data.shape_keys
    os.makedirs(OUT, exist_ok=True)

    def assign(name):
        rng, found = None, []
        want = f'A_PanelInstr_{name}_SC'
        for a_ in bpy.data.actions:
            if not a_.name.endswith(want):
                continue
            sl = list(getattr(a_, 'slots', []))
            idbs = [arm] if a_.name.startswith(arm.name + '|') else ([key] if key and a_.name.split('|')[0] == key.name else [])
            for idb in idbs:
                idb.animation_data_create(); idb.animation_data.action = a_
                if sl:
                    try:
                        idb.animation_data.action_slot = sl[0]
                    except BaseException:
                        pass
                found.append(f'{a_.name}->{idb.name}')
                if rng is None or idb == key:
                    rng = [int(round(x)) for x in a_.frame_range]
        R.setdefault('tomas', {})[name] = found
        return rng

    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    eye = Vector((0.0, -1.5, 0.02))
    k = [0]

    def shot(tag=None):
        k[0] += 1
        sc.render.filepath = os.path.join(OUT, 'cuadros', f'fr_{k[0]:04d}.png') if tag is None else os.path.join(OUT, tag + '.png')
        bpy.ops.render.render(write_still=True)

    # recorrido: armado → pausa → desarmado (desde un poco al costado del ojo, como la vista previa aprobada)
    cam.location = eye + Vector((-0.30, -0.25, 0.12)); look_at(cam, (0.04, 0.0, -0.03)); cd.lens = 24
    f0, f1 = assign('Armado'); R['rango_armado'] = [f0, f1]
    for f in range(f0, f1 + 1, 2):
        sc.frame_set(f); shot()
    for _ in range(12):
        shot()
    g0, g1 = assign('Desarmado'); R['rango_desarmado'] = [g0, g1]
    for f in range(g0, g1 + 1, 2):
        sc.frame_set(f); shot()
    for _ in range(6):
        shot()
    # medidas del armado reimportado
    assign('Armado'); sc.frame_set(f1)
    dg = bpy.context.evaluated_depsgraph_get(); ev = me.evaluated_get(dg).to_mesh()
    ws = [me.matrix_world @ v.co for v in ev.vertices]
    R['caja_armado_reimportado_cm'] = [round((max(c[i] for c in ws) - min(c[i] for c in ws)) * 100, 1) for i in range(3)]
    me.evaluated_get(dg).to_mesh_clear()
    sc.render.resolution_x, sc.render.resolution_y = 1280, 800
    for tag, loc, tgt, lens in (('foto_usuario', eye, (0, 0, 0), 26),
                                ('foto_tres_cuartos', (-1.55, -1.05, 0.35), (0.08, 0.0, -0.03), 40),
                                ('foto_canto', (-0.40, -0.42, 0.38), (-0.60, -0.17, 0.27), 55)):
        cam.location = loc; look_at(cam, tgt); cd.lens = lens
        shot(tag)
    # una cara (culling de caras traseras): lo que se vería con materiales de una cara en Unreal
    set_one_sided([mb, ml], True)
    cam.location = eye; look_at(cam, (0, 0, 0)); cd.lens = 26; shot('foto_usuario_una_cara')
    cam.location = (-1.55, -1.05, 0.35); look_at(cam, (0.08, 0.0, -0.03)); cd.lens = 40; shot('foto_tres_cuartos_una_cara')
    set_one_sided([mb, ml], False)
    # textura de prueba en UV0 de la lámina (opaca para leerla)
    mt = mat_lamina(UVT)
    for i, m in enumerate(list(me.data.materials)):
        if m == ml:
            me.data.materials[i] = mt
    cam.location = eye; look_at(cam, (0, 0, 0)); cd.lens = 26; shot('foto_uv0_texto')
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
with open(os.path.join(OUT, 'verify_report.json'), 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('REPORT', json.dumps(R, ensure_ascii=False)[:2500])
