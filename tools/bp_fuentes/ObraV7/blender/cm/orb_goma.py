# orb_goma.py — dos propuestas del ORB de goma que envuelve la perla del mando v2 al elegir ERASER (Beltrán, 11-23).
# Corre sobre una COPIA de la escena aprobada del mando (MandoV2/renders/MandoV2_blanco.blend): mismas luces, mismos
# materiales de la paleta B. Nunca guarda el .blend.
#   blender -b <copia> -P orb_goma.py -- <dir salida>
# A · "guijarro sellado": guijarro mate cerrado, 1,6 × la perla, partido por una junta inclinada 18° (el estrato del pie del
#     mando): la punta queda tapada y sin luz (la goma no pinta).
# B · "cáscara con ventana": dos casquetes (adelante y atrás) que encierran la perla y dejan una ventana en el ecuador:
#     solo asoma la banda de luz de la perla, guardada.
import bpy, bmesh, sys, os, json, math, traceback
import numpy as np
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]
R = {}
PC = Vector((0.0077, -0.05996, 0.01065))                        # centro de la perla (piezas.json)
FWD = Vector((0.0117, -0.981, 0.1937)).normalized()             # eje de la perla (adelante)
CTR = Vector((0.004, 0.006, -0.024))


def frame(z_axis):
    z = z_axis.normalized(); up = Vector((0, 0, 1))
    x = up.cross(z).normalized(); y = z.cross(x)
    M = Matrix.Identity(4)
    for i in range(3):
        M[i][0], M[i][1], M[i][2] = x[i], y[i], z[i]
    M.translation = PC
    return M


def mk(name, V, F, mi, mats):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    for m in mats:
        me.materials.append(m)
    for i, p in enumerate(me.polygons):
        p.material_index = mi[i]; p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def pebble_pt(u, v, a, c, n=2.6):
    """superelipsoide suave: u = azimut, v = latitud (−π/2..π/2); a = radio ecuatorial, c = semieje del polo."""
    cu, su_, cv, sv = math.cos(u), math.sin(u), math.cos(v), math.sin(v)
    e = 2.0 / n
    f = lambda x: math.copysign(abs(x) ** e, x)
    return (a * f(cv) * f(cu), a * f(cv) * f(su_), c * f(sv))


def build_A(mats):
    """Guijarro cerrado; el polo del parámetro es la normal de la junta (inclinada 18° respecto del eje de la perla)."""
    a, c = 0.0082, 0.0068                 # Ø 16,4 mm (1,6 × 10,2), alto 13,6 mm
    NU = 24
    # estratos asimétricos (como el sensor): casquete delgado adelante, cuerpo grueso atrás; junta a 26° de latitud
    lats = [-90, -58, -28, -2, 15, 23.8, 25.1, 26.9, 28.2, 45, 66, 90]
    V, F, MI = [], [], []
    ring = []
    for li, lat in enumerate(lats):
        v = math.radians(lat)
        if abs(lat) == 90:
            V.append(pebble_pt(0, v, a, c)); ring.append([len(V) - 1] * NU); continue
        r = []
        for j in range(NU):
            x, y, z = pebble_pt(2 * math.pi * j / NU, v, a, c)
            if 25.0 < lat < 27.0:                # fondo de la junta: hundido 0,5 mm
                k = 1 - 0.0005 / math.sqrt(x * x + y * y + 1e-12)
                x, y = x * k, y * k
            V.append((x, y, z)); r.append(len(V) - 1)
        ring.append(r)
    for i in range(len(lats) - 1):
        for j in range(NU):
            jn = (j + 1) % NU
            q = [ring[i][j], ring[i][jn], ring[i + 1][jn], ring[i + 1][j]]
            q2 = list(dict.fromkeys(q))
            F.append(q2)
            mid = 0.5 * (lats[i] + lats[i + 1])
            MI.append(2 if 24.4 < mid < 27.6 else (0 if mid > 26 else 1))
    # marco: polo del parámetro = eje de la perla girado 18° alrededor de x local
    M = frame(FWD) @ Matrix.Rotation(math.radians(24), 4, 'X')
    V = [tuple(M @ Vector(p)) for p in V]
    return mk('ORB_A_guijarro', V, F, MI, mats)


def build_B(mats):
    """Dos casquetes con espesor (cara, labio, interior oscuro); ventana ecuatorial de ±2,0 mm."""
    a, c, th, w = 0.0082, 0.0070, 0.0011, 0.0020
    NU = 14
    V, F, MI = [], [], []
    obs = []
    for side in (+1, -1):
        zs_out = [c, 0.86 * c, 0.62 * c, 0.38 * c, 0.16 * c, w]          # de polo a ventana
        rows = []
        def ring_at(z, aa, cc):
            t = min(1.0, abs(z) / cc); r = aa * math.sqrt(max(0.0, 1 - t ** 2.6) ** (1 / 1.3)) if t < 1 else 0.0
            return [(r * math.cos(2 * math.pi * j / NU), r * math.sin(2 * math.pi * j / NU), side * abs(z)) for j in range(NU)]
        idx = []
        for z in zs_out:
            pts = ring_at(z, a, c)
            if z == c:
                V.append((0, 0, side * c)); idx.append([len(V) - 1] * NU)
            else:
                idx.append(list(range(len(V), len(V) + NU))); V.extend(pts)
        # labio y vuelta por adentro (más chico)
        ai, ci = a - th, c - th
        for z in (w, 0.3 * ci, 0.75 * ci):
            pts = ring_at(z, ai, ci); idx.append(list(range(len(V), len(V) + NU))); V.extend(pts)
        V.append((0, 0, side * ci)); idx.append([len(V) - 1] * NU)
        nout = len(zs_out)
        for i in range(len(idx) - 1):
            for j in range(NU):
                jn = (j + 1) % NU
                q = list(dict.fromkeys([idx[i][j], idx[i][jn], idx[i + 1][jn], idx[i + 1][j]]))
                F.append(q)
                MI.append(0 if i < nout - 1 else (2 if i == nout - 1 else 2))   # cara blanca · labio e interior oscuros
    M = frame(FWD)
    V = [tuple(M @ Vector(p)) for p in V]
    return mk('ORB_B_ventana', V, F, MI, mats)


try:
    os.makedirs(OUT, exist_ok=True)
    sc = bpy.context.scene
    mats = [bpy.data.materials['M_MV2_Grip'], bpy.data.materials['M_MV2_Band'], bpy.data.materials['M_MV2_Gap']]
    A = build_A(mats); Bo = build_B([bpy.data.materials['M_MV2_Body'], bpy.data.materials['M_MV2_Band'], bpy.data.materials['M_MV2_Gap']])
    R['tris'] = dict(A=tri_count(A), B=tri_count(Bo))
    cam = sc.camera; cd = cam.data

    def place_cam(dv, dist, target):
        dv = Vector(dv).normalized(); cam.location = target + dv * dist
        cam.rotation_euler = (-dv).to_track_quat('-Z', 'Y').to_euler()
    views = {'usuario': ((-0.38, 0.72, 0.78), 0.6, Vector((0.002, 0.0, -0.03))),
             'tres_cuartos': ((-0.62, -0.55, 0.55), 0.46, CTR),
             'detalle': ((-0.62, -0.55, 0.45), 0.2, Vector((0.006, -0.042, 0.004)))}
    for tag, obs_on in (('0_sin_orb', []), ('A_guijarro', [A]), ('B_ventana', [Bo])):
        for o in (A, Bo):
            o.hide_render = o not in obs_on
        for vn, (dv, dist, tg) in views.items():
            if tag == '0_sin_orb' and vn != 'detalle':
                continue
            place_cam(dv, dist, tg)
            sc.render.filepath = os.path.join(OUT, f'orb_{tag}_{vn}.png')
            bpy.ops.render.render(write_still=True)
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('ORB ' + json.dumps(R))
