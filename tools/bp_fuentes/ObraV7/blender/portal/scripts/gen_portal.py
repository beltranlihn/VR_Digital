# gen_portal.py — bocetos y modelo del portal V7 (familia "piedra en capas"). Headless:
#   blender -b --factory-startup -P gen_portal.py -- <dir_salida> <variantes A,B,C> <muestras> <vistas 1,2,3,4> [blend_out]
# Solo el objeto, fondo neutro oscuro. La geometría está en portal_geo.py.
import bpy, bmesh, sys, os, math, json, time, traceback
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import portal_geo as G

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0]
VARS = argv[1].split(',') if len(argv) > 1 else ['A']
SAMPLES = int(argv[2]) if len(argv) > 2 else 32
VIEWS = argv[3].split(',') if len(argv) > 3 else ['1', '2', '3', '4']
BLEND = argv[4] if len(argv) > 4 else ''
RES = (960, 720)
REPORT = {}
os.makedirs(OUT, exist_ok=True)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def principled(name, col, rough, emis=None, es=0.0):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = 0.25
    if emis:
        b.inputs['Emission Color'].default_value = (*emis, 1)
        b.inputs['Emission Strength'].default_value = es
    return m


def membrane_mat():
    m = bpy.data.materials.new('M_PortalMembrana_prev')
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    attr = nt.nodes.new('ShaderNodeAttribute'); attr.attribute_name = 'rho'
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (*srgb('#FFFFFF'), 1)
    ramp.color_ramp.elements[1].position = 1.0; ramp.color_ramp.elements[1].color = (*srgb('#C9D6F2'), 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 2.6
    nt.links.new(attr.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], em.inputs['Color'])
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m


def mesh_obj(name, V, F, coll):
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    me.update()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def build_variant(key, mats, coll):
    P = G.VARIANTS[key]
    pieces = G.build_all(P)
    obs, tris = [], 0
    for p in pieces:
        ob = mesh_obj(f'PT_{key}_{p["name"]}', p['V'], p['F'], coll)
        me = ob.data
        for i, f in enumerate(me.polygons):
            f.material_index = p['Z'][i]
            f.use_smooth = p['S'][i]
        for z in ('cara', 'junta', 'espalda', 'losa'):
            me.materials.append(mats[z])
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        tris += sum(len(f.vertices) - 2 for f in me.polygons)
        obs.append(ob)
    V, F, RHO, UV = G.membrane(P)
    mb = mesh_obj(f'PT_{key}_Membrana', V, F, coll)
    at = mb.data.attributes.new('rho', 'FLOAT', 'POINT'); at.data.foreach_set('value', RHO)
    mb.data.materials.append(mats['membrana'])
    tris_m = sum(len(f.vertices) - 2 for f in mb.data.polygons)
    REPORT.setdefault('tris', {})[key] = dict(piedra=tris, membrana=tris_m, total=tris + tris_m)
    return obs + [mb]


def world(bg, amb):
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    for n in list(nt.nodes):
        if n.name != out.name:
            nt.nodes.remove(n)
    lp = nt.nodes.new('ShaderNodeLightPath')
    b1 = nt.nodes.new('ShaderNodeBackground'); b1.inputs['Color'].default_value = (*srgb('#9AA3BD'), 1); b1.inputs['Strength'].default_value = amb
    b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs['Color'].default_value = (*srgb(bg), 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    nt.links.new(b1.outputs['Background'], mx.inputs[1]); nt.links.new(b2.outputs['Background'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])


def area(name, loc, size, energy, color, target=(0, 0, 0)):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    ob = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; look_at(ob, target)
    return ob


VIEWDEF = {
    '1': ('usuario', (0.25, -3.4, -0.12), (0, 0, 0), 32),
    '2': ('tres_cuartos', (-2.7, -3.1, 0.9), (0, 0, 0), 42),
    '3': ('perfil', (-4.4, -0.55, 0.25), (0, 0, 0), 50),
    '4': ('detalle', (-1.25, -1.35, 1.25), (-0.62, 0.0, 0.72), 45),
}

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
    mats = dict(cara=principled('M_PT_Cara', srgb(G.COL['cara']), 0.78),
                junta=principled('M_PT_Junta', srgb(G.COL['junta']), 0.9),
                espalda=principled('M_PT_Espalda', srgb(G.COL['espalda']), 0.8),
                losa=principled('M_PT_Losa', srgb(G.COL['losa']), 0.8),
                membrana=membrane_mat())
    world('#24262C', 0.10)
    area('KEY', (-2.6, -3.2, 2.8), 2.4, 1400, (1.0, 0.975, 0.95))
    area('FILL', (3.0, -2.4, 0.2), 3.0, 260, (0.8, 0.86, 1.0))
    area('RIM', (1.5, 3.0, 2.0), 2.0, 900, (0.9, 0.93, 1.0))
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    for key in VARS:
        coll = bpy.data.collections.new(f'PT_{key}'); sc.collection.children.link(coll)
        build_variant(key, mats, coll)
    for key in VARS:
        for c in sc.collection.children:
            c.hide_render = (c.name != f'PT_{key}')
        for v in VIEWS:
            nm, loc, tgt, lens = VIEWDEF[v]
            cam.location = loc; look_at(cam, tgt); cd.lens = lens
            p = os.path.join(OUT, f'portal_{key}_{v}_{nm}.png'); sc.render.filepath = p
            t0 = time.time(); bpy.ops.render.render(write_still=True)
            REPORT.setdefault('renders', {})[f'{key}{v}'] = round(time.time() - t0, 1)
    if BLEND:
        for c in sc.collection.children:
            c.hide_render = False
        bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    REPORT['ok'] = True
except BaseException as ex:
    REPORT['error'] = repr(ex); REPORT['tb'] = traceback.format_exc()
with open(os.path.join(OUT, 'report.json'), 'w') as f:
    json.dump(REPORT, f, indent=1)
print('REPORT', json.dumps(REPORT)[:1500])
