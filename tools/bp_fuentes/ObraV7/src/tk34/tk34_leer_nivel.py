# tk34_leer_nivel.py (INT, TK-34 P0): SOLO LECTURA, sin PIE, < 60 s. Lee el nivel ABIERTO (lo abre antes un load_level suelto,
# con is_dirty del anterior): cada actor (clase, etiqueta, tags, transform) y, de los que importan para el hang, sus valores de
# instancia. Escribe out/tk30_<nivel>.json. Se corre en V7_LovingDrift (copia de Test_Mind_Drift) y en V7_Loving (respaldo).
import json
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
PROPS={
 'BP_MindDirector_SC':['Mode','StageTime','StartDelay','RevealTime','EndHold','FillMotes','FloorCharge','bWords','EEGIn','EEGWeight','bDebugAuto','GazeDeg','GazeOut','SelDist','SpawnDist','MoteWordScale'],
 'BP_LovingCell_SC':['bContractTest','StageDuration','IntroTime','bFakeSignal','RecvScale','PulseScale','bHidden'],
 'BP_FluidMedium_SC':['MidCellCount','FarCellCount','bFakeEEG','bHidden'],
 'BP_StageRunner_SC':['K','bHidden'],
 'BP_Alma_SC':['bHidden'],
}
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
    out={'actores':[]}
    try:
        if T(EA+'IsPIERunning',{}) is not False: return {'err':'hay PIE'}
        cur=str(T(ST+'get_current_level',{}))
        out['nivel']=cur
        acts=[x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]}) or []) if isinstance(x,dict) and 'UEDPIE' not in x['refPath']]
        out['n']=len(acts)
        for a in acts:
            cl=T(OT+'get_class',{'instance':{'refPath':a}})
            cl=(cl['refPath'] if isinstance(cl,dict) and 'refPath' in cl else str(cl)).split('.')[-1]
            row={'n':a.split('.')[-1],'c':cl}
            b=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['ActorLabel','Tags']}))
            row['l']=b['ActorLabel'] if 'ActorLabel' in b else ''
            row['t']=b['Tags'] if 'Tags' in b else []
            interesa=[k for k in PROPS if cl.startswith(k)]
            if interesa or 'TargetPoint' in cl or 'PlayerStart' in cl:
                row['xf']=js(T(AT+'get_actor_transform',{'actor':{'refPath':a}}))
            for k in interesa:
                v={}
                for p in PROPS[k]:
                    r=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':[p]}))
                    if p in r: v[p]=r[p]
                row['v']=v
            out['actores'].append(row)
    except BaseException as e:
        out['err']=str(e)[:300]
    out['log']=LOG[:8]
    nombre=out.get('nivel','x').split('/')[-1] or 'x'
    T(AS+'write_file',{'file_path':O+'tk34_'+nombre+'.json','content':json.dumps(out,indent=0)})
    return {'nivel':out.get('nivel'),'n':out.get('n'),'err':out.get('err'),'log':LOG[:3]}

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
