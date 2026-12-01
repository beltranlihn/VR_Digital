import json
# tk43 poner (ANI): con PIE corriendo, lleva el actor del ROL a (X, 0, Z) frente a la camara y manda lejos los demas de
# tk41_mapa.json, las BP de prueba y la DrawPalette. Corre < 5 s (regla 1). Plato de lado: X 120, Z 50. Contenedor: X 55, Z 80.
ROL = 'P30_0'
X = 120.0
Z = 50.0
ST = 'editor_toolset.toolsets.scene.SceneTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
MAPA = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk41_mapa.json'
def T(name, payload):
    try:
        return execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        return 'ERR ' + str(e)[:150]
def run():
    out = {}
    txt = T(AS + 'read_file', {'file_path': MAPA})
    mapa = json.loads(txt if isinstance(txt, str) else txt['content'])
    meta = mapa[ROL]
    nombres = set(mapa.values())
    acts = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []
    k = 0
    for a in acts:
        r = a['refPath'] if isinstance(a, dict) else str(a)
        if 'UEDPIE' not in r:
            continue
        n = r.split('.')[-1]
        if not ('PruebaMorph' in n or 'DrawPalette' in n or n in nombres):
            continue
        k += 1
        loc = '(X=%.1f,Y=0.0,Z=%.1f)' % (X, Z) if n == meta else '(X=55.0,Y=%d.0,Z=4000.0)' % (k * 100)
        rc = T(AT + 'get_root_component', {'actor': {'refPath': r}})
        rr = rc['refPath'] if isinstance(rc, dict) else str(rc)
        T(OT + 'set_properties', {'instance': {'refPath': rr}, 'values': json.dumps({'relativeLocation': loc})})
        if n == meta:
            out['puesto'] = n + ' ' + json.dumps(T(AT + 'get_actor_transform', {'actor': {'refPath': r}}).get('location'))
            out['bounds'] = json.dumps(T(AT + 'get_actor_bounds', {'actor': {'refPath': r}}))[:200]
    return out
