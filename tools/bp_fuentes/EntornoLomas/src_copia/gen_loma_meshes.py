# -*- coding: utf-8 -*-
"""gen_loma_meshes.py - mallas del Entorno Lomas para Unreal (2026-11-21). Plantilla: tools/alma_lab/unreal/gen_almalab_meshes.py.

SM_LomaDisc_<N>_SC (N = 97, 65, 49, 33, 25, 17): disco unidad de radio 100 uu, plano (z = 0), grilla N x N llevada al circulo con el
  mapeo concentrico de Shirley-Chiu (quads parejos, sin polo central; el borde cae exacto en el circulo). Normales +Z. UV0 = grilla.
  El shader calcula todo desde LocalPosition.xy / 100.
SM_LomaTufts_SC (hito 6): 2.000 mechones x 3 hojas triangulares. Cada vertice esta en la RAIZ de su mechon sobre el disco (x, y en uu,
  z = 0; triangulo de 0,3 uu) -> los limites son los del disco. UV0 = (lado de la hoja -1..1, altura 0..1); UV1 = (angulo 0..1, semilla 0..1). El material
  arma la hoja en mundo (WPO).

Convencion: 1 unidad de Blender = 100 uu (apply_unit_scale). Un punto UE (x, y, z) va a Blender como (x, -y, z)/100.
Uso: "C:\\Program Files\\Blender Foundation\\Blender 5.2\\blender.exe" --background --factory-startup --python gen_loma_meshes.py
Salida: VR_Test/Saved/ClaudeScripts/EntornoLomas/*.fbx
"""
import math
import os
import random

import bpy

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SALIDA = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "EntornoLomas")
NS = (97, 65, 49, 33, 25, 17)
N_TUFTS = 2000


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


def concentrico(a, b):
    if a == 0 and b == 0:
        return 0.0, 0.0
    if abs(a) > abs(b):
        r, phi = a, (math.pi / 4) * (b / a)
    else:
        r, phi = b, math.pi / 2 - (math.pi / 4) * (a / b)
    return r * math.cos(phi), r * math.sin(phi)


def disco(N):
    verts, uvs = [], []
    for i in range(N):
        for j in range(N):
            a = -1 + 2 * i / (N - 1)
            b = -1 + 2 * j / (N - 1)
            x, y = concentrico(a, b)
            verts.append((x, y, 0.0))
            uvs.append((i / (N - 1), j / (N - 1)))
    faces = []
    for i in range(N - 1):
        for j in range(N - 1):
            v0 = i * N + j
            faces.append((v0, v0 + N, v0 + N + 1, v0 + 1))
    name = "SM_LomaDisc_%d_SC" % N
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.validate()
    # normales hacia +Z
    up = sum(1 for p in me.polygons if p.normal.z > 0)
    if up < len(me.polygons) / 2:
        for p in me.polygons:
            p.flip()
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    lay = me.uv_layers.new(name="UV0")
    for li, loop in enumerate(me.loops):
        lay.data[li].uv = uvs[loop.vertex_index]
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    nz = sum(1 for p in me.polygons if p.normal.z > 0)
    return ob, len(me.vertices), len(me.polygons), nz


def tufts():
    rnd = random.Random(20261121)
    verts, faces, uv0, uv1 = [], [], [], []
    placed = 0
    while placed < N_TUFTS:
        # mas densos cerca de la orilla y de la cima
        x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        r = math.hypot(x, y)
        if r > 0.985:
            continue
        w = 0.35 + 1.4 * max(0.0, (r - 0.7) / 0.3) ** 2 + 0.6 * max(0.0, 1 - r / 0.35)
        if rnd.random() > w / 2.0:
            continue
        ang0, seed = rnd.random(), rnd.random()
        for k in range(3):
            b = len(verts)
            ang = (ang0 + k / 3.0) % 1.0
            for side, hgt in ((-1.0, 0.0), (1.0, 0.0), (0.0, 1.0)):
                # triangulo diminuto (0,3 uu) y no degenerado: el importador de Unreal descarta los degenerados (Alma Lab)
                verts.append((x + 0.003 * side, y + 0.003 * hgt, 0.0))
                uv0.append((side, hgt))
                uv1.append((ang, seed))
            faces.append((b, b + 1, b + 2))
        placed += 1
    me = bpy.data.meshes.new("SM_LomaTufts_SC")
    me.from_pydata(verts, [], faces)
    me.validate()
    for nom, datos in (("UV0", uv0), ("UV1", uv1)):
        lay = me.uv_layers.new(name=nom)
        for li, loop in enumerate(me.loops):
            lay.data[li].uv = datos[loop.vertex_index]
    ob = bpy.data.objects.new("SM_LomaTufts_SC", me)
    bpy.context.collection.objects.link(ob)
    return ob, len(me.vertices), len(me.polygons)


if __name__ == "__main__":
    os.makedirs(SALIDA, exist_ok=True)
    for N in NS:
        limpiar()
        ob, nv, nf, nz = disco(N)
        print("VERIF disco", N, nv, "verts", nf, "quads", nz, "hacia +Z", exportar(ob))
    limpiar()
    ob, nv, nf = tufts()
    print("VERIF tufts", nv, "verts", nf, "tris", exportar(ob))
