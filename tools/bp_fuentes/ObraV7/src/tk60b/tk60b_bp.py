# tk60b_bp.py (INT, TK-60b). Tunel de tramos Rep en BP_MindClaro_SC (+ MPApply de BP_MindPerf_SC en la fase 'perf').
# UNA fase por llamada, UN asset por llamada, idempotente, sin PIE, < 60 s, Test_QuestCtrl abierto. Return plano (regla 4).
#  'sonda' : find_node_types (SetCustomPrimitiveDataFloat, xor) + lee MCTick vivo (para comparar con tk51/dsl/MCTick). No deja nada.
#  'comps' : RepNear/RepFloor/RepMid/RepFar/RepDrops en el CDO (malla Rep, M_MindClaro_SC, BoundsScale 1.2, sin sombra, sin
#            colision, ocultos). Compila, guarda.
#  'vars'  : TunelRepetible true, SlideK 1 (5-Avance, editables); TunelHecho, TunelEstado (bool), SlideKAplicado (float),
#            CapasViejas, CapasRep (MeshComponent[]) en Z-Estado; FlowMix default 0. Compila, relee, guarda.
#  'grafos': MCTunel (nueva), MCCapas, MCBoot, MCTick, MCWriteMasas (src/tk60b/dsl/). Vacia y escribe. Compila, guarda.
#  'perf'  : BP_MindPerf_SC.MPApply (tk60b/dsl/MPApply). Vacia y escribe. Compila, guarda.
import json
FASE='sonda'
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk60b/dsl/'
F='/Game/SoulCharger/ObraV7/Blueprints'
N='BP_MindPerf_SC' if FASE=='perf' else 'BP_MindClaro_SC'
BPR=F+'/'+N+'.'+N
MR='/Game/SoulCharger/ObraV7/Modelos/MindClaroRep/'
MAT='/Game/SoulCharger/ObraV7/Materials/MindClaro/M_MindClaro_SC.M_MindClaro_SC'
REP=['Near','Floor','Mid','Far','Drops']
VARS=[('TunelRepetible','bool','5-Avance',True,True),('SlideK','float','5-Avance',1.0,True),
      ('TunelHecho','bool','Z-Estado',False,False),('TunelEstado','bool','Z-Estado',False,False),('SlideKAplicado','float','Z-Estado',-1.0,False)]
ARRS=['CapasViejas','CapasRep']
FUNCS={'grafos':['MCTunel','MCCapas','MCBoot','MCTick','MCWriteMasas'],'perf':['MPApply']}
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
    out={'fase':FASE,'bp':N}
    ok,cur=T(SC+'get_current_level',{}); ok,pie=T(EA+'IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE','cur':str(cur)}
    B={'refPath':BPR}
    if FASE=='sonda':
        T(BT+'add_function_graph',{'blueprint':B,'graph_name':'MCSonda'})
        G={'refPath':BPR+':MCSonda'}
        for f in ['SetCustomPrimitiveDataFloat','XOR']:
            ok,ft=T(BT+'find_node_types',{'graph':G,'type_id_filter':f,'context_pins':[]}); out['t_'+f]=json.dumps(ft)[:300]
        T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'MCSonda'})
        ok,g=T(BT+'read_graph_dsl',{'graph':{'refPath':BPR+':MCTick'}}); out['mctick']=str(g)[:1800]
        out['compile']=compilar()
    elif FASE=='comps':
        ok,cdo=T(BT+'get_default_object',{'blueprint':B}); cdor=rp(cdo)
        ok,comps=T(AT+'get_components',{'actor':{'refPath':cdor}})
        have=set([rp(c).split(':')[-1].split('.')[-1].replace('_GEN_VARIABLE','') for c in (comps or [])])
        nuevos=[]
        for c in REP:
            name='Rep'+c
            if name in have: continue
            ok,r=T(AT+'add_component',{'owner':{'refPath':cdor},'component_type':{'refPath':'/Script/Engine.StaticMeshComponent'},'name':name})
            if not ok: continue
            ref=rp(r); nuevos.append(name)
            mesh=MR+'SM_MindClaroRep_'+c+'_SC.SM_MindClaroRep_'+c+'_SC'
            T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps({'StaticMesh':{'refPath':mesh},'OverrideMaterials':[{'refPath':MAT}],
                'CastShadow':False,'BoundsScale':1.2,'bVisible':False,'relativeLocation':'(X=0,Y=0,Z=0)','relativeScale3D':'(X=1,Y=1,Z=1)'})})
            T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps({'BodyInstance':{'collisionEnabled':'NoCollision','collisionProfileName':'NoCollision'}})})
        out['nuevos']=' '.join(nuevos)
        out['compile']=compilar()
        ok,cdo=T(BT+'get_default_object',{'blueprint':B}); cdor=rp(cdo)
        ok,comps=T(AT+'get_components',{'actor':{'refPath':cdor}})
        rb=[]
        for c in (comps or []):
            if 'Rep' in rp(c):
                ok,p=T(OT+'get_properties',{'instance':{'refPath':rp(c)},'properties':['StaticMesh','CastShadow','BoundsScale','bVisible']})
                rb.append(str(p)[:160])
        out['rb']=' || '.join(rb)
        if out['compile']: out['saved']=guardar()
    elif FASE=='vars':
        ok,vs=T(BT+'list_variables',{'blueprint':B}); have=json.dumps(vs)
        for n,ty,cat,d,ie in VARS:
            if '"'+n+'"' not in have: T(BT+'add_variable',{'blueprint':B,'name':n,'type_name':ty})
        for n in ARRS:
            if '"'+n+'"' not in have: T(BT+'add_object_variable',{'blueprint':B,'name':n,'object_class':'/Script/Engine.MeshComponent','container_type':'Array'})
        compilar()
        for n,ty,cat,d,ie in VARS:
            T(BT+'set_variable_category',{'blueprint':B,'variable_name':n,'category':cat})
            T(BT+'set_variable_instance_editable',{'blueprint':B,'variable_name':n,'instance_editable':ie})
        for n in ARRS:
            T(BT+'set_variable_category',{'blueprint':B,'variable_name':n,'category':'Z-Estado'})
        compilar()
        ok,cdo=T(BT+'get_default_object',{'blueprint':B}); cdor=rp(cdo)
        for n,ty,cat,d,ie in VARS:
            T(OT+'set_properties',{'instance':{'refPath':cdor},'values':json.dumps({n:d})})
        T(OT+'set_properties',{'instance':{'refPath':cdor},'values':json.dumps({'FlowMix':0.0})})
        ok,rb=T(OT+'get_properties',{'instance':{'refPath':cdor},'properties':['TunelRepetible','SlideK','SlideKAplicado','FlowMix']})
        out['rb']=str(rb)[:300]
        out['compile']=compilar()
        if out['compile']: out['saved']=guardar()
    elif FASE in FUNCS:
        ok,gl=T(BT+'list_graphs',{'blueprint':B}); have=json.dumps(gl)
        if FASE=='grafos' and ':MCTunel' not in have: T(BT+'add_function_graph',{'blueprint':B,'graph_name':'MCTunel'})
        compilar()
        w=[]
        for fn in FUNCS[FASE]:
            ok,t=T(AS+'read_file',{'file_path':SRC+fn+'.dsl.txt'}); code=txt(t) or ''
            if not code:
                w.append(fn+':sin fuente'); break
            G={'refPath':BPR+':'+fn}
            k=vaciar(G)
            ok,_=T(BT+'write_graph_dsl',{'graph':G,'code':code})
            w.append(fn+'('+str(k)+')'+(':ok' if ok else ':FALLO'))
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
        f[k]=v if isinstance(v,(bool,int,float)) or v is None else str(v)[:1900]
    return f
