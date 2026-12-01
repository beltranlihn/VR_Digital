# tk70a_resolucion.py (INT, TK-70a). Test_V7Objetos abierto (no PIE): BP_NitidezXR_SC (instancia) ResolucionPct 150 -> 120,
# relee, cuenta actores y guarda SOLO ese nivel. Idempotente. Return plano.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
EA='EditorToolset.EditorAppToolset.'
LV='/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos'
def run():
    try:
        cur=execute_tool(SC+'get_current_level',json.dumps({}))['returnValue']
        if 'Test_V7Objetos' not in str(cur) or execute_tool(EA+'IsPIERunning',json.dumps({}))['returnValue']:
            return {'err':'no Test_V7Objetos o PIE','cur':str(cur)}
        a=execute_tool(SC+'find_actors',json.dumps({'name':'','tag':'','collision_channels':[]}))['returnValue']
        nx=[x['refPath'] for x in a if 'NitidezXR' in x['refPath']]
        if len(nx)!=1: return {'err':'NitidezXR != 1','n':len(nx)}
        antes=str(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':nx[0]},'properties':['ResolucionPct','FoveacionOff']}))['returnValue'])
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':nx[0]},'values':json.dumps({'ResolucionPct':120.0})}))
        despues=str(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':nx[0]},'properties':['ResolucionPct','FoveacionOff']}))['returnValue'])
        sv=execute_tool(AS+'save_assets',json.dumps({'asset_paths':[LV]}))['returnValue']
        d=execute_tool(AS+'is_dirty',json.dumps({'asset_path':LV}))['returnValue']
        return {'n':len(a),'antes':antes,'despues':despues,'saved':sv,'dirty':d}
    except BaseException as e:
        return {'fatal':str(e)[:300]}
