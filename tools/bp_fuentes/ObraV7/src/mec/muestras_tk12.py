# TK-12 · los 6 actores de muestra de MAT en Test_V7Modelos: anotar, quitar y volver a colocar igual (MEC, 2026-11-23).
# Para execute_tool_script con Test_V7Modelos ABIERTO. NO termina con `result = run()`. NO guarda.
# MODO 'leer'    -> escribe ObraV7/out/tk12_muestras.json (clase, etiqueta, transform de mundo, padre, componentes con malla y
#                   materiales) de cada actor que use una malla de ObraV7/Modelos. No cambia nada.
# MODO 'quitar'  -> quita del nivel SOLO los actores listados en ese json (canario: antes - n == despues).
# MODO 'reponer' -> los vuelve a colocar desde el json: malla, transform, etiqueta, materiales; relee y compara.
# 🔴 Antes de 'leer', confirmar con una llamada directa el nombre de la propiedad de malla del SkeletalMeshComponent
#    (SKMESH_PROP abajo): una propiedad que no existe puede abortar el script (trampa de TK-02).
import json

MODO = 'leer'
SKMESH_PROP = 'SkeletalMeshAsset'
LVL = '/Game/SoulCharger/ObraV7/Maps/Test_V7Modelos.Test_V7Modelos:PersistentLevel.'
MOD = '/Game/SoulCharger/ObraV7/Modelos/'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/tk12_muestras.json'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.asset.AssetTools.'
ERRS = []

def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERRS.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None

def rp(x): return x['refPath'] if isinstance(x, dict) else str(x)

def gp(ref, keys):
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': keys})
    try: return json.loads(g)
    except BaseException: return g

def actores():
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    return [rp(x) for x in (a or []) if LVL in rp(x)]

def leer():
    out = []
    for act in actores():
        ok, comps = T(AC + 'get_components', {'actor': {'refPath': act}})
        info = []
        usa_v7 = False
        for c in (comps or []):
            cr = rp(c)
            cls = str(T(OT + 'get_class', {'instance': {'refPath': cr}})[1])
            d = {'comp': cr.split('.')[-1], 'clase': cls.split('.')[-1]}
            if 'SkeletalMeshComponent' in cls:
                d.update(gp(cr, [SKMESH_PROP, 'OverrideMaterials']) or {})
            elif 'StaticMeshComponent' in cls:
                d.update(gp(cr, ['StaticMesh', 'OverrideMaterials']) or {})
            else:
                continue
            if MOD in json.dumps(d): usa_v7 = True
            info.append(d)
        if not usa_v7: continue
        ok, padre = T(AC + 'get_parent_component', {'component': T(AC + 'get_root_component', {'actor': {'refPath': act}})[1]})
        out.append({'actor': act, 'clase': str(T(OT + 'get_class', {'instance': {'refPath': act}})[1]),
                    'etiqueta': T(AC + 'get_label', {'actor': {'refPath': act}})[1],
                    'xf': T(AC + 'get_actor_transform', {'actor': {'refPath': act}})[1],
                    'padre': rp(padre) if padre else None, 'comps': info})
    return out

def run():
    try:
        n0 = len(actores())
        if MODO == 'leer':
            out = leer()
            T(AT + 'write_file', {'file_path': OUT, 'content': json.dumps(out, indent=1)})
            return {'errores': ERRS[:10], 'actores_nivel': n0, 'muestras': [[o['etiqueta'], o['clase'].split('.')[-1], o['padre']] for o in out]}
        ok, s = T(AT + 'read_file', {'file_path': OUT})
        data = json.loads(s)
        if MODO == 'quitar':
            hechos = []
            for o in data:
                hechos.append([o['etiqueta'], T(SC + 'remove_from_scene', {'actor': {'refPath': o['actor']}})[0]])
            n1 = len(actores())
            return {'errores': ERRS[:10], 'canario': str(n0) + ' -> ' + str(n1), 'esperado': n0 - len(data), 'quitados': hechos}
        if MODO == 'reponer':
            rep = []
            for o in data:
                sk = [c for c in o['comps'] if 'SkeletalMeshComponent' in c['clase'] or 'StaticMeshComponent' in c['clase']][0]
                malla = sk.get(SKMESH_PROP) or sk.get('StaticMesh')
                path = malla['refPath'].split('.')[0] if isinstance(malla, dict) else str(malla).split('.')[0]
                ok, nuevo = T(SC + 'add_to_scene_from_asset', {'asset_path': path, 'name': o['etiqueta'], 'xform': o['xf']})
                nr = rp(nuevo) if nuevo else None
                if not nr:
                    rep.append([o['etiqueta'], 'NO SE COLOCO']); continue
                T(AC + 'set_actor_transform', {'actor': {'refPath': nr}, 'xform': o['xf'], 'worldspace': True})
                T(AC + 'set_label', {'actor': {'refPath': nr}, 'label': o['etiqueta']})
                ok, comps = T(AC + 'get_components', {'actor': {'refPath': nr}})
                for c in (comps or []):
                    cr = rp(c)
                    cls = str(T(OT + 'get_class', {'instance': {'refPath': cr}})[1])
                    if ('SkeletalMeshComponent' in cls or 'StaticMeshComponent' in cls) and sk.get('OverrideMaterials'):
                        T(OT + 'set_properties', {'instance': {'refPath': cr}, 'values': json.dumps({'OverrideMaterials': sk['OverrideMaterials']})})
                        despues = gp(cr, ['OverrideMaterials'])
                        rep.append([o['etiqueta'], nr.split('.')[-1], despues == {'OverrideMaterials': sk['OverrideMaterials']},
                                    T(AC + 'get_actor_transform', {'actor': {'refPath': nr}})[1] == o['xf']])
                        break
            n1 = len(actores())
            return {'errores': ERRS[:10], 'canario': str(n0) + ' -> ' + str(n1), 'esperado': n0 + len(data), 'repuestos': rep,
                    'padres_a_reponer': [[o['etiqueta'], o['padre']] for o in data if o['padre']]}
        return {'errores': ['MODO desconocido']}
    except BaseException as e:
        return {'errores': ERRS[:10] + ['run :: ' + str(e)[:300]]}
