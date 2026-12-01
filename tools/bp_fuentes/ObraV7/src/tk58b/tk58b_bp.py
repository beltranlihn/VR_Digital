# tk58b_bp.py (INT, TK-58b). BP_MindClaro_SC: cabeza comun (HeadCm + UseHeadCm en BeginPlay), perillas del flujo de MAT
# (5-Avance, escritas a las 7 capas cada cuadro) y motas (opacidad x ActMotes; cubo de las cercanas). UNA fase por llamada,
# idempotente, sin PIE, < 60 s, Test_QuestCtrl abierto. Return plano (regla 4).
#  'sonda' : find_node_types de los nodos nuevos en un grafo temporal (borrado). No deja nada.
#  'vars'  : FlowMix 1, FlowAmtCm 30, FlowSize 0.8, FlowSpeed 1, FlowTone 0.25 (5-Avance) + MotasCercaCuboCm 300 (7-Motas).
#  'grafos': MCHead (nueva), MCBoot (+MCHead), MCWriteMasas (+5 Flow*), MCMotes (+LayerA near/mid x k). Vacia y escribe.
import json
FASE='sonda'
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk58b/dsl/'
F='/Game/SoulCharger/ObraV7/Blueprints'
N='BP_MindClaro_SC'
BPR=F+'/'+N+'.'+N
VARS=[('FlowMix','float','5-Avance',1.0),('FlowAmtCm','float','5-Avance',30.0),('FlowSize','float','5-Avance',0.8),
      ('FlowSpeed','float','5-Avance',1.0),('FlowTone','float','5-Avance',0.25),('MotasCercaCuboCm','float','7-Motas',300.0)]
FUNCS=['MCHead','MCBoot','MCWriteMasas','MCMotes']
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def txt(t): return t if isinstance(t,str) else (t['content'] if isinstance(t,dict) and 'content' in t else None)
def compilar():
    n=len(LOG); T(BT+'compile_blueprint',{'blueprint':{'refPath':BPR}}); return len(LOG)==n
def guardar(): return T(AS+'save_assets',{'asset_paths':[F+'/'+N]})[0]
def vaciar(G):
    ok,ns=T(BT+'find_nodes',{'graph':G,'title':''}); k=0
    for n in (ns or []):
        if 'FunctionEntry' in rp(n): continue
        if T(BT+'delete_node',{'node':n})[0]: k+=1
    return k
def _run():
    out={'fase':FASE}
    ok,cur=T(SC+'get_current_level',{}); ok,pie=T(EA+'IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE','cur':str(cur)}
    B={'refPath':BPR}
    if FASE=='sonda':
        T(BT+'add_function_graph',{'blueprint':B,'graph_name':'MCSonda'})
        G={'refPath':BPR+':MCSonda'}
        for f in ['SetVectorParameterValueonMaterials','GetActorLocation','BPFluidMediumSC|GetMotesNear','BPFluidMediumSC|GetNearAlpha','BPFluidMediumSC|GetMidSize']:
            ok,ft=T(BT+'find_node_types',{'graph':G,'type_id_filter':f,'context_pins':[]})
            out['t_'+f.split('|')[-1]]=json.dumps(ft)[:400]
        T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'MCSonda'})
        compilar()
    elif FASE=='vars':
        ok,vs=T(BT+'list_variables',{'blueprint':B}); have=json.dumps(vs)
        for n,ty,cat,d in VARS:
            if '"'+n+'"' not in have: T(BT+'add_variable',{'blueprint':B,'name':n,'type_name':ty})
        compilar()
        for n,ty,cat,d in VARS:
            T(BT+'set_variable_category',{'blueprint':B,'variable_name':n,'category':cat})
            T(BT+'set_variable_instance_editable',{'blueprint':B,'variable_name':n,'instance_editable':True})
        compilar()
        ok,cdo=T(BT+'get_default_object',{'blueprint':B}); cdor=rp(cdo)
        for n,ty,cat,d in VARS:
            T(OT+'set_properties',{'instance':{'refPath':cdor},'values':json.dumps({n:d})})
        ok,rb=T(OT+'get_properties',{'instance':{'refPath':cdor},'properties':[v[0] for v in VARS]})
        out['rb']=json.dumps(rb)[:400]
        out['compile']=compilar()
        if out['compile']: out['saved']=guardar()
    elif FASE=='grafos':
        ok,gl=T(BT+'list_graphs',{'blueprint':B}); have=json.dumps(gl)
        if ':MCHead"' not in have: T(BT+'add_function_graph',{'blueprint':B,'graph_name':'MCHead'})
        compilar()
        w=[]
        for fn in FUNCS:
            ok,t=T(AS+'read_file',{'file_path':SRC+fn+'.dsl.txt'}); code=txt(t) or ''
            if not code: w.append(fn+':sin fuente'); break
            G={'refPath':BPR+':'+fn}
            vaciar(G)
            n=len(LOG); ok,_=T(BT+'write_graph_dsl',{'graph':G,'code':code})
            w.append(fn+(':ok' if ok else ':FALLO'))
            if not ok: break
        out['w']=' '.join(w)
        out['compile']=compilar()
        if out['compile'] and all(x.endswith(':ok') for x in w): out['saved']=guardar()
    out['log']=' || '.join(LOG[:5])
    return out

def run():
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    f={}
    for k in r:
        v=r[k]
        f[k]=v if isinstance(v,(bool,int,float)) or v is None else str(v)[:600]
    return f
