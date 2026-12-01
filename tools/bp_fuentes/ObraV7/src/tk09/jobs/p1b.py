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
# TK-10 fase 1b: CDO + DA_PartituraV7 + releer (receta de ObraV6/src/t11/t11b.py)
VALS={"Hall2_PausaPuerta": 1.5, "Hall2_PuertaDur": 2.0, "Hall2_Ola1": 0.0, "Hall2_Ola2": 2.4, "Portal_ArmaRetardo": 1.0, "Portal_AlmaSale": 1.5, "Portal_CaminataDur": 8.5, "Blanco_Ini": 4.5, "Blanco_Fin": 7.5, "Blanco_Sostiene": 1.0, "Blanco_AColor": 2.0, "Armado_Dur": 1.5, "Desarmado_Dur": 1.2, "Panel_Retardo": 0.5, "Panel_Tope": [20.0, 20.0, 0.0, 20.0, 20.0], "Regreso_VozA": 1.6, "Regreso_TrasVoz": 0.5, "SalidaP_PortalA": 1.0, "SalidaP_BlancoANoche": 3.0}
def run():
  try:
    out={}
    okn,cur,pie=neutro()
    if not okn: return {'err':'no neutro o PIE'}
    out['cdo']=T(OT+'set_properties',{'instance':{'refPath':PCDO},'values':json.dumps(VALS)})[0]
    n0=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':{'refPath':PBP}})
    out['compiled']=len(LOG)==n0
    ok,ex=T(AS+'exists',{'path':PF+'/DA_PartituraV7'})
    if not ex:
        out['da']=T(DT+'create',{'folder_path':PF,'asset_name':'DA_PartituraV7','asset_type':{'refPath':PBP+'_C'}})[0]
    out['da_set']=T(OT+'set_properties',{'instance':{'refPath':DA},'values':json.dumps(VALS)})[0]
    out['saved']=T(AS+'save_assets',{'asset_paths':[PF+'/BP_PartituraV7_SC',PF+'/DA_PartituraV7']})[0]
    names=list(VALS.keys()); rb={}
    ok,v=T(OT+'get_properties',{'instance':{'refPath':DA},'properties':names})
    if ok: rb=json.loads(v)
    bad=[n for n in names if n not in rb or (json.dumps(rb[n])!=json.dumps(VALS[n]) and not (isinstance(VALS[n],float) and abs(float(rb[n])-VALS[n])<1e-4))]
    out['leidas']=len(rb); out['distintas']=bad
    T(AS+'write_file',{'file_path':O+'tk10_partitura_readback.json','content':json.dumps(rb,indent=0)})
    out['log']=LOG[:8]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
