# tk29_luz.py (INT, TK-29 parte B, SOLO si A da luz < 1 en los resultados): V7Final (grafo propio de TK-11) + HallLight(true)
# en el salto a StopCard, bajo el negro. Test_QuestCtrl abierto, sin PIE. El nombre del pin se lee (get_node_type_pins) antes
# de escribir; si no se encuentra, no toca nada. Vacia y reescribe SOLO V7Final (si la escritura falla, repone el de antes),
# compila, relee y guarda BP_ObraV7_SC con ruta explicita. REV (13:0x): la luz se prende con la funcion del Hall (HallLight,
# pin Lit), nunca escribiendo la MPC; ANTES se corre tk29_b0_quien.py y se anota quien la apago.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk29/'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
DBP='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC'
G={'refPath':DBP+':V7Final'}
CANDIDATOS=['Lit','bOn','On','bLight','Light','bEncender','Encender','b']
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def txt(t):
    return t if isinstance(t,str) else (t['content'] if isinstance(t,dict) and 'content' in t else None)
def vaciar(G_):
    ok,ns=T(BT+'find_nodes',{'graph':G_,'title':''})
    k=0
    for n in (ns or []):
        if 'FunctionEntry' in rp(n): continue
        if T(BT+'delete_node',{'node':n})[0]: k+=1
    return k
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE'}
    ok,antes=T(BT+'read_graph_dsl',{'graph':G})
    antes=txt(antes) if antes is not None else ''
    out['antes_tiene_teleport']='HallTeleport' in str(antes)
    if not out['antes_tiene_teleport']: return {'err':'V7Final no es el de TK-11','log':LOG[:3]}
    T(AS+'write_file',{'file_path':O+'tk29_V7Final_antes.dsl.txt','content':str(antes)})
    ok,pins=T(BT+'get_node_type_pins',{'graph':G,'type_id':'Class|BPHallDirectorSC|HallLight'})
    s=json.dumps(pins) if pins is not None else ''
    nombre=None
    for cand in CANDIDATOS:
        if '"'+cand+'"' in s: nombre=cand; break
    out['pin']=nombre
    if not nombre:
        out['pins']=s[:400]; out['log']=LOG[:3]; return out
    ok,t=T(AS+'read_file',{'file_path':SRC+'dir_V7Final.dsl.txt'})
    body=txt(t)
    if not body or '__PIN__' not in body: return {'err':'sin fuente','log':LOG[:3]}
    body=body.replace('__PIN__',nombre)
    out['vaciado']=vaciar(G)
    n1=len(LOG)
    ok,_=T(BT+'write_graph_dsl',{'graph':G,'code':body})
    out['write']=ok
    if not ok:
        out['err_write']=LOG[n1:n1+1]
        vaciar(G)
        out['vuelta_atras']=T(BT+'write_graph_dsl',{'graph':G,'code':str(antes)})[0]
        out['log']=LOG[:6]
        return out
    n2=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':{'refPath':DBP}})
    out['compile']=len(LOG)==n2
    ok,f=T(BT+'read_graph_dsl',{'graph':G})
    out['tiene_luz']='HallLight' in str(f)
    out['tiene_teleport']='HallTeleport' in str(f)
    if out['compile'] and out['tiene_luz'] and out['tiene_teleport']:
        out['saved']=T(AS+'save_assets',{'asset_paths':['/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC']})[0]
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'tk29_luz.json','content':json.dumps(out,indent=0)})
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
