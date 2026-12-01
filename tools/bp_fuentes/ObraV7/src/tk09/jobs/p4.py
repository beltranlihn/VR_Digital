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
# TK-10 fase 4: en V7_Hall ABIERTO, reemplaza BP_HallDirector_SC_C_0 por la hija (valores de Beltran + flechas), 4 TargetPoints, censo
LV='/Game/SoulCharger/ObraV7/Maps/V7_Hall'
P=LV+'.V7_Hall:PersistentLevel.'
OLD=P+'BP_HallDirector_SC_C_0'
SETS={"JourneyTime": 23.0, "OutTime": 8.0, "ExitTime": 7.0, "BrakeTime": 1.0, "TileLiftCm": 15.0, "TileGlowMax": 0.662, "TestFromStep": 6, "IntroHold": 17.0}
ARROWS={"StopInside": "(X=-450.527946,Y=0.000000,Z=76.970000)", "StopCard": "(X=396.451366,Y=0.000000,Z=76.970000)"}
TPS=[["hall_portal", 350.0, 180.0], ["hall_portal_walk", 200.0, 180.0], ["hall_portal_final", -350.0, 0.0], ["hall_portal_final_walk", -250.0, 0.0]]
def census():
    ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
    byc={}
    for a in (acts or []):
        r=rp(a)
        if 'V7_Hall.V7_Hall:' not in r: continue
        ok,cl=T(OT+'get_class',{'instance':{'refPath':r}})
        k=rp(cl).split('.')[-1]; byc[k]=byc.get(k,0)+1
    return byc
def fmt(v,ks,ns):
    return '('+','.join('%s=%.6f'%(n,float(v[k])) for k,n in zip(ks,ns))+')'
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    if LV not in str(cur): return {'err':'nivel actual '+str(cur)}
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if pie is not False: return {'err':'PIE'}
    out['antes']=census()
    ok,root=T(AT+'get_root_component',{'actor':{'refPath':OLD}})
    ok,xf=T(OT+'get_properties',{'instance':{'refPath':rp(root)},'properties':['relativeLocation','relativeRotation','relativeScale3D']})
    ok,tags=T(AT+'get_tags',{'actor':{'refPath':OLD}})
    ok,lab=T(AT+'get_label',{'actor':{'refPath':OLD}})
    out['old']={'xf':xf,'tags':tags,'label':lab}
    idt={'location':{'x':0.0,'y':0.0,'z':0.0},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1.0,'y':1.0,'z':1.0}}
    ok,new=T(SC+'add_to_scene_from_asset',{'asset_path':HF+'/BP_HallDirectorV7_SC','name':'BP_HallDirectorV7_SC_C_0','xform':idt})
    if not ok:
        out['log']=LOG[:6]; return out
    NEW=rp(new); out['new']=NEW
    x=json.loads(xf) if isinstance(xf,str) else xf
    ok,nroot=T(AT+'get_root_component',{'actor':{'refPath':NEW}})
    T(OT+'set_properties',{'instance':{'refPath':rp(nroot)},'values':json.dumps({'relativeLocation':fmt(x['relativeLocation'],'xyz','XYZ'),'relativeRotation':fmt(x['relativeRotation'],['pitch','yaw','roll'],['Pitch','Yaw','Roll']),'relativeScale3D':fmt(x['relativeScale3D'],'xyz','XYZ')})})
    fails=[k for k,v in SETS.items() if not T(OT+'set_properties',{'instance':{'refPath':NEW},'values':json.dumps({k:v})})[0]]
    for c,v in ARROWS.items():
        if not T(OT+'set_properties',{'instance':{'refPath':NEW+'.'+c},'values':json.dumps({'relativeLocation':v})})[0]: fails.append(c)
    ok,have=T(AT+'get_tags',{'actor':{'refPath':NEW}})
    for t in (tags or []):
        if t not in (have or []): T(AT+'add_tag',{'actor':{'refPath':NEW},'tag':str(t)})
    T(AT+'set_label',{'actor':{'refPath':NEW},'label':str(lab)})
    out['fails']=fails
    ok,rb=T(OT+'get_properties',{'instance':{'refPath':NEW},'properties':list(SETS.keys())})
    out['rb']=rb
    arb={}
    for c in ['StopStart','StopDoor','StopInside','StopFar','StopReturn','StopCard','StopExit']:
        ok,v=T(OT+'get_properties',{'instance':{'refPath':NEW+'.'+c},'properties':['relativeLocation','relativeRotation']})
        arb[c]=v
    out['arrows']=arb
    tpo=[]
    for tag,xx,yaw in TPS:
        ok,a=T(SC+'add_to_scene_from_class',{'actor_type':{'refPath':'/Script/Engine.TargetPoint'},'name':'TP_'+tag,'xform':idt})
        if not ok:
            tpo.append([tag,'fallo']); continue
        ok,r=T(AT+'get_root_component',{'actor':{'refPath':rp(a)}})
        T(OT+'set_properties',{'instance':{'refPath':rp(r)},'values':json.dumps({'relativeLocation':'(X=%.6f,Y=0.000000,Z=76.970000)'%xx,'relativeRotation':'(Pitch=0.000000,Yaw=%.6f,Roll=0.000000)'%yaw})})
        T(AT+'add_tag',{'actor':{'refPath':rp(a)},'tag':tag})
        T(AT+'set_label',{'actor':{'refPath':rp(a)},'label':'TP_'+tag})
        ok,v=T(OT+'get_properties',{'instance':{'refPath':rp(r)},'properties':['relativeLocation','relativeRotation']})
        tpo.append([tag,v])
    out['tps']=tpo
    out['remove_old']=T(SC+'remove_from_scene',{'actor':{'refPath':OLD}})[0]
    out['despues']=census()
    out['log']=LOG[:10]
    T(AS+'write_file',{'file_path':O+'tk10_fase4.json','content':json.dumps(out,indent=0)})
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
