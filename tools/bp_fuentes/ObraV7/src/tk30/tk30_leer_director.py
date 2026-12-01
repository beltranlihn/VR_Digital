# tk30_leer_director.py (INT, TK-30 P0): SOLO LECTURA, sin PIE, < 60 s, L_SoulCharger_V7 abierto. Las rutas y posiciones de
# celda del director V7 en la INSTANCIA y en el CDO (TK-01: la copia guarda las rutas en la instancia): LevelPaths, LevelNames,
# StartLoc, StartYaw. Escribe out/tk30_director.json (es tambien la vuelta atras de P2).
import json
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
EA='EditorToolset.EditorAppToolset.'
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
CDO='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.Default__BP_ObraV7_SC_C'
PROPS=['LevelPaths','LevelNames','StartLoc','StartYaw']
def _run():
    out={}
    try:
        if execute_tool(EA+'IsPIERunning','{}')['returnValue'] is not False: return {'err':'hay PIE'}
        for nom,ref in [('inst',INST),('cdo',CDO)]:
            d={}
            for p in PROPS:
                try:
                    r=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':ref},'properties':[p]}))['returnValue']
                    r=json.loads(r) if isinstance(r,str) else r
                    d[p]=r[p] if isinstance(r,dict) and p in r else r
                except BaseException as e:
                    d[p]='ERR '+str(e)[:120]
            out[nom]=d
        execute_tool(AS+'write_file',json.dumps({'file_path':O+'tk30_director.json','content':json.dumps(out,indent=0)}))
    except BaseException as e:
        out['err']=str(e)[:300]
    return {k:(json.dumps(v)[:600] if not isinstance(v,str) else v) for k,v in out.items()}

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
