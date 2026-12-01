# tk26_fantasmas.py (INT, TK-26 parte C + lectura efectiva de A): con L_SoulCharger_V7 ABIERTO. Repite la foto de QA (DebugStart 3, bPhotos: HighResShot
# 1920x1080 del director) con bGhostsOn = GHOSTS. Se corre dos veces (true y false) y se comparan las fotos de la misma TourT.
# Los flags se ponen en la instancia SIN guardar y se devuelven a su valor (DebugStart -1, bPhotos false, bGhostsOn true).
import json
OT='editor_toolset.toolsets.object.ObjectTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
I='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
GHOSTS=__GHOSTS__
DEBUG=__DEBUG__
HASTA=__HASTA__
ALMAS=__ALMAS__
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
    return v if v is not None else {}
def run():
    out={}
    try:
        T(OT+'set_properties',{'instance':{'refPath':I},'values':json.dumps({'DebugStart':DEBUG,'bPhotos':True,'bGhostsOn':GHOSTS})})
        out['flags']=js(T(OT+'get_properties',{'instance':{'refPath':I},'properties':['DebugStart','bPhotos','bGhostsOn']}))
        T(EA+'StartPIE',{'options':{'bSimulate':False,'playMode':'PlayMode_InViewPort','warmupSeconds':0}})
        dr=None
        for it in range(20000):
            acts=[x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]}) or []) if 'UEDPIE' in x['refPath']]
            dr=([a for a in acts if a.split('.')[-1]=='BP_ObraV7_SC_C_0'] or [None])[0]
            if dr: break
        for it in range(400000):
            t=js(T(OT+'get_properties',{'instance':{'refPath':dr},'properties':['TourT']}))
            if float(t['TourT'] if 'TourT' in t else 0)>=HASTA: break
        out['tourt']=t
        if ALMAS:
            # REV TK-26 A: el material EFECTIVO de cada alma (el padre del MID que crea el CS), a >= 3 s de mundo
            acts=[x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'soul_pick','collision_channels':[]}) or []) if 'UEDPIE' in x['refPath']]
            al={}
            for a in acts:
                m=js(T(OT+'get_properties',{'instance':{'refPath':a+'.Body'},'properties':['overrideMaterials','staticMesh']}))
                mids=m['overrideMaterials'] if 'overrideMaterials' in m else []
                padres=[]
                for x in (mids or []):
                    r=x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
                    pp=js(T(OT+'get_properties',{'instance':{'refPath':r},'properties':['parent']}))
                    padres.append([r.split('.')[-1],str(pp['parent'] if 'parent' in pp else pp)[-60:]])
                hid=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['bHidden']}))
                al[a.split('.')[-1]]={'mesh':str(m['staticMesh'] if 'staticMesh' in m else '')[-50:],'mids':padres,'oculta':hid}
            out['almas']=al
            out['almas_v7']=len([k for k,v in al.items() if any('M_ProtoSoulV7_SC' in p[1] for p in v['mids'])])
    except BaseException as e:
        out['err']=str(e)[:200]
    T(EA+'StopPIE',{})
    T(OT+'set_properties',{'instance':{'refPath':I},'values':json.dumps({'DebugStart':-1,'bPhotos':False,'bGhostsOn':True})})
    out['vuelta']=js(T(OT+'get_properties',{'instance':{'refPath':I},'properties':['DebugStart','bPhotos','bGhostsOn']}))
    out['log']=LOG[:4]
    return out
