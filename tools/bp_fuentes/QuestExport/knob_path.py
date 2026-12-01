# knob_path.py — recorrido de la perilla del tamaño sobre la paleta exportada (para piezas.json).
# Uso: blender --background <PaletteTerrazas4_Quest.blend> --python knob_path.py -- <piezas.json>
# La altura de cada punto = la superficie del plato a los costados del canal (la perilla apoya arriba, no en el fondo).
import bpy, sys, json, math
from mathutils import Vector

path = sys.argv[sys.argv.index('--') + 1]
info = json.load(open(path, encoding='utf-8'))
ch = info['canal_del_tamano']
cx, cy = ch['centro_m']; r = ch['radio_m']; a = ch['medio_arco_rad']
plate = bpy.data.objects['SM_PaletteTerr4_Plate_SC']
dg = bpy.context.evaluated_depsgraph_get()
pe = plate.evaluated_get(dg)
w0, w1 = 0.0035, 0.0105
out = []
for i in range(21):
    s = i / 20.0
    phi = -a + 2 * a * s
    x, y = cx + r * math.sin(phi), cy - r * math.cos(phi)
    rad = Vector((math.sin(phi), -math.cos(phi), 0.0))
    w = w0 + (w1 - w0) * s + 0.004
    zs = []
    for sgn in (-1, 1):
        p = Vector((x, y, 0.0)) + rad * (sgn * w)
        hit, loc, nor, idx = pe.ray_cast(Vector((p.x, p.y, 0.2)), Vector((0, 0, -1)))
        if hit:
            zs.append(loc.z)
    z = sum(zs) / len(zs) if zs else None
    out.append(dict(s=round(s, 3), pos_m=[round(x, 5), round(y, 5), round(z, 5) if z is not None else None]))
info['perilla_recorrido'] = out
info['perilla_nota'] = 'centro de la perilla para cada valor s (0 fino, 1 grueso); giro igual que en reposo (6,9 grados en X)'
json.dump(info, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('KNOB ' + json.dumps(out[::5]))
