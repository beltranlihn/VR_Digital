# tk26_estrellas.py (INT, TK-26 parte B): con L_SoulCharger_V7 ABIERTO. Las estrellas de creditos (tag CreditStar) pasan de
# MI_CreditStar_k a MI_CreditStarV7_k (mate, D29), estrella por estrella segun la k que tiene hoy. Anota lo anterior. No guarda.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LV='/Game/SoulCharger/ObraV7/L_SoulCharger_V7'
NUEVA='/Game/SoulCharger/ObraV7/Materials/ProtoSoul/MI_CreditStarV7_%d.MI_CreditStarV7_%d'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def G(ref,props):
    ok,v=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
    try: return json.loads(v) if isinstance(v,str) else (v or {})
    except BaseException: return {}
def run():
  try:
    out={'estrellas':[]}
    ok,cur=T(SC+'get_current_level',{})
    if LV not in str(cur): return {'err':'nivel actual '+str(cur)}
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if pie is not False: return {'err':'PIE'}
    ok,acts=T(SC+'find_actors',{'name':'','tag':'CreditStar','collision_channels':[]})
    acts=[rp(a) for a in (acts or []) if 'L_SoulCharger_V7.L_SoulCharger_V7:' in rp(a)]
    out['n']=len(acts)
    for a in acts:
        c=a+'.StaticMeshComponent0'
        antes=G(c,['overrideMaterials'])
        s=json.dumps(antes)
        k=None
        for i in range(5):
            if ('MI_CreditStar_%d' % i) in s: k=i
        row={'estrella':a.split('.')[-1],'antes':antes,'k':k}
        if k is not None:
            row['set']=T(OT+'set_properties',{'instance':{'refPath':c},'values':json.dumps({'overrideMaterials':[{'refPath':NUEVA % (k,k)}]})})[0]
            row['despues']=G(c,['overrideMaterials'])
        out['estrellas'].append(row)
    out['ok']=out['n']>0 and all(('MI_CreditStarV7_' in json.dumps(r['despues'])) for r in out['estrellas'] if 'despues' in r) and all(r['k'] is not None for r in out['estrellas'])
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'tk26_estrellas.json','content':json.dumps(out,indent=0)})
    return {'ok':out['ok'],'n':out['n'],'sin_k':[r['estrella'] for r in out['estrellas'] if r['k'] is None],'log':LOG[:3]}
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
