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
# TK-10 fase 1a: clase BP_PartituraV7_SC (receta de ObraV6/src/t11/t11a.py)
VARS=[["Hall2_PausaPuerta", "f", "5 V7 Hall2"], ["Hall2_PuertaDur", "f", "5 V7 Hall2"], ["Hall2_Ola1", "f", "5 V7 Hall2"], ["Hall2_Ola2", "f", "5 V7 Hall2"], ["Portal_ArmaRetardo", "f", "6 V7 Portal y blanco"], ["Portal_AlmaSale", "f", "6 V7 Portal y blanco"], ["Portal_CaminataDur", "f", "6 V7 Portal y blanco"], ["Blanco_Ini", "f", "6 V7 Portal y blanco"], ["Blanco_Fin", "f", "6 V7 Portal y blanco"], ["Blanco_Sostiene", "f", "6 V7 Portal y blanco"], ["Blanco_AColor", "f", "6 V7 Portal y blanco"], ["Armado_Dur", "f", "7 V7 Armados"], ["Desarmado_Dur", "f", "7 V7 Armados"], ["Panel_Retardo", "f", "8 V7 Panel"], ["Panel_Tope", "a", "8 V7 Panel"], ["Regreso_VozA", "f", "9 V7 Final"], ["Regreso_TrasVoz", "f", "9 V7 Final"], ["SalidaP_PortalA", "f", "10 V7 Salida final por el portal"], ["SalidaP_BlancoANoche", "f", "10 V7 Salida final por el portal"]]
def run():
  try:
    out={}
    okn,cur,pie=neutro()
    if not okn: return {'err':'no neutro o PIE: '+cur+' '+str(pie)}
    ok,ex=T(AS+'exists',{'path':PF+'/BP_PartituraV7_SC'})
    if not ex:
        out['create']=T(BT+'create',{'folder_path':PF,'asset_name':'BP_PartituraV7_SC','asset_type':{'refPath':'/Script/Engine.PrimaryDataAsset'}})[0]
    ok,vs=T(BT+'list_variables',{'blueprint':{'refPath':PBP}})
    have=json.dumps(vs)
    for (n,t,c) in VARS:
        if ('"'+n+'"') not in have:
            a={'blueprint':{'refPath':PBP},'name':n,'type_name':'float'}
            if t=='a': a['container_type']='Array'
            T(BT+'add_variable',a)
        T(BT+'set_variable_category',{'blueprint':{'refPath':PBP},'variable_name':n,'category':c})
        T(BT+'set_variable_instance_editable',{'blueprint':{'refPath':PBP},'variable_name':n,'instance_editable':True})
    n0=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':{'refPath':PBP}})
    out['compiled']=len(LOG)==n0
    out['saved']=T(AS+'save_assets',{'asset_paths':[PF+'/BP_PartituraV7_SC']})[0]
    ok,vs2=T(BT+'list_variables',{'blueprint':{'refPath':PBP}})
    out['nvars']=len(vs2) if isinstance(vs2,list) else str(vs2)[:200]
    out['log']=LOG[:8]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
