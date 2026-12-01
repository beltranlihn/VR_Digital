import json
# runner_b2.py (agente Unreal, B2): runner_compacto + coll/bounds/vis; parametros P_* puestos por quien lo ejecuta.
# runner_compacto.py - build_obrav6.py sin comentarios + ONLYF (lista de funciones a escribir en modo grafos; [] = todas).
# El agente Unreal lo pega en execute_tool_script con SPEC/DSL/OUT/MODE/ONLY/ONLYF puestos.
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
ST='editor_toolset.toolsets.scene.SceneTools.'
R0='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/'
NEUTRO='Test_QuestCtrl'
SPEC=R0+'src/corr1/spec_corr1.json'
DSL=R0+'src/corr1/dsl_corr1_dir.json'
OUT=R0+'out/corr1_cdo.json'
MODE='cdo'
ONLY=[]
ONLYF=[]
STRUCTS={'Vector':'/Script/CoreUObject.Vector','LinearColor':'/Script/CoreUObject.LinearColor','Rotator':'/Script/CoreUObject.Rotator'}
LOG=[]
def T(name,payload):
    try:
        return True,execute_tool(name,json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1]+' :: '+str(e)[:300]);return False,None
def rp(x): return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def nm(x): return x['name'] if isinstance(x,dict) and 'name' in x else str(x)
def read_json(path):
    ok,txt=T(AS+'read_file',{'file_path':path})
    if isinstance(txt,dict): txt=txt.get('content','')
    return json.loads(txt)
def asset_ok(ref):
    pkg=ref.split('.')[0]
    if pkg.startswith('/Script/') or pkg.startswith('/Engine/'): return True
    ok,ex=T(AS+'exists',{'path':pkg});return bool(ex)
def filtra(val,faltan):
    if isinstance(val,dict) and 'refPath' in val:
        if asset_ok(val['refPath']): return val
        faltan.append(val['refPath']);return None
    if isinstance(val,list):
        r=[filtra(x,faltan) for x in val];return [x for x in r if x is not None]
    return val
def cdo_mode(b):
    out={'ok':[],'fallan':[],'faltan_assets':[]};BPo={'refPath':b['path']+'.'+b['name']}
    ok,cdo=T(BT+'get_default_object',{'blueprint':BPo})
    if not ok: return {'err':'sin CDO'}
    cdor=rp(cdo)
    for k,val in b.get('cdo',{}).items():
        v2=filtra(val,out['faltan_assets'])
        if v2 is None: continue
        n0=len(LOG);ok,_=T(OT+'set_properties',{'instance':{'refPath':cdor},'values':json.dumps({k:v2})})
        (out['ok'] if ok and len(LOG)==n0 else out['fallan']).append(k)
    ok,chk=T(OT+'get_properties',{'instance':{'refPath':cdor},'properties':list(b.get('cdo',{}).keys())[:12]});out['canario_lectura']=str(chk)[:600]
    n0=len(LOG);ok,cr=T(BT+'compile_blueprint',{'blueprint':BPo});out['compile']=str(cr)[:300] if ok else LOG[n0:n0+2]
    return out
def run():
    res={'mode':MODE}
    try:
        ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
        if pie: res['err']='PIE corriendo';return res
        ok,lv=T(ST+'get_current_level',{});res['nivel']=str(lv)[:200]
        if MODE=='estructura' and NEUTRO not in str(lv): res['err']='canario: estructura sin '+NEUTRO;return res
        spec=read_json(SPEC)
        for b in [b for b in spec['bps'] if not ONLY or b['name'] in ONLY]: res[b['name']]=cdo_mode(b)
        ok,lv2=T(ST+'get_current_level',{});res['canario_nivel_igual']=str(lv2)==str(lv)
    except BaseException as e:
        res['err']=str(e)[:300]
    res['log']=LOG[:60]
    T(AS+'write_file',{'file_path':OUT,'content':json.dumps(res,indent=1)})
    return {k:(v if k in ('err','mode','nivel','canario_nivel_igual') else '...') for k,v in res.items()}
