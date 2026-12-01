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
SPEC=R0+'src/b2/spec_b2.json'
DSL=R0+'src/b2/b2_dsl.json'
OUT=R0+'out/10_b2_grafos_resultados.json'
MODE='grafos'
ONLY=['BP_ResultsV6_SC']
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
def clear(g):
    ok,ns=T(BT+'find_nodes',{'graph':{'refPath':g},'title':''})
    for n in (ns or []):
        r=rp(n)
        if 'FunctionEntry' not in r and 'FunctionResult' not in r: T(BT+'delete_node',{'node':{'refPath':r}})
def grafos(d):
    BP=d['bp'];wr={}
    for n in d['order']:
        if ONLYF and n not in ONLYF: continue
        clear(BP+':'+n);n0=len(LOG)
        ok,w=T(BT+'write_graph_dsl',{'graph':{'refPath':BP+':'+n},'code':d['codes'][n]})
        wr[n]='ok' if ok and len(LOG)==n0 else LOG[n0:n0+1]
    if d.get('evg') and (not ONLYF or 'EventGraph' in ONLYF):
        clear(BP+':EventGraph');n0=len(LOG)
        ok,w=T(BT+'write_graph_dsl',{'graph':{'refPath':BP+':EventGraph'},'code':d['evg']})
        wr['EventGraph']='ok' if ok and len(LOG)==n0 else LOG[n0:n0+1]
    n0=len(LOG);ok,c=T(BT+'compile_blueprint',{'blueprint':{'refPath':BP}})
    return {'writes':wr,'fallaron':[k for k,v in wr.items() if v!='ok'],'compile':str(c)[:1500] if ok else LOG[n0:n0+3]}
def run():
    res={'mode':MODE}
    try:
        ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
        if pie: res['err']='PIE corriendo';return res
        ok,lv=T(ST+'get_current_level',{});res['nivel']=str(lv)[:200]
        if MODE=='estructura' and NEUTRO not in str(lv): res['err']='canario: estructura sin '+NEUTRO;return res
        dd=read_json(DSL)
        for d in dd['bps']:
            bn=d['bp'].split('.')[-1]
            if not ONLY or bn in ONLY: res[bn]=grafos(d)
        ok,lv2=T(ST+'get_current_level',{});res['canario_nivel_igual']=str(lv2)==str(lv)
    except BaseException as e:
        res['err']=str(e)[:300]
    res['log']=LOG[:60]
    T(AS+'write_file',{'file_path':OUT,'content':json.dumps(res,indent=1)})
    return {k:(v if k in ('err','mode','nivel','canario_nivel_igual') else '...') for k,v in res.items()}
