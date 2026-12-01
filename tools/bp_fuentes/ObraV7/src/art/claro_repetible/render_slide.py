# TK-56: prueba del deslizamiento. Carga las capas periodicas (claro_*.bin, metros, ejes del lab: +X adelante, +Y derecha),
# las desplaza x -= s (lo que hara MAT con fmod(AdvanceCm*k, L)) y renderiza desde la cabeza.
# blender -b --factory-startup --python render_slide.py -- <bins> <outdir> per=24 phases=0,8,16,24 [view=fwd|back|right]
import bpy, sys, os, json, struct, math
import numpy as np
argv = sys.argv[sys.argv.index('--') + 1:]
SRC, DST = os.path.abspath(argv[0]), os.path.abspath(argv[1]); os.makedirs(DST, exist_ok=True)
KV = dict(a.split('=', 1) for a in argv[2:] if '=' in a)
PER = float(KV.get('per', '24'))
PH = [float(x) for x in KV.get('phases', '0,8,16,24').split(',')]
VIEW = KV.get('view', 'fwd')
dt = np.dtype([('pos', '<f4', 3), ('nrm', '<i2', 4), ('col', 'u1', 4), ('ext', '<f4', 3), ('aux', 'u1', 4)])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
obs = []
for fam in ('near', 'floor', 'mid', 'far', 'drops'):
    fp = os.path.join(SRC, f'claro_{fam}.bin')
    if not os.path.exists(fp): continue
    b = open(fp, 'rb').read(); hl = struct.unpack('<I', b[4:8])[0]; head = json.loads(b[8:8 + hl]); off = 8 + hl
    vt = np.frombuffer(b, dt, head['n'], off)
    tri = np.frombuffer(b, '<u4', head['ntri'] * 3, off + head['n'] * 40).reshape(-1, 3)
    P = vt['pos'].astype(np.float64).copy(); P[:, 1] *= -1.0          # lab +Y derecha -> Blender -Y
    me = bpy.data.meshes.new(fam)
    me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel())
    me.loops.add(len(tri) * 3); me.loops.foreach_set('vertex_index', tri[:, ::-1].astype(np.int32).ravel())
    me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start', (np.arange(len(tri)) * 3).astype(np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(tri), 3, np.int32)); me.update(calc_edges=True)
    col = vt['col'].astype(np.float32) / 255.0
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', col.ravel())
    ob = bpy.data.objects.new(fam, me); sc.collection.objects.link(ob); obs.append(ob)
# material: base * sombra * oclusion, niebla como el claro (FogStart 4,5 m, FogDist 34 m, FogMax 0,95) + niebla total en los extremos
mat = bpy.data.materials.new('M'); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
def N(t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission')
attr = N('ShaderNodeAttribute', attribute_name='Col'); sep = N('ShaderNodeSeparateColor')
nt.links.new(attr.outputs['Color'], sep.inputs[0])
def math_(op, a, b=None):
    m = N('ShaderNodeMath', operation=op)
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: nt.links.new(x, m.inputs[i])
    return m.outputs[0]
shade = math_('MULTIPLY', math_('ADD', math_('MULTIPLY', sep.outputs[0], 0.65), 0.35), math_('ADD', math_('MULTIPLY', sep.outputs[1], 0.7), 0.3))
cam_d = N('ShaderNodeCameraData')
d = cam_d.outputs['View Distance']
fog = math_('MULTIPLY', math_('SUBTRACT', 1.0, math_('EXPONENT', math_('DIVIDE', math_('MAXIMUM', math_('SUBTRACT', d, 4.5), 0.0), -34.0))), 0.95)
geo = N('ShaderNodeNewGeometry'); sxyz = N('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sxyz.inputs[0])
x = sxyz.outputs[0]
endf = math_('MAXIMUM', math_('SMOOTHSTEP' if False else 'MULTIPLY', math_('MAXIMUM', math_('MINIMUM', math_('DIVIDE', math_('SUBTRACT', x, 2 * PER - 8), 8.0), 1.0), 0.0), 1.0),
             math_('MAXIMUM', math_('MINIMUM', math_('DIVIDE', math_('SUBTRACT', -PER + 6, x), 6.0), 1.0), 0.0))
fog = math_('MAXIMUM', fog, endf)
base = N('ShaderNodeRGB'); base.outputs[0].default_value = (0.80, 0.74, 0.80, 1)
fogc = N('ShaderNodeRGB'); fogc.outputs[0].default_value = (0.93, 0.90, 0.94, 1)
mulc = N('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mulc.inputs['Factor'].default_value = 1.0
nt.links.new(base.outputs[0], mulc.inputs[6])
cs = N('ShaderNodeCombineColor'); [nt.links.new(shade, cs.inputs[i]) for i in range(3)]
nt.links.new(cs.outputs[0], mulc.inputs[7])
mix = N('ShaderNodeMix', data_type='RGBA'); nt.links.new(fog, mix.inputs['Factor'])
nt.links.new(mulc.outputs[2], mix.inputs[6]); nt.links.new(fogc.outputs[0], mix.inputs[7])
nt.links.new(mix.outputs[2], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs[0])
for ob in obs: ob.data.materials.append(mat)
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.93 * 0.95 + 0.05 * 0.93, 0.90, 0.94, 1)
camd = bpy.data.cameras.new('C'); camd.lens_unit = 'FOV'; camd.angle = math.radians(100); camd.clip_start = 0.05; camd.clip_end = 400
cam = bpy.data.objects.new('C', camd); sc.collection.objects.link(cam); sc.camera = cam
rot = dict(fwd=(90, 0, -90), back=(90, 0, 90), right=(90, 0, 180))[VIEW]
cam.location = (0, 0, 0); cam.rotation_euler = tuple(math.radians(a) for a in rot)
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform = 'Standard'
_rx, _ry = (int(v) for v in KV.get('res', '1600x900').split('x')); sc.render.resolution_x = _rx; sc.render.resolution_y = _ry; sc.render.image_settings.file_format = 'PNG'
for s in PH:
    for ob in obs: ob.location = (-s, 0, 0)
    sc.render.filepath = os.path.join(DST, f'slide_{VIEW}_s{s:05.1f}' + KV.get('tag', '') + '.png')
    bpy.ops.render.render(write_still=True)
    print('SHOT', sc.render.filepath)
