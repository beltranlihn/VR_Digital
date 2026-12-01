# compare_cm.py — prueba de la reexportación en cm: para cada FBX, importa el ORIGINAL (ParaImportar) y el NUEVO
# (ObraV7/import_cm) en un Blender limpio, por separado, y compara: objetos, vértices, UV, materiales, formas, huesos,
# tomas (nombre y rango) y la posición en el mundo de cada vértice evaluado en 4 cuadros de cada toma.
#   blender -b --factory-startup -P compare_cm.py -- <dir ParaImportar> <dir import_cm> <salida.json>
import bpy, sys, os, glob, json, traceback
import numpy as np

argv = sys.argv[sys.argv.index('--') + 1:]
ORIG, NEW, OUTJ = argv[0], argv[1], argv[2]


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 60
    bpy.ops.import_scene.fbx(filepath=path)
    bpy.context.view_layer.update()
    meshes = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name)
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    info = dict(
        mallas={o.name: dict(v=len(o.data.vertices), uv=[u.name for u in o.data.uv_layers],
                             mats=[m.name.split('.')[0] for m in o.data.materials if m],
                             formas=len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0) for o in meshes},
        huesos=sorted(b.name for a in arms for b in a.data.bones),
        escala_raiz={o.name: [round(x, 5) for x in o.scale] for o in bpy.data.objects if o.parent is None},
    )
    takes = {}
    for a in bpy.data.actions:
        t = a.name.split('|')[-1]
        takes.setdefault(t, [int(round(x)) for x in a.frame_range])
    info['tomas'] = takes

    def world_coords():
        dg = bpy.context.evaluated_depsgraph_get()
        out = []
        for o in meshes:
            ev = o.evaluated_get(dg); me = ev.to_mesh()
            co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co)
            co = co.reshape(-1, 3)
            M = np.array(o.matrix_world)
            out.append(co @ M[:3, :3].T + M[:3, 3])
            ev.to_mesh_clear()
        return np.concatenate(out) if out else np.zeros((0, 3))

    poses = {'reposo': world_coords()}
    for t, (f0, f1) in takes.items():
        for a in bpy.data.actions:
            if a.name.split('|')[-1] != t:
                continue
            kn = a.name.split('|')[0]
            idbs = [x for x in arms if x.name == kn] or [o.data.shape_keys for o in meshes if o.data.shape_keys and o.data.shape_keys.name == kn]
            for idb in idbs:
                idb.animation_data_create(); idb.animation_data.action = a
                sl = list(getattr(a, 'slots', []))
                if sl:
                    try:
                        idb.animation_data.action_slot = sl[0]
                    except BaseException:
                        pass
        for f in sorted({f0, f0 + (f1 - f0) // 4, (f0 + f1) // 2, f1}):
            bpy.context.scene.frame_set(f)
            poses[f'{t}@{f}'] = world_coords()
        for x in arms + [o.data.shape_keys for o in meshes if o.data.shape_keys]:
            if x.animation_data:
                x.animation_data.action = None
    bpy.context.scene.frame_set(0)
    return info, poses


R = {}
try:
    for q in sorted(glob.glob(os.path.join(NEW, '*', '*.fbx'))):
        rel = os.path.relpath(q, NEW)
        p = os.path.join(ORIG, rel)
        r = {}
        try:
            if not os.path.exists(p):
                raise RuntimeError('falta el original')
            io, po = load(p)
            inw, pn = load(q)
            r['mallas_iguales'] = io['mallas'] == inw['mallas']
            if not r['mallas_iguales']:
                r['mallas_orig'] = io['mallas']; r['mallas_nuevo'] = inw['mallas']
            r['huesos_iguales'] = io['huesos'] == inw['huesos']
            r['n_huesos'] = len(inw['huesos'])
            # el nuevo puede traer MENOS tomas (sin las ajenas que el original arrastraba), nunca otras ni con otro rango
            r['tomas_iguales'] = all(io['tomas'].get(t) == v for t, v in inw['tomas'].items()) and len(inw['tomas']) > 0 or io['tomas'] == inw['tomas']
            r['tomas_quitadas'] = sorted(set(io['tomas']) - set(inw['tomas']))
            r['tomas'] = inw['tomas']
            if not r['tomas_iguales']:
                r['tomas_orig'] = io['tomas']
            r['escala_raiz_nuevo'] = inw['escala_raiz']
            diffs = {}
            for k in pn:
                if k in po and po[k].shape == pn[k].shape:
                    diffs[k] = float(np.max(np.linalg.norm(po[k] - pn[k], axis=1))) * 1000 if len(po[k]) else 0.0
                else:
                    diffs[k] = None
            r['dif_max_mm'] = round(max(v for v in diffs.values() if v is not None), 4) if diffs else None
            r['poses_comparadas'] = len([v for v in diffs.values() if v is not None])
            r['poses_sin_par'] = [k for k, v in diffs.items() if v is None]
            c = pn['reposo']
            r['caja_cm'] = [round(float(x) * 100, 2) for x in (c.max(0) - c.min(0))] if len(c) else None
            r['ok'] = bool(r['mallas_iguales'] and r['huesos_iguales'] and r['tomas_iguales'] and not r['poses_sin_par']
                           and r['dif_max_mm'] is not None and r['dif_max_mm'] < 0.05)
        except BaseException:
            r['error'] = traceback.format_exc()[-600:]
            r['ok'] = False
        R[rel] = r
except BaseException:
    R['__error__'] = traceback.format_exc()
R['__resumen__'] = dict(total=len([k for k in R if not k.startswith('__')]), ok=len([k for k, v in R.items() if isinstance(v, dict) and v.get('ok')]))
with open(OUTJ, 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('CMP_REPORT ' + json.dumps(R['__resumen__']))
