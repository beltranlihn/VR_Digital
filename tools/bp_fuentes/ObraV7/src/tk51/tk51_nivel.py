# tk51_nivel.py (INT, TK-51d P1). Sin PIE, < 60 s, idempotente (cada script corre dos veces: hallazgo MEC 21:30). Return plano.
#  FASE 'duplicar': BASE -> /Game/SoulCharger/ObraV7/Maps/Test_V7Mind. Un nivel nuevo NO sale de un mapa del motor (gotcha 453):
#                   se duplica un nivel de prueba del PROYECTO. BASE la decide P0 (el que tenga el MISMO GameMode/pawn que
#                   Test_V7Objetos y menos actores; por defecto Test_QuestCtrl). Con OTRO nivel abierto (no se duplica el abierto).
#  FASE 'ajustar' : con Test_V7Mind ABIERTO. Negro: toda luz, niebla, cielo, atmosfera y post de la copia -> tag V7Off + bHidden
#                   (en las copias se oculta, no se borra; la lista sale de P0). PlayerStart a (0, 0, PS_Z), yaw 0 (+X al frente).
#                   WorldSettings: el GameMode de Test_V7Objetos si difiere. Guarda SOLO Test_V7Mind.
import json
FASE='duplicar'
BASE='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
NUEVO='/Game/SoulCharger/ObraV7/Maps/Test_V7Mind'
GAMEMODE=None      # de out/tk51_Test_V7Objetos.json -> ws.DefaultGameMode (refPath); None = no tocar
PS_Z=None          # z del PlayerStart de Test_V7Objetos (P0); None = la que traiga la copia
OCULTAR=['Light','Fog','SkyAtmosphere','SkyLight','VolumetricCloud','PostProcessVolume','ExponentialHeightFog','SkySphere','Backdrop']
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
def js(v):
    if isinstance(v,str):
        try: return json.loads(v)
        except BaseException: return {}
    return v if isinstance(v,dict) else {}
def _run():
    out={'fase':FASE}
    ok,cur=T(ST+'get_current_level',{}); cur=str(cur).split('.')[0]
    ok,pie=T(EA+'IsPIERunning',{})
    if pie is not False: return {'err':'hay PIE'}
    if FASE=='duplicar':
        if cur==BASE: return {'err':'la base esta abierta: abrir otro nivel antes'}
        ok,ex=T(AS+'exists',{'path':NUEVO})
        if ex: return {'ya':'existe Test_V7Mind (idempotente: no se pisa)'}
        T(AS+'duplicate',{'path':BASE,'new_path':NUEVO})
        ok,ex=T(AS+'exists',{'path':NUEVO}); out['existe']=bool(ex)
        if ex: out['saved']=T(AS+'save_assets',{'asset_paths':[NUEVO]})[0]
    else:
        if cur!=NUEVO: return {'err':'abrir Test_V7Mind antes','cur':cur}
        ok,acts=T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]})
        ocultos=[]; ps=[]
        for x in (acts or []):
            a=x['refPath'] if isinstance(x,dict) else str(x)
            ok,cl=T(OT+'get_class',{'instance':{'refPath':a}})
            cl=(cl['refPath'] if isinstance(cl,dict) and 'refPath' in cl else str(cl)).split('.')[-1]
            if 'PlayerStart' in cl: ps.append(a); continue
            if any(k in cl for k in OCULTAR):
                ok,t=T(OT+'get_properties',{'instance':{'refPath':a},'properties':['Tags']}); tags=js(t).get('Tags') or []
                if 'V7Off' not in [str(z) for z in tags]: T(OT+'set_properties',{'instance':{'refPath':a},'values':json.dumps({'Tags':list(tags)+['V7Off']})})
                T(OT+'set_properties',{'instance':{'refPath':a},'values':json.dumps({'bHidden':True})})
                for c in (T(AT+'get_components',{'actor':{'refPath':a}})[1] or []):
                    r=c['refPath'] if isinstance(c,dict) else str(c)
                    T(OT+'set_properties',{'instance':{'refPath':r},'values':json.dumps({'bVisible':False})})
                ocultos.append(cl+':'+a.split('.')[-1])
        out['ocultos']=ocultos
        out['playerstarts']=len(ps)
        if len(ps)==1:
            ok,xf=T(AT+'get_actor_transform',{'actor':{'refPath':ps[0]}}); xf=js(xf)
            z=PS_Z if PS_Z is not None else (xf['location']['z'] if xf else 0.0)
            nx={'location':{'x':0.0,'y':0.0,'z':z},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1,'y':1,'z':1}}
            T(AT+'set_actor_transform',{'actor':{'refPath':ps[0]},'xform':nx,'worldspace':True})
            T(AT+'set_actor_transform',{'actor':{'refPath':ps[0]},'xform':nx,'worldspace':True})
            ok,rb=T(AT+'get_actor_transform',{'actor':{'refPath':ps[0]}}); out['ps']=js(rb)
        if GAMEMODE:
            ws=[ (x['refPath'] if isinstance(x,dict) else str(x)) for x in (acts or []) if 'WorldSettings' in ((x['refPath'] if isinstance(x,dict) else str(x)).split('.')[-1])]
            if ws:
                T(OT+'set_properties',{'instance':{'refPath':ws[0]},'values':json.dumps({'DefaultGameMode':{'refPath':GAMEMODE}})})
                ok,v=T(OT+'get_properties',{'instance':{'refPath':ws[0]},'properties':['DefaultGameMode']}); out['gamemode']=js(v)
        out['saved']=T(AS+'save_assets',{'asset_paths':[NUEVO]})[0]
    out['log']=LOG[:5]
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
