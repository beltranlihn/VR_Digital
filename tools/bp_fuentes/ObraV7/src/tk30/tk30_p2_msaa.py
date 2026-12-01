# tk30_p2_msaa.py (INT, TK-30 P2, condicion C30-3 de REV). V7_AttractingHang abierto, sin PIE, < 60 s.
# En la COPIA: MsaaStage de la instancia de BP_AttractWorld_SC = 0 (AwBoot ya no baja el MSAA al arrancar la obra) y tag
# 'attract_valle' en el BP_BreathValley_SC de ESTA celda (lo usa la hija BP_AttractWorldV7_SC para elegir su valle, C30-2).
# Anota lo anterior en out/tk30_p2_msaa.json (va al acta y a DECISIONES), relee y guarda la celda con ruta explicita.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
CELDA='/Game/SoulCharger/ObraV7/Maps/V7_AttractingHang'
TAG='attract_valle'
def js(v):
    if isinstance(v,str):
        try: return json.loads(v)
        except BaseException: return {}
    return v if isinstance(v,dict) else {}
def _run():
    out={}
    try:
        cur=str(execute_tool(ST+'get_current_level','{}')['returnValue'])
        if 'V7_AttractingHang' not in cur or execute_tool(EA+'IsPIERunning','{}')['returnValue'] is not False:
            return {'err':'no esta V7_AttractingHang o hay PIE','cur':cur}
        acts=[x['refPath'] for x in execute_tool(ST+'find_actors',json.dumps({'name':'','tag':'','collision_channels':[]}))['returnValue'] if isinstance(x,dict)]
        aw=[a for a in acts if a.split('.')[-1].startswith('BP_AttractWorld_SC')]
        va=[a for a in acts if a.split('.')[-1].startswith('BP_BreathValley_SC')]
        out['aw']=aw; out['valles']=va
        if len(aw)!=1 or len(va)!=1: return dict(out,err='se esperaba 1 AW y 1 valle en la celda')
        out['msaa_antes']=js(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':aw[0]},'properties':['MsaaStage']}))['returnValue'])
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':aw[0]},'values':json.dumps({'MsaaStage':0})}))
        out['msaa_despues']=js(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':aw[0]},'properties':['MsaaStage']}))['returnValue'])
        t=js(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':va[0]},'properties':['Tags']}))['returnValue'])
        tags=list(t['Tags']) if 'Tags' in t and isinstance(t['Tags'],list) else []
        out['tags_antes']=tags
        if TAG not in [str(x) for x in tags]:
            execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':va[0]},'values':json.dumps({'Tags':tags+[TAG]})}))
        out['tags_despues']=js(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':va[0]},'properties':['Tags']}))['returnValue'])
        ok=('MsaaStage' in out['msaa_despues'] and out['msaa_despues']['MsaaStage']==0 and TAG in json.dumps(out['tags_despues']))
        out['ok']=ok
        if ok: out['saved']=execute_tool(AS+'save_assets',json.dumps({'asset_paths':[CELDA]}))['returnValue']
        execute_tool(AS+'write_file',json.dumps({'file_path':O+'tk30_p2_msaa.json','content':json.dumps(out,indent=0)}))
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
