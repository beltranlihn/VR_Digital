# bp_tk13.py (TK-13, INT): con Test_QuestCtrl abierto. Despues de correr ObraV6/src/build_v6.py con SPEC=spec_tk13.json
# (estructura de BP_Hall2_V7_SC y BP_PortalV7_SC), escribe los cuerpos (grafos vacios), llena las 4 funciones vacias de la hija,
# compila y guarda los 3. Antes: la lectura P8 (solo lectura, a archivo) de los BPs del Hall viejo que se van a ocultar.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk13/'
B='/Game/SoulCharger/ObraV7/Blueprints/'
H2=B+'BP_Hall2_V7_SC.BP_Hall2_V7_SC'
PO=B+'BP_PortalV7_SC.BP_PortalV7_SC'
HI=B+'BP_HallDirectorV7_SC.BP_HallDirectorV7_SC'
JOBS=[(H2,'SetPuerta','bp_Hall2_SetPuerta'),(H2,'Ola','bp_Hall2_Ola'),(PO,'Armar','bp_Portal_Armar'),(PO,'Ocultar','bp_Portal_Ocultar'),
      (HI,'V7Hall2Puerta','hija_V7Hall2Puerta'),(HI,'V7Hall2Ola','hija_V7Hall2Ola'),(HI,'V7PortalArmar','hija_V7PortalArmar'),(HI,'V7PortalOcultar','hija_V7PortalOcultar')]
P8=[('/Game/SoulCharger/Hall/Blueprints/BP_HallTitle_SC.BP_HallTitle_SC','title'),('/Game/SoulCharger/Hall/Blueprints/BP_HallGlow_SC.BP_HallGlow_SC','glow'),
    ('/Game/SoulCharger/Hall/Blueprints/BP_HallAmbience_SC.BP_HallAmbience_SC','ambience')]
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:260])
        return False, None
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE'}
    # P8: solo lectura (ensucia esos BPs: NO se guardan)
    p8={}
    for bp,tag in P8:
        ok,gl=T(BT+'list_graphs',{'blueprint':{'refPath':bp}})
        names=[(g['refPath'] if isinstance(g,dict) else str(g)).split(':')[-1] for g in (gl or [])]
        txt=[]
        for g in names:
            ok,d=T(BT+'read_graph_dsl',{'graph':{'refPath':bp+':'+g}})
            txt.append('==== '+g+'\n'+str(d))
        T(AS+'write_file',{'file_path':O+'tk13_p8_'+tag+'.dsl.txt','content':'\n'.join(txt)})
        allt='\n'.join(txt)
        p8[tag]={'grafos':names,'SetActorHiddenInGame':allt.count('SetActorHiddenInGame'),'MPC':allt.count('MPC_'),'hall_arch':allt.count('hall_arch')}
    out['p8']=p8
    w={}
    for bp,fn,src in JOBS:
        G={'refPath':bp+':'+fn}
        ok,d=T(BT+'read_graph_dsl',{'graph':G})
        if '\n  (' in str(d):
            w[fn]='NO VACIO'; continue
        ok,t=T(AS+'read_file',{'file_path':SRC+src+'.dsl.txt'})
        body=t if isinstance(t,str) else t.get('content')
        n1=len(LOG)
        ok,_=T(BT+'write_graph_dsl',{'graph':G,'code':body})
        w[fn]=ok if ok else LOG[n1:n1+1]
    out['write']=w
    comp={}
    for bp in [H2,PO,HI]:
        n2=len(LOG)
        T(BT+'compile_blueprint',{'blueprint':{'refPath':bp}})
        comp[bp.split('.')[-1]]=len(LOG)==n2
    out['compile']=comp
    if all(v is True for v in w.values()) and all(comp.values()):
        out['saved']=T(AS+'save_assets',{'asset_paths':[B+'BP_Hall2_V7_SC',B+'BP_PortalV7_SC',B+'BP_HallDirectorV7_SC']})[0]
    out['log']=LOG[:8]
    T(AS+'write_file',{'file_path':O+'tk13_bp.json','content':json.dumps(out,indent=0)})
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
