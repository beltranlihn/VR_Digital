# tk29_a4_cerrar.py (INT, TK-29 A, ultimo paso): con el PIE YA detenido (StopPIE como llamada suelta), devuelve las banderas del director a -1/false/true y las
# relee. Se corre SIEMPRE al final (tambien si a2/a3 fallan). No guarda.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
EA='EditorToolset.EditorAppToolset.'
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
def run():
    out={}
    try:
        if execute_tool(EA+'IsPIERunning','{}')['returnValue'] is not False:
            return {'err':'el PIE sigue corriendo: StopPIE suelto primero'}
    except BaseException as e:
        return {'err':str(e)[:150]}
    try:
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':INST},'values':json.dumps({'DebugStart':-1,'bPhotos':False,'bGhostsOn':True})}))
        out['vuelta']=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':INST},'properties':['DebugStart','bPhotos','bGhostsOn']}))['returnValue']
        out['pie']=execute_tool(EA+'IsPIERunning','{}')['returnValue']
    except BaseException as e:
        out['err']=str(e)[:200]
    return out
