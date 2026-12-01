import json
OT='editor_toolset.toolsets.object.ObjectTools.'
MT='editor_toolset.toolsets.material.MaterialTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OUT='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/b2_dust_expr.json'
M='/Game/SoulCharger/ObraV6/Materials/M_V6TravelDust_SC.M_V6TravelDust_SC'
LOG=[]
def T(n,p):
    try: return True,execute_tool(n,json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False,None
def run():
    res={}
    try:
        ok,ex=T(MT+'get_expressions',{'material_or_function':{'refPath':M}})
        for e in ex or []:
            r=e['refPath']; short=r.split(':')[-1]
            if 'Parameter' in short: props=['ParameterName','DefaultValue']
            elif 'Custom' in short: props=['Description','Desc','Inputs','AdditionalOutputs','OutputType']
            else: props=['Desc']
            ok,v=T(OT+'get_properties',{'instance':{'refPath':r},'properties':props})
            res[short]=v
        ok,v=T(OT+'get_properties',{'instance':{'refPath':M},'properties':['shadingModel','blendMode','twoSided','bDisableDepthTest','MaterialDomain']})
        res['_mat']=v
    except BaseException as e:
        res['err']=str(e)[:300]
    res['log']=LOG[:30]
    T(AS+'write_file',{'file_path':OUT,'content':json.dumps(res,indent=1)})
    return {'n':len(res),'err':res.get('err'),'nlog':len(LOG)}
