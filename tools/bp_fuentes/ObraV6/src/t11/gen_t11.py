# Genera los dos scripts MCP de T11 desde tools/unreal/partitura_v6_def.py (patron de gen_partitura_da.py).
import json, ast, sys, os
sys.path.insert(0, r"C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/tools/unreal")
from partitura_v6_def import P
HERE=os.path.dirname(os.path.abspath(__file__))
VARS=[[n, ('a' if t!='f' else 'f'), c] for (n,t,v,c,d) in P]
VALS={n:v for (n,t,v,c,d) in P}
HDR='''import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
DT='editor_toolset.toolsets.data_asset.DataAssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
FOLDER='/Game/SoulCharger/ObraV6/Partitura'
BP=FOLDER+'/BP_PartituraV6_SC.BP_PartituraV6_SC'
CDO=FOLDER+'/BP_PartituraV6_SC.Default__BP_PartituraV6_SC_C'
DA=FOLDER+'/DA_Partitura_V6.DA_Partitura_V6'
LOG=[]
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None
'''
A=HDR+'''VARS=%s
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    out['nivel']=cur
    if str(cur)!='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl':
        return {'err':'nivel no neutro: '+str(cur)}
    ok, ex = T(AS+'exists', {'path': FOLDER+'/BP_PartituraV6_SC'})
    if not ex:
        out['create']=T(BT+'create', {'folder_path':FOLDER,'asset_name':'BP_PartituraV6_SC','asset_type':{'refPath':'/Script/Engine.PrimaryDataAsset'}})[0]
    ok, vs = T(BT+'list_variables', {'blueprint':{'refPath':BP}})
    have=json.dumps(vs)
    added=0
    for (n,t,c) in VARS:
        if ('"'+n+'"') not in have:
            if t=='a':
                T(BT+'add_variable', {'blueprint':{'refPath':BP},'name':n,'type_name':'float','container_type':'Array'})
            else:
                T(BT+'add_variable', {'blueprint':{'refPath':BP},'name':n,'type_name':'float'})
            added+=1
        T(BT+'set_variable_category', {'blueprint':{'refPath':BP},'variable_name':n,'category':c})
        T(BT+'set_variable_instance_editable', {'blueprint':{'refPath':BP},'variable_name':n,'instance_editable':True})
    out['added']=added
    n0=len(LOG)
    T(BT+'compile_blueprint', {'blueprint':{'refPath':BP}})
    out['compiled']=len(LOG)==n0
    out['saved']=T(AS+'save_assets', {'asset_paths':[FOLDER+'/BP_PartituraV6_SC']})[0]
    ok, vs2 = T(BT+'list_variables', {'blueprint':{'refPath':BP}})
    out['nvars']=len(vs2) if isinstance(vs2,list) else str(vs2)[:200]
    out['log']=LOG[:10]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
''' % (json.dumps(VARS),)
B=HDR+'''VALS=%s
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    if str(cur)!='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl':
        return {'err':'nivel no neutro: '+str(cur)}
    out['cdo']=T(OT+'set_properties', {'instance':{'refPath':CDO},'values':json.dumps(VALS)})[0]
    n0=len(LOG)
    T(BT+'compile_blueprint', {'blueprint':{'refPath':BP}})
    out['compiled']=len(LOG)==n0
    ok, ex2 = T(AS+'exists', {'path': FOLDER+'/DA_Partitura_V6'})
    if not ex2:
        out['da']=T(DT+'create', {'folder_path':FOLDER,'asset_name':'DA_Partitura_V6','asset_type':{'refPath':BP+'_C'}})[0]
    out['da_set']=T(OT+'set_properties', {'instance':{'refPath':DA},'values':json.dumps(VALS)})[0]
    out['saved']=T(AS+'save_assets', {'asset_paths':[FOLDER+'/BP_PartituraV6_SC', FOLDER+'/DA_Partitura_V6']})[0]
    names=list(VALS.keys())
    rb={}
    for i in range(0,len(names),30):
        ok,v=T(OT+'get_properties', {'instance':{'refPath':DA},'properties':names[i:i+30]})
        if ok: rb.update(json.loads(v))
    bad=[n for n in names if (n not in rb) or json.dumps(rb[n])!=json.dumps(VALS[n]) and not (isinstance(VALS[n],float) and abs(float(rb[n])-VALS[n])<1e-4)]
    out['leidas']=len(rb); out['distintas']=bad[:20]
    T(AS+'write_file',{'file_path':'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/t11_readback.json','content':json.dumps(rb,indent=0)})
    out['log']=LOG[:10]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
''' % (json.dumps(VALS),)
for nm,s in (('t11a.py',A),('t11b.py',B)):
    ast.parse(s); open(os.path.join(HERE,nm),'w',encoding='utf-8').write(s)
    open(os.path.join(HERE,nm+'.json'),'w',encoding='utf-8').write(json.dumps({'script':s}))
print(len(A),len(B))
