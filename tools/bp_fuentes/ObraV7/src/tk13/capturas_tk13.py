# capturas_tk13.py (TK-13): capturas del editor (V7_Hall abierto, sin PIE). REV C13-2: el portal de frente desde StopInside y
# desde StopCard. Mueve el portal al TP final para la 2.a y lo devuelve. Escribe out/caps/tk13_<k>.txt (base64 de PNG).
import json
EA='EditorToolset.EditorAppToolset.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
DIR='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/caps/'
P='/Game/SoulCharger/ObraV7/Maps/V7_Hall.V7_Hall:PersistentLevel.'
EYE=76.97+120.0
VIEWS=[('0_puerta_desde_stopdoor',-1080.0,0.0,0.0,None),('1_hall2_desde_stopinside',-450.53,0.0,0.0,None),
       ('2_portal_inicio_desde_stopinside',-450.53,0.0,0.0,(350.0,180.0)),('3_portal_final_desde_stopcard',396.45,0.0,180.0,(-350.0,0.0))]
def cap(name,x,y,yaw):
    xf={'location':{'x':x,'y':y,'z':EYE},'rotation':{'pitch':0.0,'yaw':yaw,'roll':0.0},'scale':{'x':1,'y':1,'z':1}}
    execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'annotations':[],'bShowUI':False}))
    r=execute_tool(EA+'CaptureViewport',json.dumps({'captureTransform':xf,'annotations':[],'bShowUI':False}))['returnValue']
    execute_tool(AS+'write_file',json.dumps({'file_path':DIR+'tk13_'+name+'.txt','content':json.dumps(r)}))
def run():
    out=[]
    try:
        root=execute_tool(AT+'get_root_component',json.dumps({'actor':{'refPath':P+'BP_PortalV7_SC_C_0'}}))['returnValue']
        rr=root['refPath'] if isinstance(root,dict) else str(root)
        for name,x,y,yaw,por in VIEWS:
            if por:
                execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':rr},'values':json.dumps({'relativeLocation':'(X=%.6f,Y=0.000000,Z=76.970000)'%por[0],'relativeRotation':'(Pitch=0.000000,Yaw=%.6f,Roll=0.000000)'%por[1]})}))
            cap(name,x,y,yaw)
            out.append(name)
        execute_tool(OT+'set_properties',json.dumps({'instance':{'refPath':rr},'values':json.dumps({'relativeLocation':'(X=350.000000,Y=0.000000,Z=76.970000)','relativeRotation':'(Pitch=0.000000,Yaw=180.000000,Roll=0.000000)'})}))
        return {'ok':out}
    except BaseException as e:
        return {'err':str(e)[:300],'ok':out}
