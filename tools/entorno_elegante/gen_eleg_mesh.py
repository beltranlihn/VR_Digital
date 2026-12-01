# gen_eleg_mesh.py - Entorno Elegante (E1): arma la malla polar conforme en Blender (en segundo plano) y la exporta a FBX.
# Lee el .npz que escribe eleg_model.py (forma, normal analitica y horneados) y NO calcula nada de forma.
#   "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" --background --factory-startup --python gen_eleg_mesh.py -- <in.npz> <out.fbx> <NOMBRE>
# Canales (todos en UV de precision completa, para no depender de la conversion sRGB del color de vertice):
#   UV0 = (Str, StrMask) · UV1 = (Dz cm, Ph vueltas) · UV2 = (Mv, Tone) · UV3 = (Sun, Occ) · UV4 = (Tuck, Line)
# El importador FBX de Unreal invierte la V (v -> 1 - v): aca se escribe 1 - valor, para que en Unreal llegue el valor.
# Unidades: metros en Blender; el export con apply_unit_scale los lleva a cm. Coordenadas del modelo: X al frente, Y a la izquierda.
import os
import sys

import bpy
import numpy as np

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, NOMBRE = argv[0], argv[1], argv[2]

d = np.load(SRC)
R, H, X, Y, N = d["R"], d["H"], d["X"], d["Y"], d["N"]
NRg, S = R.shape
nv = 1 + NRg * S


def per_vertex(A, centro):
    return np.concatenate([[centro], A.reshape(-1)])


pos = np.zeros((nv, 3))
pos[1:, 0] = X.reshape(-1); pos[1:, 1] = Y.reshape(-1); pos[1:, 2] = H.reshape(-1)
nrm = np.zeros((nv, 3)); nrm[0] = (0, 0, 1); nrm[1:] = N.reshape(-1, 3)

ch = {
    "UV0": (per_vertex(d["Str"], -0.5), per_vertex(d["StrMask"], 0.0)),
    "UV1": (per_vertex(d["Dz"], 0.0), per_vertex(d["Ph"], 0.0)),
    "UV2": (per_vertex(d["Mv"], 0.0), per_vertex(d["Tone"], float(d["Tone"][0].mean()))),
    "UV3": (per_vertex(d["Sun"], float(d["Sun"][0].mean())), per_vertex(d["Occ"], float(d["Occ"][0].mean()))),
    "UV4": (per_vertex(d["Tuck"], 1.0), per_vertex(d["Line"], 0.5)),
    "UV5": (per_vertex(d["N"][..., 0], 0.0), per_vertex(-d["N"][..., 1], 0.0)),   # E4: la normal en float (la de 8 bits escalona), ya en ejes de Unreal (Y invertida)
}

# E5: UV6 = texel de este vertice en las texturas de poses (B en la mitad izquierda, C en la derecha)
if len(argv) > 3:
    _uv6 = np.load(argv[3])
    ch["UV6"] = (_uv6["u"], _uv6["v"])

# caras: abanico central + dos triangulos por celda (a,b,c) (a,c,d) con la diagonal fija
s = np.arange(S); s1 = (s + 1) % S
fan = np.stack([np.zeros(S, dtype=np.int64), 1 + s, 1 + s1], 1)
quads = []
for k in range(NRg - 1):
    a = 1 + k * S + s; b = 1 + (k + 1) * S + s; c = 1 + (k + 1) * S + s1; dd = 1 + k * S + s1
    quads.append(np.stack([a, b, c], 1)); quads.append(np.stack([a, c, dd], 1))
tris = np.concatenate([fan] + quads, 0)
nt = len(tris)

bpy.ops.wm.read_factory_settings(use_empty=True)
me = bpy.data.meshes.new(NOMBRE)
me.vertices.add(nv)
me.vertices.foreach_set("co", pos.astype(np.float32).ravel())
me.loops.add(nt * 3)
me.loops.foreach_set("vertex_index", tris.astype(np.int32).ravel())
me.polygons.add(nt)
me.polygons.foreach_set("loop_start", (np.arange(nt) * 3).astype(np.int32))
me.polygons.foreach_set("loop_total", np.full(nt, 3, dtype=np.int32))
me.update(calc_edges=True)
me.validate(clean_customdata=False)
me.shade_smooth()

lv = np.zeros(len(me.loops), dtype=np.int32)
me.loops.foreach_get("vertex_index", lv)
for nm in sorted(ch):
    u, v = ch[nm]
    uv = me.uv_layers.new(name=nm)
    arr = np.stack([u[lv], 1.0 - v[lv]], 1).astype(np.float32)
    uv.data.foreach_set("uv", arr.ravel())

me.normals_split_custom_set_from_vertices([tuple(x) for x in nrm])
me.update()

# control: caras hacia +Z (vistas desde arriba, antihorario)
pn = np.zeros(nt * 3, dtype=np.float32)
me.polygons.foreach_get("normal", pn)
up = (pn.reshape(-1, 3)[:, 2] > 0).mean()

ob = bpy.data.objects.new(NOMBRE, me)
bpy.context.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)

os.makedirs(os.path.dirname(DST), exist_ok=True)
bpy.ops.export_scene.fbx(
    filepath=DST, use_selection=True, apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
    object_types={'MESH'}, mesh_smooth_type='FACE', use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False,
    path_mode='STRIP', colors_type='NONE', use_tspace=False,
)
print("LISTO %s verts=%d tris=%d uv=%d caras_arriba=%.4f -> %s" % (NOMBRE, len(me.vertices), len(me.polygons), len(me.uv_layers), up, DST))
