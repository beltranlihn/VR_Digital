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
# TK-11 fase 7 (REV T11-a): las variables nuevas en la INSTANCIA colocada del director (L_SoulCharger_V7, sin abrir)
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
WANT={'PartituraV7':{'refPath':DA},'BlancoV7':{'r':1.0,'g':0.92,'b':0.82,'a':1.0},'V7ElegidoAt':-1.0}
def run():
  try:
    out={}
    okn,cur,pie=neutro()
    if not okn: return {'err':'no neutro o PIE'}
    ok,a=T(OT+'get_properties',{'instance':{'refPath':INST},'properties':list(WANT.keys())+['bV7Salto','bV7PortalPedido','bV7Libre']})
    out['antes']=a
    v=json.loads(a) if ok else {}
    fix={}
    if not (isinstance(v.get('PartituraV7'),dict) and 'DA_PartituraV7' in v['PartituraV7'].get('refPath','')): fix['PartituraV7']=WANT['PartituraV7']
    b=v.get('BlancoV7') or {}
    if not (isinstance(b,dict) and abs(float(b.get('r',0))-1.0)<1e-3 and abs(float(b.get('g',0))-0.92)<1e-3 and abs(float(b.get('b',0))-0.82)<1e-3): fix['BlancoV7']=WANT['BlancoV7']
    if abs(float(v.get('V7ElegidoAt',0))+1.0)>1e-3: fix['V7ElegidoAt']=-1.0
    out['fix']=list(fix.keys())
    if fix:
        out['set']=T(OT+'set_properties',{'instance':{'refPath':INST},'values':json.dumps(fix)})[0]
        ok,a2=T(OT+'get_properties',{'instance':{'refPath':INST},'properties':list(WANT.keys())})
        out['despues']=a2
        out['saved']=T(AS+'save_assets',{'asset_paths':['/Game/SoulCharger/ObraV7/L_SoulCharger_V7']})[0]
    out['log']=LOG[:6]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
