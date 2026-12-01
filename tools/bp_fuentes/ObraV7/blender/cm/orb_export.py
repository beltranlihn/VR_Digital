# orb_export.py — paquete del orb de goma "A · guijarro sellado" (elegido por Beltrán 11-23) para el mando v2.
#   blender -b --factory-startup -P orb_export.py -- <dir ObraV7/import_cm/MandoV2/OrbGoma> <T_Mando2_BC.png>
# 2 piezas rígidas, cerradas (cada una con su tapa oscura en la junta), en el MARCO DE LA PERLA: el mismo de
# SM_Mando2Perla_SC (origen en el centro de la perla, +X = adelante; export_mando2.py: fwd.to_track_quat('X','Z')).
# Material = el del mando (M_Mando2_SC / MI_Mando2_SC): la UV0 de cada zona cae en una mancha uniforme del atlas del mando
# (color exacto, máscara 0, normal plana), así no hace falta material nuevo. En cm (UnitScaleFactor 1).
import bpy, bmesh, sys, os, json, math, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, BCP = argv[0], argv[1]
R = {}
PC = Vector((0.0077, -0.05996, 0.01065))
FWD = Vector((0.0117, -0.981, 0.1937)).normalized()
A_, C_ = 0.0082, 0.0068                  # Ø 16,4 mm × 13,6 mm
NU = 20
TILT = 24.0
J = 26.0                                 # latitud de la junta (en el marco inclinado)
# manchas uniformes del atlas del mando (u, v de Blender), medidas sobre T_Mando2_BC/M/N (bloque de 15 px: M = 0, N plana)
SPOT = {'cara': (0.17700, 0.54126), 'cuerpo': (0.58667, 0.85034), 'junta': (0.61011, 0.92407)}
SPOT_R = 0.0015                          # radio de la isla UV alrededor de la mancha (≈ 3 px: dentro del bloque uniforme)


def frame_orb():
    z = FWD; up = Vector((0, 0, 1)); x = up.cross(z).normalized(); y = z.cross(x)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = x[i], y[i], z[i]
    M.translation = PC
    return M @ Matrix.Rotation(math.radians(TILT), 4, 'X')


TO_PERLA = FWD.to_track_quat('X', 'Z').to_matrix().to_4x4().inverted() @ Matrix.Translation(-PC)
M_ALL = TO_PERLA @ frame_orb()


def pebble(u, v, n=2.6):
    cu, su, cv, sv = math.cos(u), math.sin(u), math.cos(v), math.sin(v)
    f = lambda x: math.copysign(abs(x) ** (2.0 / n), x)
    return Vector((A_ * f(cv) * f(cu), A_ * f(cv) * f(su), C_ * f(sv)))


def build(name, lats, zone_of, cap_at_first):
    V, F, Z, S = [], [], [], []
    rings = []
    for lat in lats:
        v = math.radians(lat)
        if abs(lat) == 90:
            V.append(pebble(0, v)); rings.append([len(V) - 1] * NU); continue
        r = []
        for j in range(NU):
            p = pebble(2 * math.pi * j / NU, v)
            if 25.0 < lat < 27.0:                          # fondo de la junta, hundido 0,5 mm
                k = 1 - 0.0005 / math.hypot(p.x, p.y); p = Vector((p.x * k, p.y * k, p.z))
            V.append(p); r.append(len(V) - 1)
        rings.append(r)
    for i in range(len(lats) - 1):
        for j in range(NU):
            jn = (j + 1) % NU
            q = list(dict.fromkeys([rings[i][j], rings[i][jn], rings[i + 1][jn], rings[i + 1][j]]))
            F.append(q); Z.append(zone_of(0.5 * (lats[i] + lats[i + 1]))); S.append(True)
    # tapa plana en la junta (vértices propios: arista viva), zona junta
    ri = 0 if cap_at_first else len(lats) - 1
    ring = [V[k] for k in rings[ri]]
    c = sum(ring, Vector()) / len(ring)
    b = len(V); V.extend(ring); V.append(c)
    for j in range(NU):
        F.append([b + j, b + (j + 1) % NU, b + NU]); Z.append('junta'); S.append(False)
    V = [M_ALL @ p for p in V]
    ZI = {'cara': 0, 'cuerpo': 1, 'junta': 2}
    for i, lat_mid in enumerate([None] * 0):
        pass
    # zona por fila: la junta son las filas que tocan el fondo (25,1..26,9) o la tapa
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V], [], F); me.update()
    for i, p in enumerate(me.polygons):
        p.use_smooth = S[i]
    zi = []
    for i in range(len(F)):
        if Z[i] == 'junta':
            zi.append(2)
        else:
            zi.append(ZI[Z[i]])
    # filas de la junta: las que tienen un vértice hundido
    rows_j = set()
    for i in range(len(lats) - 1):
        if 24.4 < 0.5 * (lats[i] + lats[i + 1]) < 27.6:
            rows_j.add(i)
    for i in range(len(lats) - 1):
        if i in rows_j:
            for j in range(NU):
                zi[i * NU + j] = 2
    me.attributes.new('zona', 'INT', 'FACE').data.foreach_set('value', zi)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    inv = M_ALL.inverted()
    zv = np.zeros(len(me.polygons), dtype=np.int32); me.attributes['zona'].data.foreach_get('value', zv)
    zl = [['cara', 'cuerpo', 'junta'][k] for k in zv]
    # UV0: cada zona, una isla chica (proyección plana) centrada en su mancha del atlas
    uvl = me.uv_layers.new(name='UV0')
    for p in me.polygons:
        su, sv = SPOT[zl[p.index]]
        for li in p.loop_indices:
            co = inv @ me.vertices[me.loops[li].vertex_index].co
            uvl.data[li].uv = (su + SPOT_R * co.x / A_, sv + SPOT_R * co.y / A_)
    mat = bpy.data.materials.get('M_Mando2_SC') or bpy.data.materials.new('M_Mando2_SC')
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob, zl


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    os.makedirs(OUT, exist_ok=True)
    cuerpo, zc = build('SM_Mando2OrbCuerpo_SC', [-90, -58, -28, -2, 15, 23.8, 25.1, J], lambda lat: 'cuerpo', False)
    cara, zf = build('SM_Mando2OrbCara_SC', [J, 26.9, 28.2, 45, 66, 90], lambda lat: 'cara', True)
    for ob in (cuerpo, cara):
        R[ob.name] = dict(tris=len(ob.data.polygons), zonas={z: ob.data and [x for x in (zc if ob is cuerpo else zf)].count(z) for z in SPOT})
        co = np.array([v.co[:] for v in ob.data.vertices])
        R[ob.name]['caja_mm'] = [round(float(x) * 1000, 2) for x in (co.max(0) - co.min(0))]
        R[ob.name]['centro_caja_mm'] = [round(float(x) * 500, 2) for x in (co.max(0) + co.min(0))]
    # comprobar el color del atlas en cada UV (debe ser el de la zona)
    img = bpy.data.images.load(BCP); w, h = img.size
    px = np.zeros(w * h * 4, dtype=np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4)
    chk = {}
    for ob, zl in ((cuerpo, zc), (cara, zf)):
        for p in ob.data.polygons:
            uv = ob.data.uv_layers['UV0'].data[p.loop_indices[0]].uv
            c = px[int(uv[1] * h), int(uv[0] * w), :3]
            chk.setdefault(zl[p.index], set()).add(tuple(int(round(x * 255)) for x in c))
    R['color_atlas_por_zona'] = {k: sorted(v)[:3] for k, v in chk.items()}
    # FBX en cm (datos ×100, escena en cm, FBX_SCALE_NONE)
    bpy.context.scene.unit_settings.scale_length = 0.01
    for ob in (cuerpo, cara):
        ob.data.transform(Matrix.Scale(100.0, 4))
        bpy.context.view_layer.update()
        for o in bpy.context.view_layer.objects:
            o.hide_set(False); o.select_set(o == ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, ob.name + '.fbx'), use_selection=True, object_types={'MESH'},
                                 apply_unit_scale=True, global_scale=1.0, apply_scale_options='FBX_SCALE_NONE',
                                 axis_forward='-Z', axis_up='Y', use_mesh_modifiers=False, mesh_smooth_type='FACE',
                                 use_tspace=True, colors_type='NONE', bake_anim=False, path_mode='AUTO', embed_textures=False)
    R['seleccion_ok'] = True
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'OrbGoma_Quest.blend'))
    R['ok'] = True
except BaseException:
    import traceback as tb
    R['error'] = tb.format_exc()
print('OX ' + json.dumps(R, ensure_ascii=False, default=str))
