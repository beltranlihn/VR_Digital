# orb_verifica.py — reimporta las 2 piezas del orb y la perla del mando (FBX originales) en un Blender limpio, con la
# textura del mando, y renderiza: cerrado y a mitad del cierre (curva del LEEME). Fondo neutro oscuro, solo el objeto.
import bpy, sys, os, json, math
from mathutils import Vector, Matrix, Euler
a = sys.argv[sys.argv.index('--') + 1:]; D, PERLA, BC = a
R = {}
def prog(t, x, y): return min(1, max(0, (t - x) / (y - x)))
def back(p, k): q = p - 1; return 1 + (k + 1) * q ** 3 + k * q ** 2
def pose(piece, t):     # t de cierre (0..0,35 s) -> (dx_cm, roll_grados, escala)
    t0, t1, d0, a0 = (0.0, 0.25, -1.2, 70.0) if piece == 'cuerpo' else (0.10, 0.35, 1.2, -70.0)
    p = prog(t, t0, t1)
    if p <= 0: return d0, a0, 0.0
    return d0 * (1 - back(p, 0.55)), a0 * (1 - back(p, 0.9)), max(0.0, back(p, 1.25))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
obs = {}
for nm, f in (('cuerpo', 'SM_Mando2OrbCuerpo_SC.fbx'), ('cara', 'SM_Mando2OrbCara_SC.fbx'), ('perla', PERLA)):
    before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=os.path.join(D, f) if nm != 'perla' else f)
    o = next(x for x in bpy.data.objects if x not in before and x.type == 'MESH'); obs[nm] = o
    R[nm] = dict(tris=sum(len(p.vertices) - 2 for p in o.data.polygons), dims_mm=[round(x * 1000, 2) for x in o.dimensions])
m = bpy.data.materials.new('BC'); m.use_nodes = True; nt = m.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(BC)
nt.links.new(ti.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.62
for o in obs.values():
    o.data.materials.clear(); o.data.materials.append(m)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
try:
    pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
    for dv in pf.devices: dv.use = True
    sc.cycles.device = 'GPU'
except BaseException: pass
sc.render.resolution_x, sc.render.resolution_y = 800, 600
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
bgn = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bgn.inputs['Color'].default_value = (0.055, 0.06, 0.08, 1); bgn.inputs['Strength'].default_value = 0.5
def look(o, t): o.rotation_euler = (Vector(t) - o.location).to_track_quat('-Z', 'Y').to_euler()
for nm, loc, en in (('K', (-0.05, -0.06, 0.08), 0.35), ('F', (0.07, -0.03, 0.01), 0.08), ('Rm', (0.03, 0.08, 0.04), 0.25)):
    L = bpy.data.lights.new(nm, 'AREA'); L.size = 0.06; L.energy = en; lo = bpy.data.objects.new(nm, L); sc.collection.objects.link(lo); lo.location = loc; look(lo, (0, 0, 0))
cd = bpy.data.cameras.new('C'); cam = bpy.data.objects.new('C', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.lens = 60; cd.clip_start = 0.001
base = {k: o.matrix_world.copy() for k, o in obs.items()}
def setpose(t):
    for k in ('cuerpo', 'cara'):
        dx, ang, s = pose(k, t)
        o = obs[k]
        o.matrix_world = base[k] @ Matrix.Translation((dx * 0.01 / o.matrix_world.to_scale()[0] * 0 + dx, 0, 0)) if False else Matrix.Translation((dx * 0.01, 0, 0)) @ Matrix.Rotation(math.radians(ang), 4, 'X') @ base[k] @ Matrix.Diagonal((max(s, 1e-4),) * 3 + (1,))
for tag, t, cl in (('cerrado', 0.35, (0.05, -0.05, 0.03)), ('cerrando_t015', 0.15, (0.05, -0.05, 0.03)), ('cerrando_t025', 0.25, (0.05, -0.05, 0.03)), ('cerrado_de_frente', 0.35, (0.07, -0.0, 0.01))):
    setpose(t); cam.location = cl; look(cam, (0.002, 0, 0))
    sc.render.filepath = os.path.join(D, 'preview', f'orb_{tag}.png'); bpy.ops.render.render(write_still=True)
print('OV ' + json.dumps(R))
