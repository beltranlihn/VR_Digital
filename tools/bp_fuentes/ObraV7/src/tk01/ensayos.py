# ensayos.py (TK-01): en las 6 copias, los ensayos apuntan a DA_Partitura_V7 y a su LevelName nuevo. Lee antes y despues. No guarda.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
M='/Game/SoulCharger/ObraV7/Maps/'
DA='/Game/SoulCharger/ObraV7/Partitura/DA_Partitura_V7.DA_Partitura_V7'
CELLS=[('V7_Entering','BP_StageRunner_SC_C_0',True),('V7_Recognizing','BP_StageRunner_SC_C_0',True),('V7_Loving','BP_StageRunner_SC_C_0',True),
       ('V7_Attracting','BP_StageRunner_SC_C_0',True),('V7_Surrounding','BP_StageRunner_SC_C_0',True),('V7_Hall','BP_HallRunner_SC_C_0',False)]
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:200])
        return False, None
def run():
    try:
        out={}
        for lv,act,part in CELLS:
            ref=M+lv+'.'+lv+':PersistentLevel.'+act
            props=['LevelName','Partitura'] if part else ['LevelName']
            ok,a=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
            vals={'LevelName':lv}
            if part: vals['Partitura']={'refPath':DA}
            ok2,_=T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps(vals)})
            ok3,b=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
            out[lv]={'antes':a,'despues':b,'ok':ok2}
        out['err']=ERR
        T(AS+'write_file',{'file_path':O+'tk01_ensayos.json','content':json.dumps(out,indent=0)})
        return out
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:3]}
