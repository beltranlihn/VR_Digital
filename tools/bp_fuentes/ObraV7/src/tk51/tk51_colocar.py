# tk51_colocar.py (INT, TK-51d P4). Test_V7Mind ABIERTO, sin PIE, < 60 s, idempotente, un asset (Test_V7Mind). Return plano.
#  FASE 'cabeza': con PIE corriendo (StartPIE SUELTO antes; este script no arranca PIE): lee la pose del pawn y de su camara en el
#                 mundo de PIE. En desktop la camara queda en la raiz del pawn; la convencion V7 (TK-13) es ojo = raiz + 120.
#                 Devuelve HEAD = (x, y, raiz_z + 120). Despues StopPIE suelto.
#  FASE 'bp'    : coloca BP_MindClaro_SC en HEAD, rotacion 0, escala 1 (los Custom lo suponen). Si ya esta, solo lo devuelve a HEAD.
#  FASE 'motas' : BP_FluidMedium_SC con los valores APROBADOS de Test_Mind_Drift, sin tocar el original: se leen sus propiedades
#                 por refPath (no se abre Drift), se coloca uno nuevo con el mismo desfase respecto de la cabeza (en Drift la
#                 cabeza es (0, 0, 120)), se copian las que difieren (salvo referencias a actores de Drift y GUIDs) y se releen.
#                 Despues 'enlazar': BP_MindClaro_SC.Motes = esa instancia.
import json
FASE='bp'
HEAD=(0.0,0.0,120.0)       # se reemplaza con lo que mida 'cabeza'
LV='/Game/SoulCharger/ObraV7/Maps/Test_V7Mind'
P=LV+'.Test_V7Mind:PersistentLevel.'
BPA='/Game/SoulCharger/ObraV7/Blueprints/BP_MindClaro_SC'
FLUIDA='/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_FluidMedium_SC'
DRIFT_FLUID='/Game/SoulCharger/Mechanics/Mind/Maps/Test_Mind_Drift.Test_Mind_Drift:PersistentLevel.BP_FluidMedium_SC_C_0'
DRIFT_HEAD=(0.0,0.0,120.0)
EXCLUIR=['RootComponent','ActorLabel','Tags','InstanceComponents','BlueprintCreatedComponents','Owner','Instigator','AttachParent',
         'AttachSocketName','Children','ChildActor','ChildActorTemplate','actorGuid','ActorGuid','actorInstanceGuid','ActorInstanceGuid','contentBundleGuid']
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def js(v):
    if isinstance(v,str):
        try: return json.loads(v)
        except BaseException: return {}
    return v if isinstance(v,dict) else {}
def names(sch):
    sch=js(sch) if isinstance(sch,str) else sch
    if isinstance(sch,dict):
        if 'properties' in sch and isinstance(sch['properties'],dict): return list(sch['properties'].keys())
        return list(sch.keys())
    if isinstance(sch,list): return [str(x['name']) if isinstance(x,dict) and 'name' in x else str(x) for x in sch]
    return []
def volcar(ref):
    ok,sch=T(OT+'list_properties',{'instance':{'refPath':ref}})
    vals={}
    for n in names(sch):
        if n in EXCLUIR: continue
        ok,v=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':[n]})
        if ok:
            d=js(v)
            if n in d: vals[n]=d[n]
    return vals
def actores(prefijo):
    ok,acts=T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]})
    return [rp(x) for x in (acts or []) if rp(x).split('.')[-1].startswith(prefijo) and 'UEDPIE' not in rp(x)]
def xf(x,y,z): return {'location':{'x':x,'y':y,'z':z},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1,'y':1,'z':1}}
def _run():
    out={'fase':FASE}
    ok,cur=T(ST+'get_current_level',{}); cur=str(cur).split('.')[0]
    ok,pie=T(EA+'IsPIERunning',{})
    if FASE=='cabeza':
        if pie is not True: return {'err':'hace falta PIE (StartPIE suelto antes)'}
        ok,acts=T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]})
        pw=[rp(x) for x in (acts or []) if 'UEDPIE' in rp(x) and 'Pawn' in rp(x).split('.')[-1]]
        if not pw: return {'err':'sin pawn en PIE'}
        ok,p=T(AT+'get_actor_transform',{'actor':{'refPath':pw[0]}}); p=js(p)
        out['pawn']=p
        if p: out['head']=[p['location']['x'],p['location']['y'],p['location']['z']+120.0]
        return out
    if cur!=LV or pie is not False: return {'err':'abrir Test_V7Mind sin PIE','cur':cur}
    if FASE=='bp':
        a=actores('BP_MindClaro_SC')
        if not a:
            ok,r=T(ST+'add_to_scene_from_asset',{'asset_path':BPA,'name':'BP_MindClaro_SC_C_0','xform':xf(*HEAD)})
            a=actores('BP_MindClaro_SC')
        if len(a)!=1: return {'err':'se esperaba 1 BP_MindClaro_SC','n':len(a)}
        T(AT+'set_actor_transform',{'actor':{'refPath':a[0]},'xform':xf(*HEAD),'worldspace':True})
        T(AT+'set_actor_transform',{'actor':{'refPath':a[0]},'xform':xf(*HEAD),'worldspace':True})
        ok,rb=T(AT+'get_actor_transform',{'actor':{'refPath':a[0]}}); out['rb']=js(rb)
        out['saved']=T(AS+'save_assets',{'asset_paths':[LV]})[0]
    elif FASE=='motas':
        viejo=volcar(DRIFT_FLUID)
        if not viejo: return {'err':'no se pudo leer el fluido de Drift (sin abrirlo)','log':LOG[:3]}
        ok,vx=T(AT+'get_actor_transform',{'actor':{'refPath':DRIFT_FLUID}}); vx=js(vx)
        f=actores('BP_FluidMedium_SC')
        if not f:
            L=vx['location'] if vx else {'x':0,'y':0,'z':0}
            nx=xf(L['x']-DRIFT_HEAD[0]+HEAD[0],L['y']-DRIFT_HEAD[1]+HEAD[1],L['z']-DRIFT_HEAD[2]+HEAD[2])
            if vx: nx['rotation']=vx['rotation']; nx['scale']=vx['scale']
            T(ST+'add_to_scene_from_asset',{'asset_path':FLUIDA,'name':'BP_FluidMedium_SC_C_0','xform':nx})
            f=actores('BP_FluidMedium_SC')
        if len(f)!=1: return {'err':'se esperaba 1 fluido','n':len(f)}
        nuevo=volcar(f[0])
        cop=[]; fal=[]; salt=[]
        for k,v in viejo.items():
            if k not in nuevo or json.dumps(nuevo[k],sort_keys=True)==json.dumps(v,sort_keys=True): continue
            if 'Test_Mind_Drift' in json.dumps(v): salt.append(k); continue
            ok,_=T(OT+'set_properties',{'instance':{'refPath':f[0]},'values':json.dumps({k:v})})
            (cop if ok else fal).append(k)
        despues=volcar(f[0])
        dist=[k for k in viejo if k in despues and k not in salt and json.dumps(despues[k],sort_keys=True)!=json.dumps(viejo[k],sort_keys=True)]
        out['copiadas']=cop; out['fallas']=fal; out['saltadas_refs_drift']=salt; out['distintas_despues']=dist
        out['saved']=T(AS+'save_assets',{'asset_paths':[LV]})[0]
    elif FASE=='enlazar':
        a=actores('BP_MindClaro_SC'); f=actores('BP_FluidMedium_SC')
        if len(a)!=1 or len(f)!=1: return {'err':'falta el BP o el fluido'}
        T(OT+'set_properties',{'instance':{'refPath':a[0]},'values':json.dumps({'Motes':{'refPath':f[0]}})})
        ok,v=T(OT+'get_properties',{'instance':{'refPath':a[0]},'properties':['Motes']}); out['motes']=js(v)
        out['saved']=T(AS+'save_assets',{'asset_paths':[LV]})[0]
    out['log']=LOG[:6]
    return out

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
