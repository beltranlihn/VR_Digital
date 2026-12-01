# planb2_verifica_fbx.py — reimporta la cúpula v2 y la decodifica COMO UE (v_UE = 1 - v_FBX; ejes de UE); recalcula la
# pose con la fórmula del LEEME v2 y la compara con el SK verdadero de la copia del .blend, de 0 a 1,1 s.
import bpy, sys, json
import numpy as np
fbx = sys.argv[sys.argv.index('--') + 1]
def prog(t, a, b): return np.clip((t - a) / (b - a), 0, 1)
def back(p, k): q = p - 1.0; return 1.0 + (k + 1.0) * q ** 3 + k * q ** 2
def sm(p): return p * p * (3 - 2 * p)
sc = bpy.context.scene
rig = bpy.data.objects['SK_PaletteTerr4_SC_Rig']; ob = bpy.data.objects['SK_PaletteTerr4_SC']
before = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=fbx)
smo = next(o for o in bpy.data.objects if o not in before and o.type == 'MESH'); me = smo.data
n = len(me.loops); lv = np.zeros(n, dtype=np.int32); me.loops.foreach_get('vertex_index', lv)
def uv(i):
    a = np.zeros(n * 2); me.uv_layers[i].data.foreach_get('uv', a); a = a.reshape(-1, 2); a[:, 1] = 1.0 - a[:, 1]; return a
U = [uv(i) for i in range(len(me.uv_layers))]
nv = len(me.vertices)
def pv(a): o = np.zeros(nv); o[lv] = a; return o
zR, zB = pv(U[1][:, 0]), pv(U[1][:, 1]); zC, zCa = pv(U[2][:, 0]), pv(U[2][:, 1]); zBo, zE = pv(U[3][:, 0]), pv(U[3][:, 1]); tE = pv(U[4][:, 0])
P0 = np.zeros(nv * 3); me.vertices.foreach_get('co', P0); P0 = P0.reshape(-1, 3)
g = ob.vertex_groups['root']
plate = [v.index for v in ob.data.vertices if any(gg.group == g.index and gg.weight > 0.5 for gg in v.groups)]
act = bpy.data.actions['A_PaletteTerr4_Armado_SC']; rig.animation_data_create(); rig.animation_data.action = act
sl = list(act.slots)
if sl: rig.animation_data.action_slot = sl[0]
err = {}
for f in range(0, 67, 3):
    t = f / 60.0
    s = 0.25 + 0.75 * max(0.0, back(prog(t, 0.0, 0.32), 1.0))
    dz = (sm(prog(t, .18, .55)) * zR + back(prog(t, .30, .58), 1.4) * zB + back(prog(t, .40, .68), 1.4) * zC
          + back(prog(t, .50, .78), 0.8) * zCa + back(prog(t, .56, .82), 1.4) * zBo + sm(prog(t, tE - 0.10, tE)) * zE)
    P = P0.copy(); P[:, 2] += dz; P *= s
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); mt = ev.to_mesh()
    PT = np.zeros(len(mt.vertices) * 3); mt.vertices.foreach_get('co', PT); PT = PT.reshape(-1, 3)[plate] * 100.0; ev.to_mesh_clear()
    if f == 0: continue   # t = 0: el SK tiene la escala en 1e-4 (oculto)
    err[round(t, 3)] = round(float(np.linalg.norm(PT - P, axis=1).max()), 4)
print('VF2 ' + json.dumps(dict(uv=[u.name for u in me.uv_layers], v=nv, max_err_cm=max(err.values()), cuadros=len(err))))
