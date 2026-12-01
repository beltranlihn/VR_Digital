import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
OUT='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/'
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:300])
        return False, None
def G(ref, props):
    ok,v=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
    return v
def run():
    try:
        out={}
        ok,cur=T(SC+'get_current_level',{})
        out['canario_antes']=cur
        runners={}
        for k,lv in [(0,'/Game/SoulCharger/Mechanics/Breath/Maps/Test_Breath'),(1,'/Game/SoulCharger/Mechanics/Heart/Maps/Test_Heart'),(2,'/Game/SoulCharger/Mechanics/Mind/Maps/Test_Mind'),(3,'/Game/SoulCharger/Mechanics/Sequencer/Maps/Test_Sequencer'),(4,'/Game/SoulCharger/Mechanics/Draw/Maps/Test_Draw')]:
            nm=lv.split('/')[-1]
            runners[k]=G(lv+'.'+nm+':PersistentLevel.BP_StageRunner_SC_C_0',['CTop','CHor'])
        runners['hall']=G('/Game/SoulCharger/Hall/Maps/Test_Hall.Test_Hall:PersistentLevel.BP_HallRunner_SC_C_0',['CTop','CHor'])
        out['runners']=runners
        ob='/Game/SoulCharger/Obra/L_SoulCharger_Obra.L_SoulCharger_Obra:PersistentLevel.BP_Obra_SC_C_0'
        out['obra_inst']=G(ob,['StageCols','CavNames','CTops','CHors'])
        out['obra_cdo']=G('/Game/SoulCharger/Obra/Blueprints/BP_Obra_SC.Default__BP_Obra_SC_C',['StageCols','CavNames','CTops','CHors'])
        ok,gr=T(BT+'list_graphs',{'blueprint':{'refPath':'/Game/SoulCharger/Obra/Blueprints/BP_Obra_SC.BP_Obra_SC'}})
        T(AS+'write_file',{'file_path':OUT+'t01_obra_graphs.json','content':json.dumps(gr)})
        aw='/Game/SoulCharger/Mechanics/Harp/Maps/Test_Attract_ContraluzV4.Test_Attract_ContraluzV4:PersistentLevel.'
        out['attractworld']=G(aw+'BP_AttractWorld_SC_C_0',['StageTime','EndHold','StartDelay','CodaFrom','CodaTo','TorFrom','TorTo','Mode','MsaaStage','EyePos'])
        hx={}
        for h in ['BP_Harp_SC_C_0','BP_Harp_SC_C_1']:
            ok,t=T(AT+'get_actor_transform',{'actor':{'refPath':aw+h}})
            ok2,lb=T(AT+'get_label',{'actor':{'refPath':aw+h}})
            ok3,hid=T(OT+'get_properties',{'instance':{'refPath':aw+h},'properties':['bHidden','InstrumentType']})
            hx[h]={'xf':t,'label':lb,'p':hid}
        out['harps']=hx
        out['err']=ERR
        T(AS+'write_file',{'file_path':OUT+'t01b.json','content':json.dumps(out,indent=1)})
        return {'ok':True,'nerr':len(ERR)}
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:5]}
