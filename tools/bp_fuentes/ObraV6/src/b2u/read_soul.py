import json
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OUT='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/b2_soul_comps.json'
LOG=[]
def T(n,p):
    try: return True,execute_tool(n,json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False,None
def run():
    res={}
    try:
        for cdo in ['/Game/SoulCharger/ObraV6/Blueprints/BP_SoulV6_SC.Default__BP_SoulV6_SC_C','/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.Default__BP_ObraV6_SC_C']:
            ok,cs=T(AT+'get_components',{'actor':{'refPath':cdo}})
            for c in cs or []:
                r=c['refPath']
                ok,v=T(OT+'get_properties',{'instance':{'refPath':r},'properties':['TranslucencySortPriority','OverrideMaterials','bHiddenInGame','bVisible']})
                res[r.split(':')[-1]]=v
        mats=set()
        for k,v in res.items():
            try:
                d=json.loads(v) if isinstance(v,str) else v
                for m in d.get('OverrideMaterials') or []:
                    if m: mats.add(m['refPath'] if isinstance(m,dict) else str(m))
            except BaseException: pass
        for m in mats:
            ok,v=T(OT+'get_properties',{'instance':{'refPath':m},'properties':['blendMode','bDisableDepthTest']})
            res['MAT '+m]=v
    except BaseException as e:
        res['err']=str(e)[:300]
    res['log']=LOG[:30]
    T(AS+'write_file',{'file_path':OUT,'content':json.dumps(res,indent=1)})
    return {'n':len(res),'err':res.get('err'),'nlog':len(LOG)}
