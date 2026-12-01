# tk35_subniveles_leer.py (INT, TK-35 c). SOLO LECTURA, sin PIE, < 60 s, con el persistente a leer ABIERTO (primero
# L_SoulCharger_Obra, la referencia; despues L_SoulCharger_V7). Gotcha 106: los sublevels registrados se leen por refPath
# <Mapa>.<Mapa>:LevelStreamingDynamic_N / LevelStreamingAlwaysLoaded_N (no por el arreglo streamingLevels), y NO se pueden
# registrar por MCP (eso es del panel Levels, a mano). Escribe out/tk35_sub_<mapa>.json con worldAsset y los flags.
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
PROPS=['worldAsset','bInitiallyLoaded','bInitiallyVisible','bShouldBeLoaded','bShouldBeVisible','LevelTransform','bLocked','EditorStreamingVolumes']
def _run():
    out={'subs':{}}
    try:
        if execute_tool(EA+'IsPIERunning','{}')['returnValue'] is not False: return {'err':'hay PIE'}
        cur=str(execute_tool(ST+'get_current_level','{}')['returnValue']).split('.')[0]
        m=cur.split('/')[-1]
        out['mapa']=cur
        for kind in ['LevelStreamingDynamic','LevelStreamingAlwaysLoaded']:
            for i in range(12):
                ref=cur+'.'+m+':'+kind+'_'+str(i)
                d={}
                for p in PROPS:
                    try:
                        v=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':ref},'properties':[p]}))['returnValue']
                        v=json.loads(v) if isinstance(v,str) else v
                        d[p]=v.get(p) if isinstance(v,dict) else v
                    except BaseException:
                        pass
                if d: out['subs'][kind+'_'+str(i)]=d
        execute_tool(AS+'write_file',json.dumps({'file_path':O+'tk35_sub_'+m+'.json','content':json.dumps(out,indent=0)}))
    except BaseException as e:
        out['err']=str(e)[:300]
    return {'mapa':out.get('mapa'),'n':len(out['subs']),'subs':{k:(v.get('worldAsset'),v.get('bInitiallyLoaded'),v.get('bInitiallyVisible')) for k,v in out['subs'].items()},'err':out.get('err')}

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
