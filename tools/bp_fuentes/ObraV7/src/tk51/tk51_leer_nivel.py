# tk51_leer_nivel.py (INT, TK-51d P0). SOLO LECTURA, sin PIE, < 60 s, idempotente. Lee el nivel ABIERTO (lo abre antes un
# load_level suelto, con is_dirty del anterior): cada actor (clase, nombre, etiqueta, tags) + transform de PlayerStart, luces,
# niebla, cielo y fondos; y del WorldSettings: el GameMode y lo que hace falta copiar para que VR Preview se comporte igual.
# Se corre en Test_V7Objetos (la referencia del pawn y el GameMode) y en Test_QuestCtrl (base candidata, el nivel neutro).
# Escribe out/tk51_<nivel>.json. Return plano (regla 4).
import json
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
LUZ=['Light','Fog','Sky','Atmosphere','Cloud','PostProcess','Reflection','Lightmass','PlayerStart','Ganzfeld','Backdrop']
WS=['DefaultGameMode','GameModeOverride','KillZ','bEnableWorldBoundsChecks','bForceNoPrecomputedLighting','LightmassSettings','WorldToMeters','DefaultPhysicsVolumeClass']
LOG=[]
def T(n,p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:160])
        return None
def js(v):
    if isinstance(v,str):
        try: return json.loads(v)
        except BaseException: return {}
    return v if isinstance(v,dict) else {}
def _run():
    out={'actores':[],'ws':{}}
    if T(EA+'IsPIERunning',{}) is not False: return {'err':'hay PIE'}
    cur=str(T(ST+'get_current_level',{})).split('.')[0]
    m=cur.split('/')[-1]
    out['nivel']=cur
    acts=[x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]}) or []) if isinstance(x,dict) and 'UEDPIE' not in x['refPath']]
    out['n']=len(acts)
    for a in acts:
        cl=T(OT+'get_class',{'instance':{'refPath':a}})
        cl=(cl['refPath'] if isinstance(cl,dict) and 'refPath' in cl else str(cl)).split('.')[-1]
        row={'n':a.split('.')[-1],'c':cl}
        b=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['Tags']}))
        row['t']=b['Tags'] if 'Tags' in b else []
        if any(k in cl for k in LUZ) or any(k in row['n'] for k in LUZ):
            row['xf']=js(T(AT+'get_actor_transform',{'actor':{'refPath':a}}))
            h=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['bHidden']}))
            row['oculto']=h['bHidden'] if 'bHidden' in h else None
        out['actores'].append(row)
    wsr=cur+'.'+m+':PersistentLevel.WorldSettings'
    ws=[a for a in acts if a.split('.')[-1].startswith('WorldSettings')]
    if ws: wsr=ws[0]
    for p in WS:
        v=js(T(OT+'get_properties',{'instance':{'refPath':wsr},'properties':[p]}))
        if p in v: out['ws'][p]=v[p]
    out['log']=LOG[:8]
    T(AS+'write_file',{'file_path':O+'tk51_'+m+'.json','content':json.dumps(out,indent=0)})
    clases={}
    for r in out['actores']: clases[r['c']]=clases.get(r['c'],0)+1
    return {'nivel':cur,'n':out['n'],'clases':json.dumps(clases)[:1500],'ws':json.dumps(out['ws'])[:800],'log':json.dumps(LOG[:3])}

def run():
    # Regla 4: return plano.
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    if not isinstance(r,dict): r={'r':str(r)}
    o={}
    for k,v in r.items():
        o[str(k)]=v if isinstance(v,(str,int,float,bool)) else ('' if v is None else json.dumps(v,default=str)[:3000])
    return o
