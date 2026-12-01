import json
# tk25_muestra_mcp.py (ANI, TK-25) - execute_tool_script, SOLO LECTURA, con PIE corriendo en V7_Entering (lecturas livianas).
# Una muestra por llamada: escribe out/ani/tk25_m_<N>.json. Se llama ~10 veces seguidas desde "ENSAYO: StageIntro".
# Las rutas del mundo de PIE salen de tk25_poses.json (mismo nombre de objeto con UEDPIE_0_ en el paquete).
N = 0
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/ani/'
P = '/Game/SoulCharger/ObraV7/Maps/UEDPIE_0_V7_Entering.V7_Entering:PersistentLevel.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
def g(path, props):
    try:
        return json.loads(execute_tool(OT + 'get_properties', json.dumps({'instance': {'refPath': path}, 'properties': props}))['returnValue'])
    except BaseException as e:
        return {'err': str(e)[:120]}
def run():
    out = {'n': N}
    try:
        po = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': OUT + 'tk25_poses.json'}))['returnValue'])
        blob = po['actores']['Entering_Blob']['ref'].split('PersistentLevel.')[-1]
        out['t'] = execute_tool('EditorToolset.LogsToolset.GetLogEntries', json.dumps({'pattern': 'ENSAYO', 'category': 'LogBlueprintUserMessages'}))['returnValue'][-1][:30]
        out['piel_body'] = g(P + 'BP_AlmaV7_SC_C_0.Body', ['RelativeLocation', 'RelativeScale3D'])
        out['piel'] = g(P + 'BP_AlmaV7_SC_C_0', ['Scale', 'Presence', 'DrvA', 'Pos'])
        out['driver'] = g(P + 'BP_Alma_SC_C_0', ['AppearT', 'bTraveling', 'TravelT'])
        try:
            out['blob_xf'] = execute_tool('editor_toolset.toolsets.actor.ActorTools.get_actor_transform', json.dumps({'actor': {'refPath': P + blob}}))['returnValue']
        except BaseException as e:
            out['blob_xf'] = {'err': str(e)[:120]}
        out['blob'] = g(P + blob, ['EnvT', 'bHidden'])
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    execute_tool(AS + 'write_file', json.dumps({'file_path': OUT + 'tk25_m_%02d.json' % N, 'content': json.dumps(out)}))
    return out
