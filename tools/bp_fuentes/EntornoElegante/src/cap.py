import json
EA='EditorToolset.EditorAppToolset.'
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
B='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoElegante/caps/'
ERRS=[]
V=__VIEWS__
def cnt():
    try:
        return len(execute_tool(SC+'find_actors',json.dumps({'name':'','tag':'','collision_channels':[]}))['returnValue'] or [])
    except BaseException:
        return -1
def run():
    out={'c0':cnt(),'ok':[]}
    try:
        lv=execute_tool(SC+'get_current_level',json.dumps({}))['returnValue']
        if 'Test_EntornoElegante' not in str(lv):
            return {'errores':['nivel '+str(lv)]}
        for nm,x,y,z,yaw,pitch in V:
            try:
                xf={'location':{'x':x,'y':y,'z':z},'rotation':{'pitch':pitch,'yaw':yaw,'roll':0},'scale':{'x':1,'y':1,'z':1}}
                execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'annotations':[],'bShowUI':False}))
                r=execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'annotations':[],'bShowUI':False}))['returnValue']
                execute_tool(AS+'write_file',json.dumps({'file_path':B+nm+'.txt','content':json.dumps(r)}))
                out['ok'].append(nm)
            except BaseException as e:
                ERRS.append(nm+' :: '+str(e)[:200])
    except BaseException as e:
        ERRS.append('run :: '+str(e)[:300])
    out['c1']=cnt(); out['errores']=ERRS
    return out
