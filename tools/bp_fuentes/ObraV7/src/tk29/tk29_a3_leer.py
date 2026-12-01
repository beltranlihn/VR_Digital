# tk29_a3_leer.py (INT, TK-29 A, paso 3 de 4): con el PIE en los resultados (a2 dio listo), lecturas cortas sin esperar:
# pawn respecto del centro de Hall2 (< 800 cm = adentro), BP_HallLights_SC.Light/Target (= MPC_Hall_SC.HallLight/FrameLight,
# lo unico que leen los materiales de Hall2), Hall2 y sus componentes visibles, los V7Off ocultos, y la foto
# (CaptureEditorImage; HighResShot no sale con el editor en segundo plano, TK-26). Escribe out/tk29_leer.json. No guarda.
import json
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
D='/Game/SoulCharger/ObraV7/UEDPIE_0_L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
R_HALL2=800.0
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
def loc(a):
    x=js(T(AT+'get_actor_transform',{'actor':{'refPath':a}}))
    return x['location'] if 'location' in x else None
def run():
    out={}
    try:
        if T(EA+'IsPIERunning',{}) is not True: return {'err':'sin PIE'}
        out['p']=js(T(OT+'get_properties',{'instance':{'refPath':D},'properties':['Phase','PT']}))
        acts=[x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]}) or []) if isinstance(x,dict) and 'UEDPIE' in x['refPath']]
        pawn=([a for a in acts if 'VRPawn' in a.split('.')[-1]] or [None])[0]
        hall2=([a for a in acts if 'BP_Hall2_V7_SC' in a.split('.')[-1]] or [None])[0]
        luces=[a for a in acts if 'BP_HallLights_SC' in a.split('.')[-1]]
        pl=loc(pawn) if pawn else None
        hl=loc(hall2) if hall2 else None
        out['pawn']=pl
        out['hall2']=hl
        if pl and hl:
            d=((pl['x']-hl['x'])**2+(pl['y']-hl['y'])**2)**0.5
            out['dist_al_centro_cm']=round(d)
            out['dentro_de_hall2']=d<R_HALL2
        if hall2:
            out['hall2_oculto']=js(T(OT+'get_properties',{'instance':{'refPath':hall2},'properties':['bHidden']}))
            apagados=[]
            for c in (T(AT+'get_components',{'actor':{'refPath':hall2}}) or []):
                r=c['refPath'] if isinstance(c,dict) else str(c)
                v=js(T(OT+'get_properties',{'instance':{'refPath':r},'properties':['bVisible']}))
                if 'bVisible' in v and not v['bVisible']: apagados.append(r.split('.')[-1])
            out['hall2_comps_apagados']=apagados
        out['luz']={a.split(':')[0].split('/')[-1]+':'+a.split('.')[-1]:js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['Light','Target']})) for a in luces}
        off=[x['refPath'] for x in (T(ST+'find_actors',{'name':'','tag':'V7Off','collision_channels':[]}) or []) if isinstance(x,dict) and 'UEDPIE' in x['refPath']]
        vis_off=[]
        for a in off:
            h=js(T(OT+'get_properties',{'instance':{'refPath':a},'properties':['bHidden']}))
            if not ('bHidden' in h and h['bHidden']): vis_off.append(a.split('.')[-1])
        out['v7off_n']=len(off)
        out['v7off_visibles']=vis_off
        img=T(EA+'CaptureEditorImage',{})
        if img: T(AS+'write_file',{'file_path':O+'caps/tk29_resultados.txt','content':json.dumps(img)})
        out['foto']=bool(img)
    except BaseException as e:
        out['err']=str(e)[:300]
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'tk29_leer.json','content':json.dumps(out,indent=0)})
    return out
