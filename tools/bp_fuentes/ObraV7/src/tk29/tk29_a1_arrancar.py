# tk29_a1_arrancar.py (INT, TK-29 A, paso 1; regla 12:53: < 60 s, sin esperar adentro). L_SoulCharger_V7 abierto, sin PIE.
# Solo pone DebugStart 62 en la instancia (sin guardar) y lo relee. El PIE se arranca DESPUES con StartPIE como llamada suelta
# (REV, 13:0x), y solo si QA no esta corriendo el humo -game.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
def run():
    out={}
    try:
        cur=execute_tool(ST+'get_current_level','{}')['returnValue']
        pie=execute_tool(EA+'IsPIERunning','{}')['returnValue']
        if 'L_SoulCharger_V7' not in str(cur) or pie is not False:
            return {'err':'no esta L_SoulCharger_V7 o hay PIE','cur':str(cur),'pie':pie}
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':INST},'values':json.dumps({'DebugStart':62})}))
        out['flags']=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':INST},'properties':['DebugStart','bPhotos','bGhostsOn']}))['returnValue']
    except BaseException as e:
        out['err']=str(e)[:300]
    return out
