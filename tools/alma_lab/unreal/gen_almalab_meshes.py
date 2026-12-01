# -*- coding: utf-8 -*-
"""gen_almalab_meshes.py - mallas del Alma Lab para Unreal (2026-11-21).

SM_AlmaLabSphere_SC: icoesfera nivel 5 del web (= subdivisions 6 de Blender: 10.242 vertices, 20.480 tris), radio 50 uu,
  normales suaves y un UV constante (sin costuras -> Unreal no parte vertices).
SM_AlmaLabMotes_SC: 700 quads (las motas Flow). Cada quad es diminuto (0,5 uu) en su punto de reposo (direccion de la
  mota x 54 uu, para que los bounds sean los de Alma); UV0 = esquina (-1/+1), UV1 = (indice exacto, 0). El WPO del material
  hace todo (particle() modo 4 de shaders.js).

Convencion de gen_alma_aura.py: 1 unidad de Blender = 100 uu; un punto UE (x, y, z) va a Blender como (x, -y, z)/100.
Uso: "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background --factory-startup --python gen_almalab_meshes.py
Salida: VR_Test/Saved/ClaudeScripts/AlmaLab/*.fbx
"""
import math
import os

import bpy

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
SALIDA = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "AlmaLab")
N_MOTES = 700


def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def exportar(ob):
    ruta = os.path.join(SALIDA, ob.name + ".fbx")
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.fbx(filepath=ruta, use_selection=True, apply_unit_scale=True, global_scale=1.0,
                             apply_scale_options='FBX_SCALE_NONE', object_types={'MESH'}, mesh_smooth_type='FACE',
                             use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP')
    return ruta


def esfera():
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=0.5, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = "SM_AlmaLabSphere_SC"
    me = ob.data
    me.name = ob.name
    for p in me.polygons:
        p.use_smooth = True
    lay = me.uv_layers.new(name="UV0")
    for d in lay.data:
        d.uv = (0.5, 0.5)
    return ob, len(me.vertices), len(me.polygons)


def hash11(n):
    # el mismo de shaders.js: fract(sin(n*127.1+1.7)*43758.5453) (solo para el punto de reposo; el shader recalcula)
    x = math.sin(n * 127.1 + 1.7) * 43758.5453
    return x - math.floor(x)


def motas():
    verts, faces, uv0, uv1 = [], [], [], []
    esquinas = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(N_MOTES):
        fi = float(i)
        d = [hash11(fi + 0.13) * 2 - 1, hash11(fi * 1.7 + 3.1) * 2 - 1, hash11(fi * 2.3 + 7.7) * 2 - 1]
        l = math.sqrt(sum(c * c for c in d)) or 1.0
        p = [c / l * 54.0 for c in d]   # uu
        b = len(verts)
        for c in esquinas:   # quad diminuto (0,5 uu) en el plano YZ: el importador descarta los degenerados
            q = (p[0], p[1] + c[0] * 0.25, p[2] + c[1] * 0.25)
            verts.append((q[0] / 100.0, -q[1] / 100.0, q[2] / 100.0))
            uv0.append(c)
            uv1.append((fi, 0.0))
        faces.append((b, b + 1, b + 2, b + 3))
    me = bpy.data.meshes.new("SM_AlmaLabMotes_SC")
    me.from_pydata(verts, [], faces)
    me.validate()
    for nom, datos in (("UV0", uv0), ("UV1", uv1)):
        lay = me.uv_layers.new(name=nom)
        for li, loop in enumerate(me.loops):
            lay.data[li].uv = datos[loop.vertex_index]
    ob = bpy.data.objects.new("SM_AlmaLabMotes_SC", me)
    bpy.context.collection.objects.link(ob)
    return ob, len(me.vertices), len(me.polygons)


if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    limpiar()
    ob, nv, nf = esfera()
    print("VERIF esfera", nv, "verts", nf, "tris", exportar(ob))
    limpiar()
    ob, nv, nf = motas()
    print("VERIF motas", nv, "verts", nf, "quads", exportar(ob))
