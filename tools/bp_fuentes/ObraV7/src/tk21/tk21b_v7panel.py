# tk21b_v7panel.py (INT, TK-21b): V7Panel en BP_ObraV7_SC. Test_QuestCtrl abierto, despues de TK-19 (BP_InstrPanelV7_SC existe).
# Sonda (ids y categoria de GDoneK) -> variables -> V7Panel -> V7Flow (+1 linea) -> compilar -> instancia -> guardar. Nunca levanta.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk21/'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
DBP='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC'
DCDO='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.Default__BP_ObraV7_SC_C'
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_ObraV7_SC_C_0'
CATS=['Default','Interno','Instrucciones','Debug']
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
def vaciar(G):
    ok,ns=T(BT+'find_nodes',{'graph':G,'title':''})
    k=0
    for n in (ns or []):
        if 'FunctionEntry' in rp(n): continue
        if T(BT+'delete_node',{'node':n})[0]: k+=1
    return k
def sonda(B,code):
    T(BT+'add_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
    ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':DBP+':V7Sonda'},'code':code})
    T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
    T(BT+'compile_blueprint',{'blueprint':B})
    return ok
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE'}
    ok,ex=T(AS+'exists',{'path':'/Game/SoulCharger/ObraV7/Blueprints/BP_InstrPanelV7_SC'})
    if not ex: return {'err':'falta BP_InstrPanelV7_SC (TK-19)'}
    B={'refPath':DBP}
    # 1) sonda: categoria de GDoneK
    cat=None
    for c in CATS:
        if sonda(B,'(fn V7Sonda ()\n  (Variables|Default|SetV7ElegidoAt (Variables|'+c+'|GetGDoneK)))'):
            cat=c; break
    out['cat_GDoneK']=cat
    if not cat: out['log']=LOG[:6]; return out
    # 2) sonda: el panel de MEC y la Partitura (Panel_Tope como arreglo de float, Panel_Fade)
    pr='(fn V7Sonda ()\n  (bind _p (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_InstrPanelV7_SC.BP_InstrPanelV7_SC_C"))\n  (bind _pv (Variables|Default|GetPartituraV7))\n  (Variables|Default|SetV7ElegidoAt (Utilities|Array|Get(acopy) (Class|BPPartituraV7SC|GetPanelTope _pv) 0))\n  (if (and (Class|BPInstrPanelV7SC|GetShown _p) (> (Class|BPInstrPanelV7SC|GetEtapa _p) 0))\n    (Class|BPInstrPanelV7SC|SetFadeTime :self _p :FadeTime (Class|BPPartituraV7SC|GetPanelFade _pv))\n    (Class|BPInstrPanelV7SC|Show :self _p :K 0)\n    (Class|BPInstrPanelV7SC|Hide :self _p)))'
    out['sonda_panel']=sonda(B,pr)
    if not out['sonda_panel']: out['log']=LOG[-3:]; return out
    # 3) variables
    ok,vs=T(BT+'list_variables',{'blueprint':B}); have=json.dumps(vs)
    if '"V7PanelK"' not in have: T(BT+'add_variable',{'blueprint':B,'name':'V7PanelK','type_name':'int'})
    if '"bV7PanelOn"' not in have: T(BT+'add_variable',{'blueprint':B,'name':'bV7PanelOn','type_name':'bool'})
    T(BT+'compile_blueprint',{'blueprint':B})
    out['cdo']=T(OT+'set_properties',{'instance':{'refPath':DCDO},'values':json.dumps({'V7PanelK':-1,'bV7PanelOn':True})})[0]
    T(BT+'compile_blueprint',{'blueprint':B})
    # 4) V7Panel (grafo nuevo) con la categoria real de GDoneK
    ok,gl=T(BT+'list_graphs',{'blueprint':B})
    if ':V7Panel"' not in json.dumps(gl): T(BT+'add_function_graph',{'blueprint':B,'graph_name':'V7Panel'})
    ok,t=T(AS+'read_file',{'file_path':SRC+'dir_V7Panel.dsl.txt'}); body=txt(t)
    body=body.replace('Variables|Default|GetGDoneK','Variables|'+cat+'|GetGDoneK')
    out['vaciado_panel']=vaciar({'refPath':DBP+':V7Panel'})
    n1=len(LOG); ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':DBP+':V7Panel'},'code':body}); out['w_panel']=ok
    if not ok: out['err_panel']=LOG[n1:n1+1]; return out
    # 5) V7Flow: +1 linea (grafo propio de TK-11: se vacia y se reescribe)
    ok,t=T(AS+'read_file',{'file_path':SRC+'dir_V7Flow.dsl.txt'}); flow=txt(t)
    out['vaciado_flow']=vaciar({'refPath':DBP+':V7Flow'})
    n2=len(LOG); ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':DBP+':V7Flow'},'code':flow}); out['w_flow']=ok
    if not ok: out['err_flow']=LOG[n2:n2+1]; return out
    n3=len(LOG); T(BT+'compile_blueprint',{'blueprint':B}); out['compile']=len(LOG)==n3
    ok,f=T(BT+'read_graph_dsl',{'graph':{'refPath':DBP+':V7Flow'}}); out['flow_tiene_panel']='V7Panel' in str(f)
    # 6) la instancia colocada (REV T11-a)
    ok,iv=T(OT+'get_properties',{'instance':{'refPath':INST},'properties':['V7PanelK','bV7PanelOn']})
    out['inst']=iv
    try:
        v=json.loads(iv) if isinstance(iv,str) else (iv or {})
    except BaseException:
        v={}
    fix={}
    if not ('bV7PanelOn' in v and v['bV7PanelOn'] is True): fix['bV7PanelOn']=True
    if not ('V7PanelK' in v and v['V7PanelK']==-1): fix['V7PanelK']=-1
    out['fix_inst']=list(fix.keys())
    if fix: T(OT+'set_properties',{'instance':{'refPath':INST},'values':json.dumps(fix)})
    if out['compile'] and out['flow_tiene_panel']:
        paths=['/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC']+(['/Game/SoulCharger/ObraV7/L_SoulCharger_V7'] if fix else [])
        out['saved']=T(AS+'save_assets',{'asset_paths':paths})[0]
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'tk21b.json','content':json.dumps(out,indent=0)})
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
