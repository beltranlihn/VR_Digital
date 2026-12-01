import json, math
# place_lomas.py - coloca el director y las 10 lomas de lomas.json en Test_EntornoLomas (o actualiza las que existen, por etiqueta).
# Script de execute_tool_script: try/except BaseException + canario + resultado a out/place.json. No borra nada.
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def actors():
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    return a or []
def lc(v):
    return {'r': v[0], 'g': v[1], 'b': v[2], 'a': v[3]}
def by_label():
    m = {}
    for a in actors():
        ok, lab = T(AT + 'get_label', {'actor': a})
        if lab:
            m[lab] = a
    return m
def spawn(asset, label):
    ok, a = T(SC + 'add_to_scene_from_asset', {'asset_path': asset, 'name': label, 'xform': {'location': {'x': 0, 'y': 0, 'z': 0}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}})
    if a:
        T(AT + 'set_label', {'actor': a, 'label': label})
    return a
def put(a, loc, yaw, sc):
    ok, r = T(AT + 'get_root_component', {'actor': a})
    if r:
        # una propiedad por llamada: con las tres juntas solo se aplica la primera (2026-11-21)
        T(OT + 'set_properties', {'instance': r, 'values': json.dumps({'RelativeScale3D': '(X=%f,Y=%f,Z=%f)' % sc})})
        T(OT + 'set_properties', {'instance': r, 'values': json.dumps({'RelativeRotation': '(Pitch=0.000000,Yaw=%f,Roll=0.000000)' % yaw})})
        T(OT + 'set_properties', {'instance': r, 'values': json.dumps({'RelativeLocation': '(X=%f,Y=%f,Z=%f)' % loc})})
def run():
    out = {}
    try:
        out['c0'] = len(actors())
        d = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': DIR + 'lomas.json'}))['returnValue'])
        have = by_label()
        if 'EntornoLomas' not in have:
            have['EntornoLomas'] = spawn('/Game/SoulCharger/EntornoLomas/Blueprints/BP_EntornoLomas_SC', 'EntornoLomas')
        done = []
        for L in d['lomas']:
            lab = 'Loma_' + L['name']
            a = have.get(lab) or spawn('/Game/SoulCharger/EntornoLomas/Blueprints/BP_Loma_SC', lab)
            if not a:
                continue
            vals = {'Family': L['fam'], 'Lod': L['lod'], 'Height': L['H'] * 100.0, 'Seed': L['Seed'], 'Apex0': lc(L['Apex0']),
                    'Shape': lc(L['Shape']), 'Rim': lc(L['Rim']), 'UndA': lc(L['UndA']), 'UndB': lc(L['UndB']), 'UndT': lc(L['UndT']),
                    'bStatic': L['UndT'][3] == 0, 'UVMul': L['UVMul'], 'Tone': L['Tone'], 'bMirror': True}
            T(OT + 'set_properties', {'instance': a, 'values': json.dumps(vals)})
            put(a, (L['c'][0] * 100.0, L['c'][1] * 100.0, 0.0), float(L['yaw']), (L['s'][0], L['s'][1], 1.0))
            done.append(lab)
        out['done'] = done
        out['c1'] = len(actors())
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:15]
    try:
        execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + 'out/place.json', 'content': json.dumps(out)}))
    except BaseException:
        pass
    return out
