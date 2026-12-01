import json, time
EA='EditorToolset.EditorAppToolset.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
B='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoElegante/reel/'
INS={'refPath':'/Game/SoulCharger/EntornoElegante/Maps/Test_EntornoElegante.Test_EntornoElegante:PersistentLevel.BP_EntornoElegante_SC_C_0'}
A0, A1 = __A0__, __A1__
ERRS=[]
def run():
    out={'ok':0}
    t0=time.time()
    try:
        lv=execute_tool(SC+'get_current_level',json.dumps({}))['returnValue']
        if 'Test_EntornoElegante' not in str(lv): return {'err':'nivel '+str(lv)}
        fr=json.loads(execute_tool(AS+'read_file',json.dumps({'file_path':B+'frames.json'}))['returnValue'])
        execute_tool(OT+'set_properties',json.dumps({'instance':INS,'values':json.dumps({'bFreezeTime':True})}))
        for f,yaw,tt in fr[A0:A1]:
            try:
                execute_tool(OT+'set_properties',json.dumps({'instance':INS,'values':json.dumps({'frozenT':tt})}))
                xf={'location':{'x':0,'y':0,'z':120},'rotation':{'pitch':-3,'yaw':yaw,'roll':0},'scale':{'x':1,'y':1,'z':1}}
                execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'annotations':[],'bShowUI':False}))
                r=execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'annotations':[],'bShowUI':False}))['returnValue']
                execute_tool(AS+'write_file',json.dumps({'file_path':B+'f%04d.txt'%f,'content':json.dumps(r)}))
                out['ok']+=1
            except BaseException as e:
                ERRS.append(str(f)+' :: '+str(e)[:200])
    except BaseException as e:
        ERRS.append('run :: '+str(e)[:300])
    out['s']=round(time.time()-t0,1); out['errores']=ERRS[:5]
    return out
