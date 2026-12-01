# tk54d_mind_foveacion.py (INT, TK-54d). Test_V7Mind ABIERTO y limpio, sin PIE, < 60 s, un asset, return plano, idempotente.
# En la instancia BP_NitidezXR_SC_C_0 de Test_V7Mind: FoveacionOff = false. Con false, NxAplicar NO manda ningun comando de
# foveacion: queda la del perfil del Quest 3 (con ella Mind iba a 72; con la foveacion apagada, 64-65). ResolucionPct sigue en 125.
# Relee y guarda solo Test_V7Mind. La galeria (Test_V7Objetos) no se toca.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
LV='/Game/SoulCharger/ObraV7/Maps/Test_V7Mind'
A=LV+'.Test_V7Mind:PersistentLevel.BP_NitidezXR_SC_C_0'
def run():
    o={}
    try:
        cur=str(execute_tool(ST+'get_current_level','{}')['returnValue']).split('.')[0]
        if cur!=LV: return {'err':'abrir Test_V7Mind','cur':cur}
        if execute_tool(EA+'IsPIERunning','{}')['returnValue'] is not False: return {'err':'PIE'}
        if execute_tool(AS+'is_dirty',json.dumps({'asset_path':LV}))['returnValue']: return {'err':'Test_V7Mind sucio: no se toca'}
        o['antes']=str(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':A},'properties':['ResolucionPct','FoveacionOff']}))['returnValue'])
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':A},'values':json.dumps({'FoveacionOff':False})}))
        o['despues']=str(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':A},'properties':['ResolucionPct','FoveacionOff']}))['returnValue'])
        o['saved']=str(execute_tool(AS+'save_assets',json.dumps({'asset_paths':[LV]}))['returnValue'])
        o['dirty']=str(execute_tool(AS+'is_dirty',json.dumps({'asset_path':LV}))['returnValue'])
    except BaseException as e:
        o['err']=str(e)[:300]
    return o
