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
# TK-11 fase 6: LA cirugia de TickAll: CallFunction|V7Flow despues del FinalFlow que sigue a FinalRing (rama Booted)
DBP='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC'
G={'refPath':DBP+':TickAll'}
def infos(ns):
    ok,inf=T(BT+'get_node_infos',{'nodes':ns})
    return inf or []
def run():
  try:
    out={}
    okn,cur,pie=neutro()
    if not okn: return {'err':'no neutro o PIE'}
    ok,todos0=T(BT+'find_nodes',{'graph':G,'title':''})
    out['nodos_antes']=len(todos0 or [])
    ok,ns=T(BT+'find_nodes',{'graph':G,'title':'','node_class':{'refPath':'/Script/BlueprintGraph.K2Node_CallFunction'}})
    inf=infos(ns or [])
    byref={rp(n['node']):n for n in inf}
    ff=[n for n in inf if n['type_id'].endswith('FinalFlow')]
    cands=[]
    for n in ff:
        ex=[p for p in n['input_pins'] if p['type_id']=='Exec']
        if not ex or not ex[0]['connected_pins']: continue
        src=rp(ex[0]['connected_pins'][0]['node'])
        if src in byref and byref[src]['type_id'].endswith('FinalRing'):
            thn=[p for p in n['output_pins'] if p['type_id']=='Exec']
            cands.append((n,thn))
    out['finalflow_total']=len(ff); out['candidatos']=len(cands)
    if len(cands)!=1:
        out['err']='se esperaba 1 FinalFlow tras FinalRing'; return out
    n,thn=cands[0]
    if thn and thn[0]['connected_pins']:
        out['err']='el then del FinalFlow ya esta conectado'; return out
    ro=[x for x in inf if x['type_id'].endswith('RunObra') and any(p['type_id']=='Exec' and p['connected_pins'] for p in x['input_pins'])]
    if len(ro)!=1:
        out['err']='RunObra alcanzable != 1 ('+str(len(ro))+')'; return out
    dtp=[p for p in ro[0]['input_pins'] if p['type_id']!='Exec']
    src_dt=dtp[0]['connected_pins'][0] if dtp and dtp[0]['connected_pins'] else None
    pos=n.get('position',{'x':0,'y':0})
    ok,c=T(BT+'create_node',{'graph':G,'type_id':'CallFunction|V7Flow','pos':{'x':pos['x']+320,'y':pos['y']}})
    if not ok:
        out['log']=LOG[:5]; return out
    ci=infos([c])[0]
    cex=[p for p in ci['input_pins'] if p['type_id']=='Exec']
    cdt=[p for p in ci['input_pins'] if p['name']=='Dt']
    out['exec']=T(BT+'connect_pins',{'output_pin':thn[0]['pin_id'],'input_pin':cex[0]['pin_id']})[0]
    out['dt']=T(BT+'connect_pins',{'output_pin':src_dt,'input_pin':cdt[0]['pin_id']})[0] if src_dt and cdt else 'sin Dt'
    ok,todos1=T(BT+'find_nodes',{'graph':G,'title':''})
    out['nodos_despues']=len(todos1 or [])
    if out['nodos_despues']!=out['nodos_antes']+1:
        out['err']='TickAll no quedo con +1 nodo: no se guarda'; out['log']=LOG[:5]; return out
    n0=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':{'refPath':DBP}})
    out['compiled']=len(LOG)==n0
    ok,tk=T(BT+'read_graph_dsl',{'graph':G})
    T(AS+'write_file',{'file_path':O+'tk11_tickall_despues.dsl.txt','content':str(tk)})
    if out['compiled'] and out['exec'] is True:
        out['saved']=T(AS+'save_assets',{'asset_paths':['/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC']})[0]
    out['log']=LOG[:8]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
