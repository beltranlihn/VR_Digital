# tk21a_panel_fade.py (INT): agrega Panel_Fade (0,4 s) a BP_PartituraV7_SC y a DA_PartituraV7. Test_QuestCtrl abierto. Nunca levanta.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
PF='/Game/SoulCharger/ObraV7/Partitura'
PBP=PF+'/BP_PartituraV7_SC.BP_PartituraV7_SC'
PCDO=PF+'/BP_PartituraV7_SC.Default__BP_PartituraV7_SC_C'
DA=PF+'/DA_PartituraV7.DA_PartituraV7'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE'}
    B={'refPath':PBP}
    ok,vs=T(BT+'list_variables',{'blueprint':B})
    if '"Panel_Fade"' not in json.dumps(vs):
        T(BT+'add_variable',{'blueprint':B,'name':'Panel_Fade','type_name':'float'})
    T(BT+'set_variable_category',{'blueprint':B,'variable_name':'Panel_Fade','category':'8 V7 Panel'})
    T(BT+'set_variable_instance_editable',{'blueprint':B,'variable_name':'Panel_Fade','instance_editable':True})
    n0=len(LOG); T(BT+'compile_blueprint',{'blueprint':B}); out['compile']=len(LOG)==n0
    out['cdo']=T(OT+'set_properties',{'instance':{'refPath':PCDO},'values':json.dumps({'Panel_Fade':0.4})})[0]
    T(BT+'compile_blueprint',{'blueprint':B})
    out['da']=T(OT+'set_properties',{'instance':{'refPath':DA},'values':json.dumps({'Panel_Fade':0.4})})[0]
    ok,rb=T(OT+'get_properties',{'instance':{'refPath':DA},'properties':['Panel_Fade','Panel_Tope','Blanco_Ini']})
    out['rb']=rb
    if out['compile'] and out['da']:
        out['saved']=T(AS+'save_assets',{'asset_paths':[PF+'/BP_PartituraV7_SC',PF+'/DA_PartituraV7']})[0]
    out['log']=LOG[:5]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
