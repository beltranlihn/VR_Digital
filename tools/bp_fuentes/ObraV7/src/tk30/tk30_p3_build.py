# tk30_p3_build.py (INT, TK-30 P3). Test_QuestCtrl abierto, sin PIE. Una FASE por llamada (< 60 s cada una).
#  'aw'     : BP_AttractWorldV7_SC (hija de BP_AttractWorld_SC): funcion V7BootAir (valle por tag, C30-2) + override de AwBootAir -> V7BootAir.
#  'sonda'  : categorias de Phase / bStageDone heredadas del secuenciador, getter de bStageDone del AW, id del lector de cvars.
#  'hang'   : BP_AttractHangV7_SC (hija de BP_Sequencer_SC): variables + funciones V7H* (fuentes en src/tk30/hang/).
#  'eventos': overrides (StageIntro/Begin/RequestEnd/Outro, TourWake/TourSleep, ResultsShow/Play/Hide) y BeginPlay/Tick SIN Parent.
import json
FASE='aw'
SUBS={}
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
EA='EditorToolset.EditorAppToolset.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk30/'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
F='/Game/SoulCharger/ObraV7/Blueprints'
AWB=F+'/BP_AttractWorldV7_SC.BP_AttractWorldV7_SC'
HB=F+'/BP_AttractHangV7_SC.BP_AttractHangV7_SC'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def rp(x): return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def txt(t): return t if isinstance(t,str) else (t['content'] if isinstance(t,dict) and 'content' in t else None)
def pins(n):
    ok,i=T(BT+'get_node_infos',{'nodes':[n]})
    return i[0] if ok and i else {'input_pins':[],'output_pins':[]}
def compilar(bp):
    n=len(LOG); T(BT+'compile_blueprint',{'blueprint':{'refPath':bp}}); return len(LOG)==n
def graph(bp,name,code):
    ok,gl=T(BT+'list_graphs',{'blueprint':{'refPath':bp}})
    if (':'+name+'"') not in json.dumps(gl): T(BT+'add_function_graph',{'blueprint':{'refPath':bp},'graph_name':name})
    n=len(LOG); ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':bp+':'+name},'code':code})
    return ok, LOG[n:n+1]
def override(bp,ev,fn,params):
    ok,e=T(BT+'add_event',{'blueprint':{'refPath':bp},'event_name':ev})
    if not ok: return 'add_event fallo'
    if not fn: return 'vacio'
    ok,c=T(BT+'create_node',{'graph':{'refPath':bp+':EventGraph'},'type_id':'CallFunction|'+fn,'pos':{'x':700,'y':400}})
    if not ok: return 'create_node fallo'
    ei=pins(e); ci=pins(c)
    eo=[p for p in ei['output_pins'] if p['type_id']=='Exec']; cin=[p for p in ci['input_pins'] if p['type_id']=='Exec']
    r=T(BT+'connect_pins',{'output_pin':eo[0]['pin_id'],'input_pin':cin[0]['pin_id']})[0] if eo and cin else 'sin exec'
    for pn,tn in params:
        so=[p for p in ei['output_pins'] if p['name']==pn]; ti=[p for p in ci['input_pins'] if p['name']==tn]
        if so and ti: T(BT+'connect_pins',{'output_pin':so[0]['pin_id'],'input_pin':ti[0]['pin_id']})
    return r
def _run():
  out={'fase':FASE}
  try:
    ok,cur=T(SC+'get_current_level',{}); ok,pie=T(EA+'IsPIERunning',{})
    if 'Test_QuestCtrl' not in str(cur) or pie is not False: return {'err':'no neutro o PIE'}
    if FASE=='aw':
        ok,ex=T(AS+'exists',{'path':F+'/BP_AttractWorldV7_SC'})
        if not ex: T(BT+'create',{'folder_path':F,'asset_name':'BP_AttractWorldV7_SC','asset_type':{'refPath':'/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC_C'}})
        ok,t=T(AS+'read_file',{'file_path':SRC+'aw_V7BootAir.dsl.txt'})
        out['w']=graph(AWB,'V7BootAir',txt(t))
        out['ovr']=override(AWB,'AwBootAir','V7BootAir',[])
        out['compile']=compilar(AWB)
        if out['compile'] and out['w'][0]: out['saved']=T(AS+'save_assets',{'asset_paths':[F+'/BP_AttractWorldV7_SC']})[0]
    elif FASE=='sonda':
        ok,ex=T(AS+'exists',{'path':F+'/BP_AttractHangV7_SC'})
        if not ex: T(BT+'create',{'folder_path':F,'asset_name':'BP_AttractHangV7_SC','asset_type':{'refPath':'/SC_Sequencer/Blueprints/BP_Sequencer_SC.BP_Sequencer_SC_C'}})
        B={'refPath':HB}
        ok,vs=T(BT+'list_variables',{'blueprint':B}); have=json.dumps(vs)
        for n,ty in [('AW','object:/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC_C'),('Hang','object:/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC.BP_Harp_SC_C'),
                     ('MsaaPrev','int'),('Hold','bool'),('Results','bool'),('V6Empezo','bool'),('DoneSent','bool')]:
            if '"'+n+'"' not in have:
                if ty.startswith('object:'):
                    T(BT+'add_variable',{'blueprint':B,'name':n,'type_name':'object','sub_type':ty[7:]})
                else:
                    T(BT+'add_variable',{'blueprint':B,'name':n,'type_name':ty})
        compilar(HB)
        res={}
        T(BT+'add_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
        G={'refPath':HB+':V7Sonda'}
        def probe(code):
            T(BT+'write_graph_dsl',{'graph':G,'code':'(fn V7Sonda ()\n  '+code+')'})
            ok,f=T(BT+'read_graph_dsl',{'graph':G})
            ok2,ns=T(BT+'find_nodes',{'graph':G,'title':''})
            for n in (ns or []):
                if 'FunctionEntry' not in rp(n): T(BT+'delete_node',{'node':n})
            return ok and len(str(f))>40 and '(fn V7Sonda ()\n' in str(f) and str(f).strip()!='(fn V7Sonda ())'
        for c in ['Default','Z-Estado','Interno','Contrato','0-Config','9-Debug','1-Estado','Estado','Z-Contrato']:
            if 'P' not in res and probe('(Variables|'+c+'|SetPhase 1)'): res['P']=c
            if 'D' not in res and probe('(Variables|'+c+'|SetStageDone true)'): res['D']=c
        for g in ['Class|BPAttractWorldSC|GetStageDone','Class|BPAttractWorldSC|GetbStageDone','|GetbStageDone']:
            if probe('(Variables|Default|SetHold ('+g+' (Variables|Default|GetAW)))'): res['AWDONE']=g; break
        ok,ft=T(BT+'find_node_types',{'graph':G,'type_id_filter':'GetConsoleVariableIntValue','context_pins':[]})
        out['cvar_tipos']=json.dumps(ft)[:400]
        T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
        compilar(HB)
        out['subs']=res
        T(AS+'write_file',{'file_path':O+'tk30_sonda.json','content':json.dumps(out,indent=0)})
    elif FASE=='hang':
        B={'refPath':HB}
        fns=['V7HBoot','V7HFindHang','V7HHangOff','V7HAwOff','V7HDoneChk','V7HHangOn','V7HIntro','V7HBegin','V7HReq','V7HRelease','V7HOutro','V7HResults','V7HTick']
        w={}
        for f in fns:
            ok,t=T(AS+'read_file',{'file_path':SRC+'hang/'+f+'.dsl.txt'}); code=txt(t) or ''
            for k,v in SUBS.items(): code=code.replace(k,v)
            if f=='V7HTick':
                ok,gl=T(BT+'list_graphs',{'blueprint':B})
                if (':V7HTick"') not in json.dumps(gl): T(BT+'add_function_graph',{'blueprint':B,'graph_name':'V7HTick'})
            w[f]=graph(HB,f,code)
        out['w']={k:(v[0] if v[0] else v[1]) for k,v in w.items()}
        out['compile']=compilar(HB)
    elif FASE=='eventos':
        r={}
        for ev,fn,par in [('StageIntro','V7HIntro',[]),('StageBegin','V7HBegin',[]),('StageRequestEnd','V7HReq',[]),('StageOutro','V7HOutro',[]),
                          ('TourWake',None,[]),('TourSleep',None,[]),('ResultsShow','V7HResults',[]),('ResultsPlay',None,[]),('ResultsHide',None,[])]:
            r[ev]=override(HB,ev,fn,par)
        EG={'refPath':HB+':EventGraph'}
        ok,ns=T(BT+'find_nodes',{'graph':EG,'title':''})
        ok,inf=T(BT+'get_node_infos',{'nodes':ns or []})
        borr=[]
        for i in (inf or []):
            if 'CallParentFunction' in json.dumps(i.get('node','')) or 'Parent:' in str(i.get('title','')) or 'Parent' in str(i.get('type_id','')):
                if T(BT+'delete_node',{'node':i['node']})[0]: borr.append(str(i.get('title',i.get('type_id'))))
        r['parent_borrados']=borr
        ok,ns=T(BT+'find_nodes',{'graph':EG,'title':''})
        ok,inf=T(BT+'get_node_infos',{'nodes':ns or []})
        bp=[i for i in (inf or []) if 'BeginPlay' in str(i.get('type_id',''))+str(i.get('title',''))]
        tk=[i for i in (inf or []) if 'Tick' in str(i.get('type_id',''))+str(i.get('title','')) and 'Event' in str(i.get('type_id',''))+str(i.get('title',''))]
        for lst,fn,par in [(bp,'V7HBoot',[]),(tk,'V7HTick',[('DeltaSeconds','Dt')])]:
            if not lst: r[fn]='sin evento'; continue
            e=lst[0]['node']
            ok,c=T(BT+'create_node',{'graph':EG,'type_id':'CallFunction|'+fn,'pos':{'x':700,'y':900}})
            ei=pins(e); ci=pins(c)
            eo=[p for p in ei['output_pins'] if p['type_id']=='Exec']; cin=[p for p in ci['input_pins'] if p['type_id']=='Exec']
            r[fn]=T(BT+'connect_pins',{'output_pin':eo[0]['pin_id'],'input_pin':cin[0]['pin_id']})[0] if eo and cin else 'sin exec'
            for pn,tn in par:
                so=[p for p in ei['output_pins'] if p['name']==pn]; ti=[p for p in ci['input_pins'] if p['name']==tn]
                if so and ti: T(BT+'connect_pins',{'output_pin':so[0]['pin_id'],'input_pin':ti[0]['pin_id']})
        out['r']=r
        out['compile']=compilar(HB)
        ok,eg=T(BT+'read_graph_dsl',{'graph':EG}); out['eg']=str(eg)[:1500]
        if out['compile']: out['saved']=T(AS+'save_assets',{'asset_paths':[F+'/BP_AttractHangV7_SC']})[0]
  except BaseException as e:
    out['fatal']=str(e)[:300]
  out['log']=LOG[:8]
  return out

def run():
    # Regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples (lo anidado va como texto JSON).
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    if not isinstance(r,dict): r={'r':str(r)}
    o={}
    for k,v in r.items():
        o[str(k)]=v if isinstance(v,(str,int,float,bool)) else ('' if v is None else json.dumps(v,default=str)[:3000])
    return o
