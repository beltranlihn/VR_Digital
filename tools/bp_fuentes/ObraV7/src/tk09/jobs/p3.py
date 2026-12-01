import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
DT='editor_toolset.toolsets.data_asset.DataAssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
PF='/Game/SoulCharger/ObraV7/Partitura'
PBP=PF+'/BP_PartituraV7_SC.BP_PartituraV7_SC'
PCDO=PF+'/BP_PartituraV7_SC.Default__BP_PartituraV7_SC_C'
DA=PF+'/DA_PartituraV7.DA_PartituraV7'
HF='/Game/SoulCharger/ObraV7/Blueprints'
HBP=HF+'/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC'
HCDO=HF+'/BP_HallDirectorV7_SC.Default__BP_HallDirectorV7_SC_C'
NEUTRO='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:260])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def neutro():
    ok,cur=T(SC+'get_current_level',{})
    ok2,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    return str(cur)==NEUTRO and pie is False, str(cur), pie
# TK-10 fase 3: 5 overrides (evento que reenvia a su funcion V7...), CDO PartituraV7, compilar, guardar, leer para cmp_pasos
OVR=[["HallEnterIntro", "V7EnterIntro", []], ["HallEnterReturn", "V7EnterReturn", []], ["HallEnterExit", "V7EnterExit", []], ["HallDoor", "V7Door", ["East", "Open"]], ["HallTickDoors", "V7TickDoors", ["DT"]]]
def pins(node):
    ok,inf=T(BT+'get_node_infos',{'nodes':[node]})
    return inf[0] if ok and inf else None
def run():
  try:
    out={}
    okn,cur,pie=neutro()
    if not okn: return {'err':'no neutro o PIE'}
    B={'refPath':HBP}; EG={'refPath':HBP+':EventGraph'}
    res={}
    y=2000
    for ev,fn,params in OVR:
        ok,e=T(BT+'add_event',{'blueprint':B,'event_name':ev})
        if not ok: res[ev]='add_event fallo'; continue
        ok,c=T(BT+'create_node',{'graph':EG,'type_id':'CallFunction|'+fn,'pos':{'x':600,'y':y}}); y+=300
        if not ok: res[ev]='create_node fallo'; continue
        ei=pins(e); ci=pins(c)
        eo=[p for p in ei['output_pins'] if p['type_id']=='Exec']
        cin=[p for p in ci['input_pins'] if p['type_id']=='Exec']
        okx=T(BT+'connect_pins',{'output_pin':eo[0]['pin_id'],'input_pin':cin[0]['pin_id']})[0] if eo and cin else 'sin exec'
        okp=[]
        for pn in params:
            so=[p for p in ei['output_pins'] if p['name']==pn]
            ti=[p for p in ci['input_pins'] if p['name']==pn]
            if so and ti: okp.append(T(BT+'connect_pins',{'output_pin':so[0]['pin_id'],'input_pin':ti[0]['pin_id']})[0])
            else: okp.append('pin '+pn+' no encontrado')
        res[ev]={'exec':okx,'params':okp,'event':rp(e),'call':rp(c)}
    out['ovr']=res
    out['cdo']=T(OT+'set_properties',{'instance':{'refPath':HCDO},'values':json.dumps({'PartituraV7':{'refPath':DA}})})[0]
    n0=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':B})
    out['compiled']=len(LOG)==n0
    out['saved']=T(AS+'save_assets',{'asset_paths':[HF+'/BP_HallDirectorV7_SC']})[0]
    ok,eg=T(BT+'read_graph_dsl',{'graph':EG})
    T(AS+'write_file',{'file_path':O+'tk10_hija_eventgraph.dsl.txt','content':str(eg)})
    ok,vi=T(BT+'read_graph_dsl',{'graph':{'refPath':HBP+':V7EnterIntro'}})
    T(AS+'write_file',{'file_path':O+'tk10_hija_v7enterintro.dsl.txt','content':str(vi)})
    ok,pc=T(OT+'get_properties',{'instance':{'refPath':HCDO},'properties':['PartituraV7']})
    out['cdo_rb']=pc
    out['log']=LOG[:10]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
