# tk26_cap.py (TK-26 C): con PIE corriendo, captura desde la raiz del pawn (como la foto de QA de PIE de escritorio) y a la
# altura de ojo; escribe out/caps/tk26_<TAG>_<k>.txt (base64). Lee Phase/PT/bGhostsOn del director en PIE.
import json
EA='EditorToolset.EditorAppToolset.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
DIR='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/'
D='/Game/SoulCharger/ObraV7/UEDPIE_0_L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
TAG='on'
VIEWS=[('raiz',-450.53,76.97),('ojo',-450.53,196.97)]
def run():
    out={}
    try:
        out['p']=execute_tool(OT+'get_properties',json.dumps({'instance':{'refPath':D},'properties':['Phase','PT','bGhostsOn']}))['returnValue']
        for k,x,z in VIEWS:
            xf={'location':{'x':x,'y':0.0,'z':z},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1,'y':1,'z':1}}
            execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'bShowUI':False}))
            r=execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'bShowUI':False}))['returnValue']
            execute_tool(AS+'write_file',json.dumps({'file_path':DIR+'tk26_'+TAG+'_'+k+'.txt','content':json.dumps(r)}))
            out[k]=len(json.dumps(r))
    except BaseException as e:
        out['err']=str(e)[:300]
    return out
