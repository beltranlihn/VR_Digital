# tk30_duplicar.py (INT, TK-30 P1): copia la celda base del hang a /Game/SoulCharger/ObraV7/Maps/V7_AttractingHang.
# Sin PIE, < 60 s, con Test_QuestCtrl abierto (no se duplica un nivel abierto). La V7_Attracting vieja NO se toca: queda de
# respaldo. BASE la decide P0 (V6_Attracting si sus TP sc3_* y sc3_melody estan y su AW es el de V4; si no, V4).
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
BASE='/Game/SoulCharger/ObraV6/Maps/V6_Attracting'
NUEVA='/Game/SoulCharger/ObraV7/Maps/V7_AttractingHang'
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
