# tk34_duplicar.py (INT, TK-34 P1): copia La corriente (Test_Mind_Drift) a /Game/SoulCharger/ObraV7/Maps/V7_LovingDrift.
# Sin PIE, < 60 s, con Test_QuestCtrl abierto (no se duplica un nivel abierto). La V7_Loving vieja NO se toca: queda de
# respaldo. BASE = La corriente (Beltran 14:45).
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
BASE='/Game/SoulCharger/Mechanics/Mind/Maps/Test_Mind_Drift'
NUEVA='/Game/SoulCharger/ObraV7/Maps/V7_LovingDrift'
def _run():
    out={'base':BASE,'nueva':NUEVA}
    try:
        cur=execute_tool(SC+'get_current_level','{}')['returnValue']
        pie=execute_tool(EA+'IsPIERunning','{}')['returnValue']
        if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE','cur':str(cur)}
        if not execute_tool(AS+'exists',json.dumps({'path':BASE}))['returnValue']: return {'err':'no existe la base'}
        if execute_tool(AS+'exists',json.dumps({'path':NUEVA}))['returnValue']: return {'err':'ya existe la nueva: no se pisa'}
        execute_tool(AS+'duplicate',json.dumps({'path':BASE,'new_path':NUEVA}))
        out['existe']=execute_tool(AS+'exists',json.dumps({'path':NUEVA}))['returnValue']
        if out['existe']:
            out['saved']=execute_tool(AS+'save_assets',json.dumps({'asset_paths':[NUEVA]}))['returnValue']
    except BaseException as e:
        out['err']=str(e)[:300]
    return out

def run():
    # Regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples (lo anidado va como texto JSON).
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    if not isinstance(r,dict): r={'r':str(r)}
    o={}
    for k,v in r.items():
        o[str(k)]=v if isinstance(v,(str,int,float,bool)) else ('' if v is None else json.dumps(v,default=str)[:3000])
    return o
