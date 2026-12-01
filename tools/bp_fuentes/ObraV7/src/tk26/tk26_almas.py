# tk26_almas.py (INT, TK-26 parte A): con V7_Hall ABIERTO. Body de las 5 almas del Hall -> M_ProtoSoulV7_SC (override de instancia).
# Anota lo anterior. No guarda.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LV='/Game/SoulCharger/ObraV7/Maps/V7_Hall'
P=LV+'.V7_Hall:PersistentLevel.'
MAT='/Game/SoulCharger/ObraV7/Materials/ProtoSoul/M_ProtoSoulV7_SC.M_ProtoSoulV7_SC'
ALMAS=['BP_ProtoSoul_SC_C_0','BP_ProtoSoul_SC_C_1','BP_ProtoSoul_SC_C_2','BP_ProtoSoul_SC_C_3','BP_ProtoSoul_SC_C_4']
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def G(ref,props):
    ok,v=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
    try: return json.loads(v) if isinstance(v,str) else (v or {})
    except BaseException: return {}
def run():
  try:
    out={'almas':[]}
    ok,cur=T(SC+'get_current_level',{})
    if LV not in str(cur): return {'err':'nivel actual '+str(cur)}
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if pie is not False: return {'err':'PIE'}
    for a in ALMAS:
        b=P+a+'.Body'
        antes=G(b,['overrideMaterials','staticMesh'])
        ok=T(OT+'set_properties',{'instance':{'refPath':b},'values':json.dumps({'overrideMaterials':[{'refPath':MAT}]})})[0]
        despues=G(b,['overrideMaterials'])
        out['almas'].append({'alma':a,'antes':antes,'set':ok,'despues':despues})
    out['ok']=all('M_ProtoSoulV7_SC' in json.dumps(x['despues']) for x in out['almas'])
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'tk26_almas.json','content':json.dumps(out,indent=0)})
    return {'ok':out['ok'],'n':len(out['almas']),'log':LOG[:3]}
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
