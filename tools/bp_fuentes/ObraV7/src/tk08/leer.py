# leer.py (TK-08, INT): SOLO LECTURA. Vuelca grafos vivos a ObraV7/out/tk08_<BP>_<grafo>.dsl. Nunca guarda.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
BPS={
 'Hall':('/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC',['HallSpawnBell','HallTickLead','HallEnterIntro','HallEnterReturn','HallEnterExit','HallDoor','HallTickDoors','HallTickWalk','HallTickTouch','EventGraph']),
 'Lights':('/Game/SoulCharger/Hall/Blueprints/BP_HallLights_SC.BP_HallLights_SC',['PushMPC']),
 'ObraV7':('/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC',['ShareAnswer','SharePickStep','ShareWalkCheck','ShareSwim','FlowConst','EnterStage','RunObra','CreditsStep','HallExitEarly','HallCutWalk']),
}
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:160])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
HALLP='/Game/SoulCharger/ObraV7/Maps/V7_Hall.V7_Hall:PersistentLevel.'
PERP='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.'
HALL_ACT=["WorldSettings_1", "Brush_1", "PlayerStart_0", "StaticMeshActor_1", "StaticMeshActor_2", "StaticMeshActor_3", "StaticMeshActor_4", "StaticMeshActor_5", "BP_LightShaft_SC_C_0", "StaticMeshActor_6", "NiagaraActor_0", "NiagaraActor_1", "StaticMeshActor_7", "BP_HallLights_SC_C_0", "BP_BioHub_C_0", "BP_FaceAnchor_SC_C_0", "TargetPoint_0", "BP_ChargeTest_SC_C_0", "TargetPoint_1", "TargetPoint_2", "TargetPoint_3", "BP_SoulPicker_SC_C_0", "TargetPoint_4", "BP_HallFog_SC_C_0", "BP_HallTitle_SC_C_1", "BP_HallTitle_SC_C_0", "BP_HallGlow_SC_C_0", "BP_ProtoSoul_SC_C_4", "BP_ProtoSoul_SC_C_0", "BP_ProtoSoul_SC_C_1", "BP_ProtoSoul_SC_C_2", "BP_ProtoSoul_SC_C_3", "NiagaraActor_2", "NiagaraActor_3", "NiagaraActor_4", "BP_HallAmbience_SC_C_0", "TargetPoint_5", "BP_Alma_SC_C_0", "BP_BellArt_SC_C_0", "BP_BioSensorArt_SC_C_0", "BP_IntroTitle_SC_C_0", "BP_SensorOrb_SC_C_0", "BP_HallRunner_SC_C_0", "BP_HallDirector_SC_C_0", "BP_GhostPlayer_SC_C_0", "BP_GhostPlayer_SC_C_1", "BP_GhostPlayer_SC_C_2", "BP_SoulHUD3D_SC_C_1", "BuoyancyManager_0", "DefaultPhysicsVolume_0", "GameplayDebuggerPlayerManager_0", "ChaosDebugDrawActor", "BP_ChargeSoul_SC_C_0", "BP_HUDArt_SC_C_0", "BP_HUDSister_SC_C_0", "BP_HUDRingSoul_SC_C_0", "AbstractNavData-Default"]
PER_ACT=["WorldSettings_1", "Brush_1", "PlayerStart_0", "TargetPoint_0", "TargetPoint_1", "BP_FaceAnchor_SC_C_0", "TargetPoint_2", "StaticMeshActor_0", "StaticMeshActor_1", "StaticMeshActor_2", "StaticMeshActor_3", "StaticMeshActor_4", "StaticMeshActor_5", "StaticMeshActor_6", "StaticMeshActor_7", "StaticMeshActor_8", "StaticMeshActor_9", "StaticMeshActor_10", "StaticMeshActor_11", "StaticMeshActor_12", "StaticMeshActor_13", "StaticMeshActor_14", "StaticMeshActor_15", "StaticMeshActor_16", "StaticMeshActor_17", "StaticMeshActor_18", "StaticMeshActor_19", "StaticMeshActor_20", "StaticMeshActor_21", "StaticMeshActor_22", "StaticMeshActor_23", "StaticMeshActor_24", "StaticMeshActor_25", "StaticMeshActor_26", "StaticMeshActor_27", "StaticMeshActor_28", "StaticMeshActor_29", "BP_SoulFish_SC_C_0", "TargetPoint_3", "TargetPoint_4", "TargetPoint_5", "TargetPoint_6", "BP_Alma_SC_C_0", "BP_Credits_SC_C_0", "BP_ChargeFx_SC_C_0", "BP_UserTool_SC_C_0", "BP_JourneyContent_SC_C_0", "BP_ResultsArt_SC_C_0", "BP_ShareButton_SC_C_0", "BP_ShareButton_SC_C_1", "BP_SoulHUD3D_SC_C_0", "BP_Disclaimer_SC_C_0", "BuoyancyManager_0", "DefaultPhysicsVolume_0", "GameplayDebuggerPlayerManager_0", "ChaosDebugDrawActor", "BP_ChargeSoul_SC_C_0", "BP_ChargeSoul_SC_C_1", "BP_HUDArt_SC_C_0", "BP_HUDSister_SC_C_0", "RingSoul_GEN_VARIABLE_BP_HUDRingSoul_SC_C_CAT_0", "AbstractNavData-Default", "BP_ObraV7_SC_C_0", "BP_ObraMarcaV7_SC_C_0"]
LIGHTS=["BP_HallLights_SC_C_0"]
HD=["BP_HallDirector_SC_C_0"]
CDOH='/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.Default__BP_HallDirector_SC_C'
def names(sch):
    if isinstance(sch,str):
        try: sch=json.loads(sch)
        except BaseException: return []
    if isinstance(sch,dict):
        if 'properties' in sch and isinstance(sch['properties'],dict): return list(sch['properties'].keys())
        return list(sch.keys())
    return []
def extras():
    r={}
    # F-2: FadeSeconds de las luces en V7_Hall (y en Test_Hall, el origen)
    for L in LIGHTS:
        ok,v=T(OT+'get_properties',{'instance':{'refPath':HALLP+L},'properties':['FadeSeconds','AutoOnDelay','bStartDark','Shaft']})
        ok2,v2=T(OT+'get_properties',{'instance':{'refPath':'/Game/SoulCharger/Hall/Maps/Test_Hall.Test_Hall:PersistentLevel.'+L},'properties':['FadeSeconds']})
        r['lights_'+L]={'V7_Hall':v,'Test_Hall':v2}
    # F-3a: overrides de componentes del director del Hall (instancia vs CDO del padre)
    comps={}
    for h in HD:
        ok,sch=T(OT+'list_properties',{'instance':{'refPath':HALLP+h}})
        nm=names(sch)
        allv={}
        for n in nm:
            ok,v=T(OT+'get_properties',{'instance':{'refPath':HALLP+h},'properties':[n]})
            if ok: allv[n]=v
        cdo={}
        for n in nm:
            ok,v=T(OT+'get_properties',{'instance':{'refPath':CDOH},'properties':[n]})
            if ok: cdo[n]=v
        T(AS+'write_file',{'file_path':O+'tk08_halldir_vals.json','content':json.dumps({'inst':allv,'cdo':cdo},indent=0)})
        for c in ['DefaultSceneRoot','StopStart','StopDoor','StopInside','StopFar','StopReturn','StopCard','StopExit']:
            ok,cp=T(OT+'get_properties',{'instance':{'refPath':HALLP+h+'.'+c},'properties':['relativeLocation','relativeRotation','relativeScale3D']})
            ok2,cc=T(OT+'get_properties',{'instance':{'refPath':CDOH.replace('Default__BP_HallDirector_SC_C','BP_HallDirector_SC_C:'+c+'_GEN_VARIABLE')},'properties':['relativeLocation','relativeRotation','relativeScale3D']})
            comps[h+'.'+c]={'inst':cp,'cdo_template':cc}
    r['comps']=comps
    # F-3b: quien referencia al director del Hall (todas las props de cada actor de V7_Hall y del persistente)
    refs=[]
    for base,acts in [(HALLP,HALL_ACT),(PERP,PER_ACT)]:
        for a in acts:
            ok,sch=T(OT+'list_properties',{'instance':{'refPath':base+a}})
            nm=names(sch)
            if not nm: continue
            n0=len(ERR)
            ok,v=T(OT+'get_properties',{'instance':{'refPath':base+a},'properties':nm})
            txt=str(v) if ok else ''
            if not ok:
                del ERR[n0:]
                parts=[]
                for n in nm:
                    try:
                        parts.append(str(execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':base+a},'properties':[n]}))['returnValue']))
                    except BaseException:
                        pass
                txt=' '.join(parts)
            if 'BP_HallDirector_SC_C_0' in txt and a not in HD:
                refs.append(base.split('.')[0].split('/')[-1]+':'+a)
    r['refs_al_director_del_hall']=refs
    return r
def run():
    try:
        out={}
        for tag,(bp,graphs) in BPS.items():
            ok,gl=T(BT+'list_graphs',{'blueprint':{'refPath':bp}})
            names=[rp(g).split(':')[-1] for g in (gl or [])]
            T(AS+'write_file',{'file_path':O+'tk08_'+tag+'__graphs.json','content':json.dumps(names)})
            got={}
            for g in graphs:
                if g not in names:
                    got[g]='NO EXISTE'
                    continue
                ok,d=T(BT+'read_graph_dsl',{'graph':{'refPath':bp+':'+g}})
                if ok:
                    T(AS+'write_file',{'file_path':O+'tk08_'+tag+'_'+g+'.dsl','content':str(d)})
                    got[g]=len(str(d))
                else:
                    got[g]='ERROR'
            out[tag]=got
        try:
            out['extras']=extras()
        except BaseException as e:
            out['extras_fatal']=str(e)[:200]
        out['err']=ERR[:6]
        T(AS+'write_file',{'file_path':O+'tk08_resumen.json','content':json.dumps(out,indent=0)})
        return out
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:3]}
