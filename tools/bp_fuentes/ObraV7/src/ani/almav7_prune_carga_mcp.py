import json
# almav7_prune_carga_mcp.py (ANI, V7-205) - execute_tool_script. Corre DESPUES de writer_v7_mcp.py (los grafos V7 ya no llaman
# a nada de lo que se borra). Tres pasos, cada uno con su resultado:
#  1. borra las funciones y variables del laboratorio que la piel no usa (out/ani/almav7_prune.json);
#  2. carga los rasgos de voz de las 66 voces de la obra + 4 SFX (out/ani/voz_rasgos_v7.json) en el CDO de BP_AlmaV7_SC.
#     COPIA de tools/alma_lab/unreal/cargar_rasgos_mcp.py con PERILLAS = False: el CDO del duplicado ya trae los valores de
#     Beltran del laboratorio; no se pisan. Arreglos: primero vacios, despues llenos (gotcha 141);
#  3. compila y lee de vuelta.
# NO guarda: el guardado va aparte, con la ruta explicita, despues de mirar el resultado.
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/'
BPP = '/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC'
BP = {'refPath': BPP + '.BP_AlmaV7_SC'}
CDO = {'refPath': BPP + '.Default__BP_AlmaV7_SC_C'}
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def rd(f):
    ok, t = T(AS + 'read_file', {'file_path': OUT + f})
    return json.loads(t if isinstance(t, str) else t['content'])
def run():
    out = {}
    try:
        pr = rd('almav7_prune.json')
        nf = 0
        for fn in pr['del_funcs']:
            ok, _ = T(BT + 'remove_function_graph', {'blueprint': BP, 'graph_name': fn})
            nf += 1 if ok else 0
        T(BT + 'compile_blueprint', {'blueprint': BP})
        nv = 0
        for v in pr['del_vars']:
            ok, _ = T(BT + 'remove_variable', {'blueprint': BP, 'name': v})
            nv += 1 if ok else 0
        out['borradas'] = {'funciones': nf, 'variables': nv}
        ok, c = T(BT + 'compile_blueprint', {'blueprint': BP})
        out['compile_tras_borrar'] = str(c)[:600]
        r = rd('voz_rasgos_v7.json')
        snd = [{'refPath': c['asset']} for c in r['clips']]
        vals = {'featSounds': snd, 'featStart': [c['start'] for c in r['clips']],
                'featFrames': [c['frames'] for c in r['clips']], 'featData': r['data'], 'V7JumpCm': 30.0,
                'sfxInRev': None, 'sfxMove': None}   # NAR N15: entrada y viaje mudos (sin clip)
        T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({k: [] for k, v in vals.items() if isinstance(v, list)})})
        bad = []
        for k, v in vals.items():
            ok, _ = T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({k: v})})
            if not ok:
                bad.append(k)
        out['carga_fallaron'] = bad
        ok, c = T(BT + 'compile_blueprint', {'blueprint': BP})
        out['compile_final'] = str(c)[:600]
        ok, chk = T(OT + 'get_properties', {'instance': CDO, 'properties': ['featStart', 'featFrames', 'size', 'sfxInRev', 'sfxMove', 'sfxOut', 'V7JumpCm']})
        out['verif'] = str(chk)[:500]
        ok, n = T(OT + 'get_properties', {'instance': CDO, 'properties': ['featData', 'featSounds']})
        if ok:
            j = json.loads(n)
            out['featData_len'] = len(j.get('featData', []))
            out['featSounds_len'] = len(j.get('featSounds', []))
        out['esperado'] = {'featData_len': len(r['data']), 'clips': len(r['clips'])}
        ok, vs = T(BT + 'list_variables', {'blueprint': BP})
        out['n_vars'] = len(vs or [])
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:16]
    T(AS + 'write_file', {'file_path': OUT + 'almav7_prune_carga_result.json', 'content': json.dumps(out, indent=1)})
    return {k: out[k] for k in out if k not in ('verif',)}
