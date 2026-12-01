import json
# tk38_objetos_mcp.py (ANI, TK-38) - execute_tool_script (< 60 s, sin PIE), con Test_QuestCtrl abierto (estructura de BP nuevos).
# Crea UN objeto armable por corrida (IDX = 0 mando R, 1 mando L, 2 sensor, 3 paleta) desde out/ani/tk38_objetos_spec.json:
# BP Actor + componentes en el CDO (cada propiedad en su propia llamada, releida) + BPC_ArmadoV7_SC en modo directo. Compila y
# GUARDA solo ese BP nuevo (no toca ningun asset existente). Antes, en el mismo turno: ArmarDesdeCero en el componente
# (writer_v7_mcp.py con out/ani/armadov7_dsl_tk38.json + bp_builder_v7_mcp.py con out/ani/armadov7_spec.json).
IDX = 0
SPEC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk38_objetos_spec.json'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/tk38_obj_'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else x
def setp(ref, k, v):
    if isinstance(v, str) and v.startswith('/'):
        v = {'refPath': v}
    if isinstance(v, list):
        v = [{'refPath': x} if isinstance(x, str) and x.startswith('/') else x for x in v]
    T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({k: v})})
def run():
    out = {}
    try:
        ok, txt = T(AS + 'read_file', {'file_path': SPEC})
        sp = json.loads(txt if isinstance(txt, str) else txt['content'])
        o = sp['objetos'][IDX]
        path = o['bp']; nm = path.split('/')[-1]; folder = path[:-(len(nm) + 1)]
        BPo = {'refPath': path + '.' + nm}
        out['bp'] = path
        ok, ex = T(AS + 'exists', {'path': path})
        if ex:
            return {'corte': 'ya existe ' + path}
        T(BT + 'create', {'folder_path': folder, 'asset_name': nm, 'asset_type': {'refPath': '/Script/Engine.Actor'}})
        ok, cdo = T(BT + 'get_default_object', {'blueprint': BPo})
        out['comps'] = {}
        for c in o['comps']:
            ok, ref = T(AT + 'add_component', {'owner': cdo, 'component_type': {'refPath': c['clase']}, 'name': c['nombre']})
            ref = rp(ref)
            for k, v in c['props'].items():
                setp(ref, k, v)
            setp(ref, 'componentTags', c['tags'])
            if c.get('loc'):
                x, y, z = c['loc']
                setp(ref, 'RelativeLocation', {'x': x, 'y': y, 'z': z})
            ok, rb = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': list(c['props'].keys()) + ['componentTags', 'RelativeLocation']})
            out['comps'][c['nombre']] = rb
        ok, aref = T(AT + 'add_component', {'owner': cdo, 'component_type': {'refPath': sp['componente']}, 'name': 'Armado'})
        aref = rp(aref)
        vals = dict(sp['comun']); vals.update(o['armado'])
        for k, v in vals.items():
            setp(aref, k, v)
        ok, ra = T(OT + 'get_properties', {'instance': {'refPath': aref}, 'properties': list(vals.keys())})
        out['armado'] = ra
        ok, c = T(BT + 'compile_blueprint', {'blueprint': BPo})
        ok, s = T(AS + 'save_assets', {'asset_paths': [path]})
        out['guardado'] = s
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:12]
    T(AS + 'write_file', {'file_path': OUT + str(IDX) + '.json', 'content': json.dumps(out, indent=1)})
    return {'bp': out.get('bp'), 'guardado': out.get('guardado'), 'fatal': out.get('fatal'), 'log': LOG[:4]}
