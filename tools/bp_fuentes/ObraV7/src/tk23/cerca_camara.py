# cerca_camara.py (INT, TK-23): SOLO LECTURA en PIE. Reproduce la foto de QA (DebugStart 3, TourT ~5) y lista los actores
# VISIBLES (bHidden false) cuyos bounds quedan cerca de la camara o cruzan la linea de mirada; tambien los "hilos" verticales
# (bounds muy finos y altos). Escribe out/tk23_cerca.json. El DebugStart 3 lo pone el turno en la instancia SIN guardar.
import json
R0='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
DIRECTOR='BP_ObraV7_SC_C_0'
T_FOTO=5.0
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
def pie_all():
    return [x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]}) or []) if 'UEDPIE' in x['refPath']]
def run():
    out={'cerca':[],'hilos':[]}
    try:
        T(EA+'StartPIE',{'options':{'bSimulate':False,'playMode':'PlayMode_InViewPort','warmupSeconds':0}})
        dr=None
        for it in range(20000):
            acts=pie_all()
            dr=([a for a in acts if a.split('.')[-1]==DIRECTOR] or [None])[0]
            if dr: break
        for it in range(300000):
            t=js(T(OT+'get_properties',{'instance':{'refPath':dr},'properties':['TourT']}))
            if float(t['TourT'] if 'TourT' in t else 0)>=T_FOTO: break
        acts=pie_all()
        pawn=([a for a in acts if 'VRPawn' in a] or [None])[0]
        px=js(T(AT+'get_actor_transform',{'actor':{'refPath':pawn}})) if pawn else {}
        cam=None
        for c in (T(AT+'get_components',{'actor':{'refPath':pawn}}) or []):
            r=c['refPath'] if isinstance(c,dict) else str(c)
            if 'Camera' in r.split('.')[-1]:
                cam=r; break
        cx={}
        if cam:
            cx=js(T(OT+'get_properties',{'instance':{'refPath':cam},'properties':['relativeLocation']}))
        out['pawn']=px; out['camara_rel']=cx
        P=px['location'] if 'location' in px else {'x':0,'y':0,'z':0}
        E={'x':P['x'],'y':P['y'],'z':P['z']+120.0}
        out['ojo']=E
        yaw=(float(px['rotation']['yaw']) if 'rotation' in px else 0.0)*3.14159265/180.0
        while yaw>3.14159265: yaw-=6.2831853
        while yaw<-3.14159265: yaw+=6.2831853
        def _sin(x):
            s=0.0; t=x; k=1
            for i in range(12):
                s+=t; t*=-x*x/((k+1)*(k+2)); k+=2
            return s
        fx,fy=_sin(yaw+1.5707963),_sin(yaw)
        for a in acts:
            h=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['bHidden']}))
            if h and 'bHidden' in h and h['bHidden']: continue
            b=js(T(AT+'get_actor_bounds',{'actor':{'refPath':a}}))
            if not b: continue
            if 'min' not in b or 'max' not in b: continue
            mn,mx=b['min'],b['max']
            o={k:(mn[k]+mx[k])/2.0 for k in 'xyz'}
            e={k:(mx[k]-mn[k])/2.0 for k in 'xyz'}
            if not o or not e: continue
            dx,dy,dz=o['x']-E['x'],o['y']-E['y'],o['z']-E['z']
            d=(dx*dx+dy*dy+dz*dz)**0.5
            fwd=dx*fx+dy*fy
            lat=abs(-dx*fy+dy*fx)
            cl=T(OT+'get_class',{'instance':{'refPath':a}})
            comps=[]
            if d-max(e['x'],e['y'],e['z'])<300 and fwd>-50 or (min(e['x'],e['y'])<8 and e['z']>150 and fwd>0 and lat<100):
                for c in (T(AT+'get_components',{'actor':{'refPath':a}}) or []):
                    r=c['refPath'] if isinstance(c,dict) else str(c)
                    pv=js(T(OT+'get_properties',{'instance':{'refPath':r},'properties':['bVisible','bHiddenInGame','staticMesh','skeletalMesh','overrideMaterials']}))
                    if not pv: continue
                    if ('bVisible' in pv and not pv['bVisible']) or ('bHiddenInGame' in pv and pv['bHiddenInGame']): continue
                    mesh=pv['staticMesh'] if 'staticMesh' in pv else (pv['skeletalMesh'] if 'skeletalMesh' in pv else None)
                    mats=pv['overrideMaterials'] if 'overrideMaterials' in pv else []
                    if mesh or mats:
                        comps.append([r.split('.')[-1],str(mesh)[-60:] if mesh else None,[str(m)[-50:] for m in (mats or [])]])
            row={'n':a.split('PersistentLevel.')[-1],'nivel':a.split(':')[0].split('/')[-1],'clase':(cl['refPath'] if isinstance(cl,dict) and 'refPath' in cl else str(cl)).split('.')[-1],
                 'dist':round(d),'adelante':round(fwd),'lateral':round(lat),'ext':[round(e['x']),round(e['y']),round(e['z'])],'comps':comps}
            if d-max(e['x'],e['y'],e['z'])<300 and fwd>-50:
                out['cerca'].append(row)
            if min(e['x'],e['y'])<8 and e['z']>150 and fwd>0 and lat<100:
                out['hilos'].append(row)
        out['cerca'].sort(key=lambda r:r['dist'])
        # R23-a: niveles presentes en el PIE y directores del Hall vivos
        niv={}
        for a in acts:
            k=a.split(':')[0].split('/')[-1]; niv[k]=niv.get(k,0)+1
        out['niveles']=niv
        out['directores_hall']=[a.split(':')[0].split('/')[-1]+':'+a.split('.')[-1] for a in acts if 'HallDirector' in a.split('.')[-1]]
        # R23-c: control positivo (la ameba azul de la foto: un alma del Hall o la piel de Alma)
        out['control']=[r['n'] for r in out['cerca'] if 'ProtoSoul' in r['clase'] or 'Alma' in r['clase']]
    except BaseException as e:
        out['err']=str(e)[:300]
    T(EA+'StopPIE',{})
    out['log']=LOG[:10]
    try:
        execute_tool(AS+'write_file',json.dumps({'file_path':R0+'tk23_cerca.json','content':json.dumps(out,indent=0)}))
    except BaseException:
        pass
    return {'n_cerca':len(out['cerca']),'niveles':out.get('niveles'),'directores_hall':out.get('directores_hall'),'control':out.get('control'),'hilos':[h['n'] for h in out['hilos']],'ojo':out.get('ojo'),'err':out.get('err'),'log':LOG[:3]}
