# verify_hall2.py — PRUEBA del paquete ParaImportar/Hall2: reimporta los FBX en un Blender limpio, les pone materiales
# SOLO EMISIVOS (como el unlit de Unreal con MobileHDR apagado: lo que se ve es el color tal cual) y transformación de
# vista "Standard" (sin AgX: el look ya va horneado en las texturas), y renderiza las cámaras del render para comparar.
# Uso: blender -b -P verify_hall2.py -- <PKG> <dir de los renders de referencia (v9)>
import bpy, os, sys, math, json, traceback
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
PKG, REF = argv[0], argv[1]
R = {}
# colores de pantalla (sRGB) de las piezas sin textura, tomados del render
COLS = {'M_Hall2_Negro_SC': '#000000', 'M_Hall2_LineaLuz_SC': '#FFE2BE', 'M_Hall2_Punto_SC': '#6E5E4E',
        'M_Hall2_CirculoPiso_SC': '#E2D2BE', 'M_Hall2_Cielo_SC': '#FFF6EA'}
TEXS = {'M_Hall2_Boveda_SC': 'T_Hall2_Boveda_Luz.png', 'M_Hall2_Piso_SC': 'T_Hall2_Piso_Luz.png',
        'M_Hall2_Base_SC': 'T_Hall2_Base_Luz.png', 'M_Hall2_Capsula_SC': 'T_Hall2_Capsula_Luz.png'}


def hexlin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def unlit(m, color=None, tex=None, alpha=None):
    m.use_nodes = True if m.node_tree is None else m.use_nodes
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.0
    if tex:
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(os.path.join(PKG, tex), check_existing=True)
        ti.image.colorspace_settings.name = 'sRGB'; ti.interpolation = 'Linear'
        nt.links.new(ti.outputs['Color'], em.inputs['Color'])
    else:
        em.inputs['Color'].default_value = (*hexlin(color), 1)
    if alpha is None:
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    else:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs['Fac'].default_value = alpha
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs['Surface'])


def look_at(ob, t):
    ob.rotation_euler = (Vector(t) - ob.location).to_track_quat('-Z', 'Y').to_euler()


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
    sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.view_settings.exposure = 0.0
    sc.render.resolution_x, sc.render.resolution_y = 1200, 750
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    fbx = sorted(f for f in os.listdir(PKG) if f.endswith('.fbx'))
    for f in fbx:
        bpy.ops.import_scene.fbx(filepath=os.path.join(PKG, f))
    R['importados'] = len(fbx)
    for m in bpy.data.materials:
        base = m.name.split('.')[0]
        if base in TEXS:
            unlit(m, tex=TEXS[base])
        elif base == 'M_Hall2_Vidrio_SC':
            unlit(m, color='#F3E2CC', alpha=0.80)
        elif base == 'M_Hall2_Haz_SC':
            unlit(m, color='#FFE8CC', alpha=0.10)
        elif base in COLS:
            unlit(m, color=COLS[base])
    doc = json.load(open(os.path.join(PKG, 'piezas.json'), encoding='utf-8'))
    leaf = next(o for o in bpy.data.objects if o.name.startswith('SM_Hall2_Puerta_SC'))
    pv = doc['puerta']['pivote_cm']; pivot = Vector((pv[0] / 100, -pv[1] / 100, pv[2] / 100))
    R['tamanos'] = {o.name: [round(x, 2) for x in o.dimensions] for o in bpy.data.objects if o.type == 'MESH'}
    cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam
    EYE = 1.30
    views = {'2_afuera_cerca': (0.0, (0.0, -18.0, EYE), (2.9, -8.65, 1.95 + 0.4), 26),
             '3_puerta_abriendose': (0.55, (0.0, -16.5, EYE), (2.4, -8.65, 1.95 + 0.2), 26),
             '5_adentro': (1.0, (0.0, -5.6, EYE), (0.0, 0.3, 2.3), 17),
             '6_mirando_arriba': (1.0, (0.0, -4.5, EYE), (0.0, 0.8, 6.8), 15),
             '12_base': (1.0, (0.0, -3.7, 1.55), (0.0, 0.0, 0.15), 35)}
    os.makedirs(os.path.join(PKG, 'preview'), exist_ok=True)
    for k, (op, loc, tg, lens) in views.items():
        leaf.location = pivot + Vector((doc['puerta']['recorrido_cm'][0] / 100 * op, 0, 0))
        cam.location = Vector(loc); look_at(cam, tg); cd.lens = lens
        sc.render.filepath = os.path.join(PKG, 'preview', f'importado_{k}.png')
        bpy.ops.render.render(write_still=True)
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('VH_REPORT ' + json.dumps(R))
