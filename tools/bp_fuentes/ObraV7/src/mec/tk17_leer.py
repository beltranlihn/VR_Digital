# TK-17a paso 0 · SOLO LECTURA (R-CS, R17-a/c): grafos vivos y arbol de componentes de BP_SoulHUD3D_SC y BP_ChargeFx_SC.
# Con Test_QuestCtrl abierto y sin PIE. NO termina con `result = run()`. No escribe ningun asset (los BPs quedan sucios solo
# por leerlos: no se guardan). Todo a ObraV7/out/tk17_*.txt; al MCP vuelve un resumen.
import json
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
HUD = '/Game/SoulCharger/Shared/HUD/Blueprints/BP_SoulHUD3D_SC.BP_SoulHUD3D_SC'
HUDP = '/Game/SoulCharger/Shared/HUD/Blueprints/BP_SoulHUD_SC.BP_SoulHUD_SC'
FX = '/Game/SoulCharger/Obra/Blueprints/BP_ChargeFx_SC.BP_ChargeFx_SC'
LEER = [(HUD, ['UserConstructionScript', 'EventGraph', 'ApplyHudCurve', 'ApplyHudMats', 'ApplyHudScale', 'ApplyHudOpacity', 'SyncEntrance', 'HideOldHud']),
        (HUDP, ['UserConstructionScript', 'EventGraph', 'AttachHead']),
        (FX, ['UserConstructionScript', 'EventGraph', 'FinalLook', 'NormalLook', 'TopSorts', 'BeginCharge', 'StepCharge', 'StepBig', 'EndCharge', 'ResetRings', 'HideAll'])]
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def run():
  try:
    ok, cur = T(SC + 'get_current_level', {})
    ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE'}
    res = {}
    for bp, graphs in LEER:
        nb = bp.split('.')[-1]
        ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': bp}})
        existentes = json.dumps(gl)
        txt = []
        for gname in graphs:
            if (':' + gname + '"') not in existentes:
                txt.append(';; ===== ' + gname + ' (NO EXISTE en este BP)'); continue
            ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + gname}})
            txt.append(';; ===== ' + gname + '\n' + str(d))
        ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': bp}})
        comps = []
        ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
        for c in (cs or []):
            ok, par = T(AC + 'get_parent_component', {'component': {'refPath': rp(c)}})
            comps.append([rp(c).split('.')[-1], rp(par).split('.')[-1] if par else None])
        T(AS + 'write_file', {'file_path': O + 'tk17_' + nb + '.dsl.txt', 'content': '\n\n'.join(txt) + '\n\n;; COMPONENTES (nombre, padre):\n' + json.dumps(comps)})
        res[nb] = {'grafos': len(graphs), 'componentes': len(comps)}
    res['log'] = LOG[:8]
    return res
  except BaseException as e:
    return {'fatal': str(e)[:300], 'log': LOG[:5]}
