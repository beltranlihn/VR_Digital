import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
OUT='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/corr1_read.json'
BP='/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC'
FN=['V6Run','V6Boot','V6VeilTick','V6TitleTick','V6IntroTitle','V6F03','V6F10','V6F11','V6F12','V6F13','V6DustTick','V6SoulOverVeil','V6LeadHome','V6CellLoad','V6CellUnload','V6StageRead','V6HudVanish','V6DebugJump','V6Mark','V6HideCell','V6SoulRest','V6SoulKeep','V6TpEye','V6F06','V6F08','V6F09','V6FlowHall']
LOG=[]
def T(n,p):
    try: return True,execute_tool(n,json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False,None
def run():
    res={}
    try:
        for f in FN:
            ok,v=T(BT+'read_graph_dsl',{'graph':{'refPath':BP+':'+f}})
            res[f]=v
        for cdo in ['/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.Default__BP_ObraV6_SC_C','/Game/SoulCharger/Obra/Blueprints/BP_Obra_SC.Default__BP_Obra_SC_C']:
            ok,cs=T(AT+'get_components',{'actor':{'refPath':cdo}})
            for c in cs or []:
                r=c['refPath'] if isinstance(c,dict) else str(c)
                nm=r.split('.')[-1]
                if 'Veil' in nm or 'Title' in nm:
                    ok,v=T(OT+'get_properties',{'instance':{'refPath':r},'properties':['StaticMesh','OverrideMaterials','RelativeScale3D','RelativeLocation','bAbsoluteLocation','bAbsoluteRotation','TranslucencySortPriority','bHiddenInGame','bVisible','AttachParent']})
                    res['C '+r]=v
    except BaseException as e: res['err']=str(e)[:300]
    res['log']=LOG[:30]
    T(AS+'write_file',{'file_path':OUT,'content':json.dumps(res,indent=1)})
    return {'n':len(res),'err':res.get('err'),'nlog':len(LOG)}
