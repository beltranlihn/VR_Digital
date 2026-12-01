# verify_contenedor.py — PRUEBA del paquete ParaImportar/ContenedorHUD: reimporta SK_<X>_SC.fbx en un Blender limpio,
# le pone un material que imita al de Unreal (BC + normal DirectX; gotas por el contrato de UV; lámina translúcida),
# reproduce las tomas IMPORTADAS (armado + peso) y renderiza cuadros + un video.
# Uso: blender -b -P verify_contenedor.py -- <contenedor|hud>
import bpy, os, sys, math, json, traceback
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'ContenedorHUD'))
argv = sys.argv[sys.argv.index('--') + 1:]
KIND = argv[0]
X = 'Contenedor' if KIND == 'contenedor' else 'HUD2'
OUT = os.path.join(D, 'preview', f'{KIND}_cuadros')
R = {}
CARGA = [1.0, 1.0, 0.6, 0.0, 0.0]
PASTEL = ['#DCE8F8', '#F4DADA', '#E2DAF4', '#F7E6D6', '#D6F1E4']
LUZ = ['#4F8BFF', '#FF5A5A', '#9257FF', '#FF9A3D', '#2FD98C']


def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def look_at(ob, t):
    ob.rotation_euler = (Vector(t) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, size, energy, color, tgt):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.location = loc; look_at(o, tgt)


def mat_body():
    """Como el material de Unreal v2: SIN texturas. Blanco; espalda celeste y juntas desde los canales UV
    (UV1 = (jz, bz) · UV2 = (mj, wj) · UV3 = (m, cara)). En Unreal la V llega invertida: usar 1 − v."""
    GW = 0.016
    m = bpy.data.materials.new('V_Cuerpo'); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 0.72
    def uvc(name):
        a = nt.nodes.new('ShaderNodeUVMap'); a.uv_map = name
        sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(a.outputs['UV'], sp.inputs[0]); return sp
    u1, u2, u3 = uvc('UV1'), uvc('UV2'), uvc('UV3')
    def mth(op, x, y=None, v=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; nt.links.new(x, n.inputs[0])
        if y is not None:
            nt.links.new(y, n.inputs[1])
        if v is not None:
            n.inputs[1].default_value = v
        return n.outputs[0]
    def band(x, w):                     # 1 dentro de |x| < w
        n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        n.inputs['From Min'].default_value = w * 1.2; n.inputs['From Max'].default_value = w * 0.8
        nt.links.new(mth('ABSOLUTE', x), n.inputs['Value']); return n.outputs['Result']
    jt = mth('MULTIPLY', band(u1.outputs['X'], GW * 0.36), u3.outputs['X'])
    jm = mth('MULTIPLY', band(u2.outputs['X'], GW * 0.30), u3.outputs['Y'])
    jw = mth('MULTIPLY', band(u2.outputs['Y'], GW * 0.30), u3.outputs['Y'])
    joint = mth('MAXIMUM', jt, mth('MAXIMUM', jm, jw))
    bk = nt.nodes.new('ShaderNodeMapRange'); bk.interpolation_type = 'SMOOTHSTEP'
    bk.inputs['From Min'].default_value = 0.004; bk.inputs['From Max'].default_value = -0.002
    nt.links.new(u1.outputs['Y'], bk.inputs['Value'])
    back = mth('MULTIPLY', bk.outputs['Result'], u3.outputs['X'])
    c1 = nt.nodes.new('ShaderNodeMix'); c1.data_type = 'RGBA'
    c1.inputs['A'].default_value = (*srgb('#F4F2EE'), 1); c1.inputs['B'].default_value = (*srgb('#B9CBE6'), 1)
    nt.links.new(back, c1.inputs['Factor'])
    c2 = nt.nodes.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.inputs['B'].default_value = (*srgb('#4A4744'), 1)
    nt.links.new(c1.outputs['Result'], c2.inputs['A']); nt.links.new(joint, c2.inputs['Factor'])
    # como el material del proyecto: UNLIT con sombreado falso (N·L de una luz fija + ambiente). Sin sombras arrojadas.
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = (-0.55, -0.45, 0.70)
    nt.links.new(geo.outputs['Normal'], dot.inputs[0])
    lam_ = nt.nodes.new('ShaderNodeMapRange'); lam_.inputs['From Min'].default_value = -1.0; lam_.inputs['From Max'].default_value = 1.0
    lam_.inputs['To Min'].default_value = 0.42; lam_.inputs['To Max'].default_value = 1.05
    nt.links.new(dot.outputs['Value'], lam_.inputs['Value'])
    sh = nt.nodes.new('ShaderNodeMix'); sh.data_type = 'RGBA'; sh.blend_type = 'MULTIPLY'; sh.inputs['Factor'].default_value = 1.0
    nt.links.new(c2.outputs['Result'], sh.inputs['A']); nt.links.new(lam_.outputs['Result'], sh.inputs['B'])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(sh.outputs['Result'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def mat_drops():
    """Contrato de UV: U = etapa + avance (0..5), V = 0 borde → 1 lomo. Luz de la etapa donde avance < carga."""
    m = bpy.data.materials.new('V_Carga'); m.use_nodes = True; nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = 0.6
    uv = nt.nodes.new('ShaderNodeUVMap'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uv.outputs['UV'], sx.inputs[0])
    col_b = None; col_e = None; glow = None
    for k in range(5):
        lo = nt.nodes.new('ShaderNodeMath'); lo.operation = 'GREATER_THAN'; lo.inputs[1].default_value = k - 1e-4
        hi = nt.nodes.new('ShaderNodeMath'); hi.operation = 'LESS_THAN'; hi.inputs[1].default_value = k + 1.0
        nt.links.new(sx.outputs['X'], lo.inputs[0]); nt.links.new(sx.outputs['X'], hi.inputs[0])
        inr = nt.nodes.new('ShaderNodeMath'); inr.operation = 'MULTIPLY'; nt.links.new(lo.outputs[0], inr.inputs[0]); nt.links.new(hi.outputs[0], inr.inputs[1])
        ch = nt.nodes.new('ShaderNodeMath'); ch.operation = 'LESS_THAN'; ch.inputs[1].default_value = k + CARGA[k]
        nt.links.new(sx.outputs['X'], ch.inputs[0])
        lit = nt.nodes.new('ShaderNodeMath'); lit.operation = 'MULTIPLY'; nt.links.new(inr.outputs[0], lit.inputs[0]); nt.links.new(ch.outputs[0], lit.inputs[1])
        mb = nt.nodes.new('ShaderNodeMix'); mb.data_type = 'RGBA'; mb.inputs['B'].default_value = (*srgb(PASTEL[k]), 1)
        nt.links.new(inr.outputs[0], mb.inputs['Factor'])
        if col_b is not None:
            nt.links.new(col_b, mb.inputs['A'])
        col_b = mb.outputs['Result']
        me = nt.nodes.new('ShaderNodeMix'); me.data_type = 'RGBA'; me.inputs['B'].default_value = (*srgb(LUZ[k]), 1)
        nt.links.new(inr.outputs[0], me.inputs['Factor'])
        if col_e is not None:
            nt.links.new(col_e, me.inputs['A'])
        col_e = me.outputs['Result']
        if glow is None:
            glow = lit.outputs[0]
        else:
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(glow, mx.inputs[0]); nt.links.new(lit.outputs[0], mx.inputs[1]); glow = mx.outputs[0]
    nt.links.new(col_b, b.inputs['Base Color']); nt.links.new(col_e, b.inputs['Emission Color'])
    g4 = nt.nodes.new('ShaderNodeMath'); g4.operation = 'MULTIPLY'; g4.inputs[1].default_value = 4.0; nt.links.new(glow, g4.inputs[0])
    nt.links.new(g4.outputs[0], b.inputs['Emission Strength'])
    return m


def mat_glass():
    m = bpy.data.materials.new('V_Lamina'); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*srgb('#F7F6F3'), 1)
    em.inputs['Strength'].default_value = 0.9
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.22
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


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
    sc.cycles.samples = 12; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 640, 400
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except BaseException:
        pass
    sc.render.fps = 60
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, f'SK_{X}_SC.fbx'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE'); meshes = [o for o in new if o.type == 'MESH']
    R['acciones'] = [a.name for a in bpy.data.actions]
    R['mallas'] = {o.name: [len(o.data.polygons), [u.name for u in o.data.uv_layers], [m.name for m in o.data.materials],
                            len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0] for o in meshes}
    # el FBX trae normales fijas: Blender no las recalcula con los morphs (Unreal sí, al importar). Se borran para la prueba.
    for o in meshes:
        bpy.context.view_layer.objects.active = o
        for oo in bpy.context.view_layer.objects:
            oo.select_set(oo == o)
        pass                      # v2: se CONSERVAN las normales del FBX (las piezas comparten normales en la costura)
    mb, md, mg = mat_body(), mat_drops(), mat_glass()
    for o in meshes:
        nm = (o.data.materials[0].name if o.data.materials else '')
        o.data.materials.clear()
        o.data.materials.append(md if 'Carga' in nm else (mg if 'Lamina' in nm else mb))
    # presentación: la cara (+Z local) mirando a la cámara (−Y)
    pres = bpy.data.objects.new('PRES', None); sc.collection.objects.link(pres)
    mw = arm.matrix_world.copy(); arm.parent = pres; arm.matrix_world = mw
    pres.rotation_euler = (math.radians(90), 0, 0); pres.location = (0, 0, 0.30)
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*srgb('#34373E'), 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
    tgt = Vector((0, 0, 0.30))
    area('KEY', tgt + Vector((-0.50, -0.10, 0.40)), 0.22, 30, (1.0, 0.97, 0.93), tgt)
    area('FILL', tgt + Vector((0.50, -0.55, -0.10)), 0.6, 2.4, (0.84, 0.88, 1.0), tgt)
    area('RIM', tgt + Vector((0.35, 0.55, 0.40)), 0.3, 16, (0.92, 0.94, 1.0), tgt)
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    if KIND == 'hud':
        cam.location = tgt + Vector((-0.20, -0.25, 0.085)); look_at(cam, tgt + Vector((0, 0.005, 0))); cd.lens = 50
    else:
        cam.location = tgt + Vector((-0.12, -0.15, 0.065)); look_at(cam, tgt + Vector((0, 0.003, -0.003))); cd.lens = 50
    keyed = [o for o in meshes if o.data.shape_keys]

    def assign(name):
        """Cada malla con SU toma: el importador nombra las acciones de formas '<Key>|<rig>|<toma>' (una por malla)."""
        rng, found = None, []
        want = f'A_{X}_{name}_SC'
        for a_ in bpy.data.actions:
            if not a_.name.endswith(want):
                continue
            sl = list(getattr(a_, 'slots', []))
            if a_.name.startswith(arm.name + '|'):
                idbs = [arm]
            else:
                kn = a_.name.split('|')[0]
                idbs = [o.data.shape_keys for o in keyed if o.data.shape_keys.name == kn]
            for idb in idbs:
                idb.animation_data_create(); idb.animation_data.action = a_
                if sl:
                    try:
                        idb.animation_data.action_slot = sl[0]
                    except BaseException:
                        pass
                found.append(f'{a_.name}->{idb.name}')
                if idb == arm:
                    rng = [int(round(x)) for x in a_.frame_range]
        R.setdefault('tomas', {})[name] = found
        return rng

    os.makedirs(OUT, exist_ok=True)
    k = 0
    f0, f1 = assign('Armado')
    R['rango_armado'] = [f0, f1]
    for f in range(f0, f1 + 1, 4):
        sc.frame_set(f); k += 1
        sc.render.filepath = os.path.join(OUT, f'fr_{k:04d}.png'); bpy.ops.render.render(write_still=True)
    for _ in range(5):
        k += 1; sc.render.filepath = os.path.join(OUT, f'fr_{k:04d}.png'); bpy.ops.render.render(write_still=True)
    R['cuadros'] = k
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('VC_REPORT ' + json.dumps(R)[:4000])
