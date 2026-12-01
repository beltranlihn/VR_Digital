# reponer_hija.py (MEC, TK-17b y TK-16 variante A) · reponer un actor colocado por una HIJA de su clase, con sus valores.
# Generalizacion de src/tk01/reponer_director.py + props_dump.py (INT, probados en TK-01). NO termina con `result = run()`.
# Con el nivel de OLD abierto. NO quita el viejo ni guarda: eso va aparte, despues de leer quien lo referencia (R16-d, R17-d).
# FASE 'volcar' : lee TODAS las propiedades del viejo (actor + COMPS) -> out/<TAG>_viejo.json. No escribe.
# FASE 'poner'  : coloca la hija con el transform, tags y etiqueta del viejo, vuelca sus propiedades, copia las que difieren
#                 (salvo EXCLUIR y las que apuntan a componentes/actores propios), relee y compara -> out/<TAG>_poner.json.
import json
FASE = 'volcar'
TAG = 'tk17_hud'
LV = '/Game/SoulCharger/ObraV7/L_SoulCharger_V7'
P = LV + '.L_SoulCharger_V7:PersistentLevel.'
OLD = P + 'BP_SoulHUD3D_SC_C_0'
HIJA = '/Game/SoulCharger/ObraV7/Blueprints/BP_SoulHUD3DV7_SC'
NOMBRE = 'BP_SoulHUD3DV7_SC_C_0'
COMPS = ['Hud']                     # componentes cuyos overrides de instancia se copian (mismo nombre en la hija)
EXCLUIR = ['RootComponent', 'ActorLabel', 'Tags', 'InstanceComponents', 'BlueprintCreatedComponents', 'Owner',
           'Instigator', 'AttachParent', 'AttachSocketName', 'Children', 'ChildActor', 'ChildActorTemplate',
           'actorGuid', 'ActorGuid', 'actorInstanceGuid', 'ActorInstanceGuid', 'contentBundleGuid']   # nunca copiar GUIDs (TK-20)
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
ERR = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def names(sch):
    if isinstance(sch, str):
        try: sch = json.loads(sch)
        except BaseException: return []
    if isinstance(sch, dict):
        if 'properties' in sch and isinstance(sch['properties'], dict): return list(sch['properties'].keys())
        return list(sch.keys())
    if isinstance(sch, list): return [str(x['name']) if isinstance(x, dict) and 'name' in x else str(x) for x in sch]
    return []
def volcar(ref):
    ok, sch = T(OT + 'list_properties', {'instance': {'refPath': ref}})
    vals = {}
    for n in names(sch):
        if n in EXCLUIR: continue
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': [n]})
        if ok:
            try: vals[n] = json.loads(v)[n] if isinstance(v, str) else v
            except BaseException: vals[n] = v
    return vals
def todo(actor):
    d = {'actor': volcar(actor)}
    for c in COMPS: d[c] = volcar(actor + '.' + c)
    return d
def propio(v, actor):
    s = json.dumps(v)
    return (actor.split('.')[-1] + '.') in s or (actor.split('.')[-1] + '"') in s
def run():
    try:
        ok, cur = T(SC + 'get_current_level', {})
        if LV not in rp(cur): return {'err': 'nivel actual ' + rp(cur)}
        if FASE == 'volcar':
            d = todo(OLD)
            ok, tags = T(AT + 'get_tags', {'actor': {'refPath': OLD}})
            ok, lab = T(AT + 'get_label', {'actor': {'refPath': OLD}})
            ok, xf = T(AT + 'get_actor_transform', {'actor': {'refPath': OLD}})
            d['_tags'] = tags; d['_label'] = lab; d['_xf'] = xf
            T(AS + 'write_file', {'file_path': O + TAG + '_viejo.json', 'content': json.dumps(d, indent=0)})
            return {'fase': FASE, 'n_actor': len(d['actor']), 'comps': {c: len(d[c]) for c in COMPS}, 'err': ERR[:4]}
        ok, s = T(AS + 'read_file', {'file_path': O + TAG + '_viejo.json'})
        viejo = json.loads(s)
        ok, new = T(SC + 'add_to_scene_from_asset', {'asset_path': HIJA, 'name': NOMBRE, 'xform': viejo['_xf']})
        NEW = rp(new[0] if isinstance(new, list) else new)
        if not ok: return {'err': 'no se coloco', 'log': ERR[:4]}
        T(AT + 'set_actor_transform', {'actor': {'refPath': NEW}, 'xform': viejo['_xf'], 'worldspace': True})
        for t in (viejo['_tags'] or []): T(AT + 'add_tag', {'actor': {'refPath': NEW}, 'tag': str(t)})
        if viejo['_label']: T(AT + 'set_label', {'actor': {'refPath': NEW}, 'label': str(viejo['_label'])})
        nuevo = todo(NEW)
        rep = {'new': NEW, 'copiadas': {}, 'fallas': [], 'distintas_despues': {}, 'saltadas_propias': []}
        for parte in ['actor'] + COMPS:
            ref = NEW if parte == 'actor' else NEW + '.' + parte
            for k, v in viejo[parte].items():
                if k not in nuevo[parte] or json.dumps(nuevo[parte][k], sort_keys=True) == json.dumps(v, sort_keys=True): continue
                if propio(v, OLD): rep['saltadas_propias'].append(parte + '.' + k); continue
                ok, _ = T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({k: v})})
                if ok: rep['copiadas'][parte + '.' + k] = v
                else: rep['fallas'].append(parte + '.' + k)
        despues = todo(NEW)
        for parte in ['actor'] + COMPS:
            for k in viejo[parte]:
                if k in despues[parte] and json.dumps(despues[parte][k], sort_keys=True) != json.dumps(viejo[parte][k], sort_keys=True) \
                        and not propio(viejo[parte][k], OLD):
                    rep['distintas_despues'][parte + '.' + k] = [viejo[parte][k], despues[parte][k]]
        T(AS + 'write_file', {'file_path': O + TAG + '_poner.json', 'content': json.dumps(rep, indent=0, default=str)})
        return {'fase': FASE, 'new': NEW, 'n_copiadas': len(rep['copiadas']), 'fallas': rep['fallas'][:8],
                'distintas_despues': list(rep['distintas_despues'].keys())[:12], 'saltadas_propias': rep['saltadas_propias'][:8], 'err': ERR[:4]}
    except BaseException as e:
        return {'fatal': str(e)[:300], 'err': ERR[:3]}
