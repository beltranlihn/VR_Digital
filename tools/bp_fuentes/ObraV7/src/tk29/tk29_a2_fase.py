# tk29_a2_fase.py (INT, TK-29 A, paso 2 de 4): UNA lectura de Phase/PT del director en PIE. Se llama de afuera las veces que
# haga falta (cada llamada < 1 s) hasta Phase 12 con PT >= 6. No espera adentro.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
D='/Game/SoulCharger/ObraV7/UEDPIE_0_L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
def run():
    try:
        p=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':D},'properties':['Phase','PT','TourT']}))['returnValue']
        p=json.loads(p) if isinstance(p,str) else (p or {})
        listo='Phase' in p and p['Phase']==12 and p['PT']>=6.0
        return {'p':p,'listo':listo}
    except BaseException as e:
        return {'err':str(e)[:200],'listo':False}
