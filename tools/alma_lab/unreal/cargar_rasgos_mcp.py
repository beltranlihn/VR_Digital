import json
# cargar_rasgos_mcp.py (2026-11-21) - script de ProgrammaticToolset.execute_tool_script (lo corre Claude por el MCP; pegar entero).
# Mete en el CDO de BP_AlmaLab_SC:
#   - los rasgos de voz de precalc_voz.py (voz_rasgos.json): featSounds / featStart / featFrames / featData;
#   - si PERILLAS es True, ademas los valores del preset de Beltran (almalab_defaults.json, de build_almalab.py defaults).
# Arreglos: primero vacios, despues llenos (un set_properties que cambia tamano y valores a la vez falla, gotcha 141).
# Las instancias colocadas que ya tengan un override de estos arreglos NO cambian: los feat* no son instance-editable.
SAL = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/AlmaLab/'
CDO = {'refPath': '/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLab_SC.Default__BP_AlmaLab_SC_C'}
BP = {'refPath': '/Game/SoulCharger/AlmaLab/Blueprints/BP_AlmaLab_SC.BP_AlmaLab_SC'}
PERILLAS = True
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
    ok, t = T(AS + 'read_file', {'file_path': SAL + f})
    return json.loads(t if isinstance(t, str) else t['content'])
def run():
    out = {}
    try:
        r = rd('voz_rasgos.json')
        snd = [{'refPath': c['asset']} for c in r['clips']]
        vals = {'featSounds': snd, 'featStart': [c['start'] for c in r['clips']],
                'featFrames': [c['frames'] for c in r['clips']], 'featData': r['data']}
        if PERILLAS:
            vals.update(rd('almalab_defaults.json'))
        arrs = [k for k, v in vals.items() if isinstance(v, list)]
        T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({k: [] for k in arrs})})
        bad = []
        for k, v in vals.items():
            ok, _ = T(OT + 'set_properties', {'instance': CDO, 'values': json.dumps({k: v})})
            if not ok:
                bad.append(k)
        out['escritos'] = len(vals) - len(bad)
        out['fallaron'] = bad
        T(BT + 'compile_blueprint', {'blueprint': BP})
        ok, chk = T(OT + 'get_properties', {'instance': CDO, 'properties': ['featStart', 'featFrames', 'size', 'points', 'cLight', 'vo']})
        out['verif'] = str(chk)[:700]
        ok, n = T(OT + 'get_properties', {'instance': CDO, 'properties': ['featData']})
        out['featData_len'] = len(json.loads(n)['featData']) if ok else -1
        out['clips'] = [c['id'] for c in r['clips']]
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = LOG[:12]
    return out
