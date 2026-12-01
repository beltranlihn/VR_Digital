# planb_verifica_fbx.py — reimporta SM_PaletteTerr4_Cupula_SC.fbx y decodifica sus UV COMO LAS LEE UE (v_UE = 1 - v_FBX,
# vectores en ejes de UE: y -> -y para volver a Blender). Recalcula la pose con la fórmula del LEEME a 0,1/0,3/0,5 s y la
# compara con el SK verdadero (formas + escala del hueso root) de la copia del .blend.
import bpy, sys, json, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
argv = sys.argv[sys.argv.index('--') + 1:]
fbx = argv[0]
R = {}
def prog(t, a, b): return min(1.0, max(0.0, (t - a) / (b - a)))
def back(p, k): q = p - 1.0; return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2
def sm(p): return p * p * (3 - 2 * p)
sc = bpy.context.scene
rig = bpy.data.objects['SK_PaletteTerr4_SC_Rig']; ob = bpy.data.objects['SK_PaletteTerr4_SC']
before = set(bpy.data.objects)
bpy.ops.import_scene.fbx(filepath=fbx)
smo = next(o for o in bpy.data.objects if o not in before and o.type == 'MESH')
me = smo.data
R['uv'] = [u.name for u in me.uv_layers]; R['v'] = len(me.vertices); R['tris'] = sum(len(p.vertices) - 2 for p in me.polygons)
n = len(me.loops)
lv = np.zeros(n, dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
def uv(i):
    a = np.zeros(n * 2); me.uv_layers[i].data.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 1] = 1.0 - a[:, 1]; return a  # como UE
U = [uv(i) for i in range(len(me.uv_layers))]
Er = np.stack([U[1][:, 0], U[1][:, 1], U[2][:, 0]], 1)
Eb = np.stack([U[2][:, 1], U[3][:, 0], U[3][:, 1]], 1)
Ec = np.stack([U[4][:, 0], U[4][:, 1], U[5][:, 0]], 1)
toB = lambda v: v * np.array([1.0, -1.0, 1.0])
Er, Eb, Ec = toB(Er), toB(Eb), toB(Ec)
P0 = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', P0); P0 = P0.reshape(-1, 3)   # cm locales
# por vértice (las esquinas de un vértice tienen el mismo delta)
nv = len(me.vertices)
def per_vert(a):
    out = np.zeros((nv, 3)); out[lv] = a; return out
Er, Eb, Ec = per_vert(Er), per_vert(Eb), per_vert(Ec)
# vértices del plato en el SK (mismo orden que la SM: los de peso root, en orden)
g = ob.vertex_groups['root']
plate = [v.index for v in ob.data.vertices if any(gg.group == g.index and gg.weight > 0.5 for gg in v.groups)]
act = bpy.data.actions['A_PaletteTerr4_Armado_SC']; rig.animation_data_create(); rig.animation_data.action = act
sl = list(act.slots)
if sl: rig.animation_data.action_slot = sl[0]
err = {}
for t in (0.1, 0.3, 0.5):
    cR = sm(prog(t, 0.18, 0.55)); cB = back(prog(t, 0.30, 0.58), 1.4); cC = back(prog(t, 0.40, 0.68), 1.4)
    s = 0.25 + 0.75 * max(0.0, back(prog(t, 0.0, 0.32), 1.0))
    P = P0 + (s - 1) * P0 + s * (cR * Er + cB * Eb + cC * Ec)
    sc.frame_set(int(round(t * 60)))
    dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); mt = ev.to_mesh()
    PT = np.zeros(len(mt.vertices) * 3); mt.vertices.foreach_get('co', PT); PT = PT.reshape(-1, 3)[plate] * 100.0
    ev.to_mesh_clear()
    err[t] = round(float(np.linalg.norm(PT - P, axis=1).max()), 4)
R['error_cm_formula_UE_vs_SK'] = err
N = np.stack([U[5][:, 1], U[6][:, 0], U[6][:, 1]], 1); N = toB(N)
R['N05_norma'] = [round(float(np.linalg.norm(N, axis=1).min()), 4), round(float(np.linalg.norm(N, axis=1).max()), 4)]
print('VF ' + json.dumps(R))
