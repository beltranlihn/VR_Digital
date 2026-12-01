# tk35_constelacion.py (INT, TK-35 b2; decision del director 16:0x). L_SoulCharger_V7 abierto, sin PIE, < 60 s.
# La constelacion (30 StaticMeshActor con tag CreditStar + el BP_Credits_SC "Final_Creditos") pasa a la MISMA pose relativa
# respecto de StopStart (-3600, 0, yaw 0) que tenia respecto de la salida vieja StopExit (-1500, 0, yaw 180).
# Cambio de marco: rel = Rz(-180)*(p - Pexit) ; p' = Pstart + Rz(0)*rel  =>  x' = -5100 - x , y' = -y , z' = z , yaw' = yaw + 180.
# FASE 'leer' : anota la pose de cada actor en out/tk35_constelacion_antes.json (vuelta atras + DECISIONES). No escribe.
# FASE 'mover': lee ese archivo, mueve cada actor (location y rotation en llamadas SEPARADAS, trampa T7), relee y guarda.
import json
FASE='leer'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LV='/Game/SoulCharger/ObraV7/L_SoulCharger_V7'
EXIT_X=-1500.0
START_X=-3600.0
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
  try:
    ok,cur=T(ST+'get_current_level',{}); ok,pie=T(EA+'IsPIERunning',{})
    if 'L_SoulCharger_V7' not in str(cur) or pie is not False: return {'err':'no esta L_SoulCharger_V7 o hay PIE'}
    if FASE=='leer':
        ok,acts=T(ST+'find_actors',{'name':'','tag':'','collision_channels':[]})
        sel=[]
        for x in (acts or []):
            a=x['refPath'] if isinstance(x,dict) else str(x)
            n=a.split('.')[-1]
            if n.startswith('BP_Credits_SC'): sel.append(a); continue
            if n.startswith('StaticMeshActor'):
                ok,t=T(OT+'get_properties',{'instance':{'refPath':a},'properties':['Tags']})
                if 'CreditStar' in json.dumps(js(t)): sel.append(a)
        antes={}
        for a in sel:
            ok,xf=T(AT+'get_actor_transform',{'actor':{'refPath':a}})
            antes[a]=js(xf)
        out['n']=len(antes)
        T(AS+'write_file',{'file_path':O+'tk35_constelacion_antes.json','content':json.dumps(antes,indent=0)})
    else:
        ok,s=T(AS+'read_file',{'file_path':O+'tk35_constelacion_antes.json'})
        antes=json.loads(s if isinstance(s,str) else s['content'])
        if len(antes)!=31: return {'err':'se esperaban 31 (30 estrellas + creditos)','n':len(antes)}
        malos=[]
        for a,xf in antes.items():
            L=xf['location']; R=xf['rotation']
            nx=(EXIT_X+START_X)-L['x']; ny=-L['y']; nz=L['z']; nyaw=R['yaw']+180.0
            if nyaw>180.0: nyaw-=360.0
            T(AT+'set_actor_transform',{'actor':{'refPath':a},'xform':{'location':{'x':nx,'y':ny,'z':nz},'rotation':xf['rotation'],'scale':xf['scale']},'worldspace':True})
            T(AT+'set_actor_transform',{'actor':{'refPath':a},'xform':{'location':{'x':nx,'y':ny,'z':nz},'rotation':{'pitch':R['pitch'],'yaw':nyaw,'roll':R['roll']},'scale':xf['scale']},'worldspace':True})
            ok,rb=T(AT+'get_actor_transform',{'actor':{'refPath':a}}); rb=js(rb)
            if not rb or abs(rb['location']['x']-nx)>0.5 or abs(rb['location']['y']-ny)>0.5 or abs(((rb['rotation']['yaw']-nyaw+540)%360)-180)>0.5: malos.append(a.split('.')[-1])
        out['malos']=malos
        if not malos: out['saved']=T(AS+'save_assets',{'asset_paths':[LV]})[0]
  except BaseException as e:
    out['fatal']=str(e)[:300]
  out['log']=LOG[:5]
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
