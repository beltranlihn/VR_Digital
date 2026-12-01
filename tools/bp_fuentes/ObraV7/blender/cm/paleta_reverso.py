# paleta_reverso.py — el reverso de la paleta: el ALTO aprobado (copia de PaletteTerrazas4_APROBADA.blend) contra el BAJO de
# Quest (import_cm SK + T_PaletteTerr4_BC), mismas cámaras desde abajo, luz pareja (para leer colores, no sombras).
import bpy, sys, os, math, json
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; OUT, SK, BCP = a
sc = bpy.context.scene
alto = [o for o in bpy.data.objects if o.type == 'MESH']
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=SK)
bajo = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
for o in bpy.data.objects:
    if o not in before and o.type == 'ARMATURE':
        if o.animation_data: o.animation_data.action = None
        for pb in o.pose.bones: pb.matrix_basis.identity()
for o in bajo:
    if o.data.shape_keys and o.data.shape_keys.animation_data: o.data.shape_keys.animation_data.action = None
    if o.data.shape_keys:
        for kb in o.data.shape_keys.key_blocks[1:]: kb.value = 0.0
bpy.context.view_layer.update()
# caras abiertas: aristas de borde del bajo
import bmesh
bm = bmesh.new(); bm.from_mesh(bajo[0].data); nb = sum(1 for e in bm.edges if e.is_boundary); bm.free()
bma = bmesh.new(); pl = next(o for o in alto if o.name == 'SM_PaletteTerr4_Plate_SC'); bma.from_mesh(pl.data); na = sum(1 for e in bma.edges if e.is_boundary); bma.free()
print('BORDES bajo', nb, 'alto_plato', na)
m = bpy.data.materials.new('BC'); m.use_nodes = True; nt = m.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(BCP)
uvn = nt.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'UV0'; nt.links.new(uvn.outputs['UV'], ti.inputs['Vector'])
nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.7
for o in bajo:
    for i in range(len(o.data.materials)):
        o.data.materials[i] = m
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.hide_render = True
w = sc.world; w.use_nodes = True
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs['Color'].default_value = (1, 1, 1, 1); bg.inputs['Strength'].default_value = 0.9
# fondo oscuro para la cámara, luz pareja blanca para los objetos
lp = w.node_tree.nodes.new('ShaderNodeLightPath'); b2 = w.node_tree.nodes.new('ShaderNodeBackground'); b2.inputs['Color'].default_value = (0.05, 0.055, 0.07, 1)
mx = w.node_tree.nodes.new('ShaderNodeMixShader'); out = next(n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD')
w.node_tree.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac']); w.node_tree.links.new(bg.outputs['Background'], mx.inputs[1]); w.node_tree.links.new(b2.outputs['Background'], mx.inputs[2]); w.node_tree.links.new(mx.outputs['Shader'], out.inputs['Surface'])
sc.render.resolution_x, sc.render.resolution_y = 900, 700; sc.cycles.samples = 48
sc.view_settings.view_transform = 'Standard'
cam = sc.camera; cam.data.lens = 50; cam.data.clip_start = 0.01
def look(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
views = {'abajo': (0.0, 0.0, -0.9), 'abajo_tres_cuartos': (-0.45, -0.55, -0.45), 'canto_bajo': (0.0, -0.9, -0.12)}
for grupo, obs in (('alto_aprobado', alto), ('bajo_quest', bajo)):
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o not in obs
    for vn, loc in views.items():
        cam.location = loc; look(cam, (0, 0.01, 0.01))
        sc.render.filepath = os.path.join(OUT, f'reverso_{grupo}_{vn}.png'); bpy.ops.render.render(write_still=True)
print('RV ok', len(alto), len(bajo))
