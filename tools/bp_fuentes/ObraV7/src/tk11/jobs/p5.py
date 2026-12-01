import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
DT='editor_toolset.toolsets.data_asset.DataAssetTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
PF='/Game/SoulCharger/ObraV7/Partitura'
PBP=PF+'/BP_PartituraV7_SC.BP_PartituraV7_SC'
PCDO=PF+'/BP_PartituraV7_SC.Default__BP_PartituraV7_SC_C'
DA=PF+'/DA_PartituraV7.DA_PartituraV7'
HF='/Game/SoulCharger/ObraV7/Blueprints'
HBP=HF+'/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC'
HCDO=HF+'/BP_HallDirectorV7_SC.Default__BP_HallDirectorV7_SC_C'
NEUTRO='/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:260])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def neutro():
    ok,cur=T(SC+'get_current_level',{})
    ok2,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    return str(cur)==NEUTRO and pie is False, str(cur), pie
# TK-11 fase 5: variables y grafos nuevos de BP_ObraV7_SC (Test_QuestCtrl abierto). No toca grafos existentes.
DBP='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC'
DCDO='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.Default__BP_ObraV7_SC_C'
BODIES={"V7Flow": "(fn V7Flow (Dt)\n  (if (not (Variables|Default|GetV7Cmd))\n    (CallFunction|V7Cmd))\n  (CallFunction|V7Veil)\n  (CallFunction|V7Final)\n  (CallFunction|V7Salida))\n", "V7FlowSinCmd": "(fn V7Flow (Dt)\n  (CallFunction|V7Veil)\n  (CallFunction|V7Final)\n  (CallFunction|V7Salida))\n", "V7Veil": "(fn V7Veil ()\n  (bind _h (Actor|GetActorOfClass \"/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC_C\"))\n  (Utilities|IsValid _h\n    (:\"Is Valid\"\n      (bind _ph (Variables|Interno|GetPhase))\n      (bind _m (Class|BPHallDirectorSC|GetMode _h))\n      (bind _st (Class|BPHallDirectorSC|GetStep _h))\n      (bind _stt (Class|BPHallDirectorSC|GetStepTime _h))\n      (bind _pv (Variables|Default|GetPartituraV7))\n      (bind _veil (Variables|Default|GetVeil))\n      (bind _rampa (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped (Class|BPHallDirectorSC|GetWalkT _h) (Class|BPPartituraV7SC|GetBlancoIni _pv) (Class|BPPartituraV7SC|GetBlancoFin _pv) 0.0 1.0) 2.0))\n      (bind _done (Class|BPHallDirectorSC|GetHallDone _h))\n      (if (and (== _ph 9) (or (and (== _m 1) (>= _st 28)) _done))\n        (bind _sos (Class|BPPartituraV7SC|GetBlancoSostiene _pv))\n        (bind _c (select (or _done (>= _st 30)) 1.0 (select (== _st 29) (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|MapRangeClamped _stt _sos (+ _sos (Class|BPPartituraV7SC|GetBlancoAColor _pv)) 0.0 1.0) 2.0) 0.0)))\n        (Rendering|Material|SetScalarParameterValueOnMaterials _veil \"Amount\" (select (and (== _st 28) (not _done)) _rampa 1.0))\n        (Rendering|Material|SetScalarParameterValueOnMaterials _veil \"Floor\" 0.0)\n        (Rendering|Material|SetColorParameterValueOnMaterials _veil \"CTop\" (Math|Color|Lerp(LinearColor) (Variables|Default|GetBlancoV7) (Utilities|Array|Get(acopy) (Variables|Etapas|GetCTops) 0) _c))\n        (Rendering|Material|SetColorParameterValueOnMaterials _veil \"CHor\" (Math|Color|Lerp(LinearColor) (Variables|Default|GetBlancoV7) (Utilities|Array|Get(acopy) (Variables|Etapas|GetCHors) 0) _c)))\n      (if (and (or (== _ph 12) (== _ph 13)) (and (== _m 3) (>= _st 1)))\n        (Rendering|Material|SetScalarParameterValueOnMaterials _veil \"Amount\" (select (== _st 1) _rampa (select (== _st 2) 1.0 (select (== _st 3) (- 1.0 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ _stt (Math|Float|Max(Float) (Class|BPPartituraV7SC|GetSalidaPBlancoANoche _pv) 0.1)) 0.0 1.0) 2.0)) 0.0))))\n        (Rendering|Material|SetScalarParameterValueOnMaterials _veil \"Floor\" 0.0)\n        (Rendering|Material|SetColorParameterValueOnMaterials _veil \"CTop\" (Variables|Default|GetBlancoV7))\n        (Rendering|Material|SetColorParameterValueOnMaterials _veil \"CHor\" (Variables|Default|GetBlancoV7))))))\n", "V7Final": "(fn V7Final ()\n  (bind _ph (Variables|Interno|GetPhase))\n  (if (not (== _ph 11))\n    (Variables|Default|SetV7Salto false))\n  (if (and (== _ph 11) (not (Variables|Default|GetV7Salto)))\n    (Variables|Default|SetV7Salto true)\n    (bind _h (Actor|GetActorOfClass \"/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC_C\"))\n    (Utilities|IsValid _h\n      (:\"Is Valid\"\n        (Class|BPHallDirectorSC|HallTeleport :self _h :To (Class|BPHallDirectorSC|GetStopCard _h))\n        (Development|PrintString \"OBRA V7: final directo - bajo el negro el pawn ya esta frente a los resultados (StopCard)\" :bPrintToScreen false)))))\n", "V7Salida": "(fn V7Salida ()\n  (bind _ph (Variables|Interno|GetPhase))\n  (bind _pt (Variables|Interno|GetPT))\n  (bind _pv (Variables|Default|GetPartituraV7))\n  (bind _h (Actor|GetActorOfClass \"/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC_C\"))\n  (if (< _ph 12)\n    (Variables|Default|SetV7ElegidoAt -1.0)\n    (Variables|Default|SetV7PortalPedido false)\n    (Variables|Default|SetV7Libre false))\n  (if (and (== _ph 12) (and (>= (Variables|Interno|GetShareSt) 7) (< (Variables|Default|GetV7ElegidoAt) 0.0)))\n    (Variables|Default|SetV7ElegidoAt _pt))\n  (if (and (== _ph 12) (and (Variables|Default|GetV7PortalPedido) (and (>= _pt (+ (Variables|Default|GetV7ElegidoAt) (+ (Class|BPPartituraV7SC|GetSalidaPPortalA _pv) (Class|BPPartituraV7SC|GetArmadoDur _pv)))) (or (not (Variables|Interno|GetShared)) (Variables|Interno|GetShFade)))))\n    (Variables|Default|SetV7Libre true))\n  (if (and (== _ph 13) (Variables|Default|GetV7PortalPedido))\n    (Variables|Default|SetV7Libre true))\n  (Utilities|IsValid _h\n    (:\"Is Valid\"\n      (if (and (not (Variables|Default|GetV7PortalPedido)) (or (== _ph 13) (and (== _ph 12) (and (>= (Variables|Default|GetV7ElegidoAt) 0.0) (>= _pt (+ (Variables|Default|GetV7ElegidoAt) (Class|BPPartituraV7SC|GetSalidaPPortalA _pv)))))))\n        (Variables|Default|SetV7PortalPedido true)\n        (Class|BPHallDirectorV7SC|V7PortalFinal :self _h))\n      (Class|BPHallDirectorV7SC|SetV7SalidaLibre :self _h :bV7SalidaLibre (Variables|Default|GetV7Libre)))))\n", "V7Cmd": "(fn V7Cmd ()\n  (Variables|Default|SetV7Cmd true)\n  (bind _ov (Utilities|ParseParamValue (Utilities|GetCommandLine) \"ObraShare=\"))\n  (if (not (Utilities|String|IsEmpty _ov))\n    (Variables|Debug|SetDebugShare (Utilities|String|StringToInteger _ov))\n    (Development|PrintString (Utilities|String|Append \"OBRA V7: SHARE elegido = \" _ov) :bPrintToScreen false)))\n"}
def run():
  try:
    out={}
    okn,cur,pie=neutro()
    if not okn: return {'err':'no neutro o PIE'}
    B={'refPath':DBP}
    ok,sc=T(BT+'read_graph_dsl',{'graph':{'refPath':DBP+':ShareChoose'}})
    T(AS+'write_file',{'file_path':O+'tk11_sharechoose.dsl.txt','content':str(sc)})
    out['sharechoose_len']=len(str(sc))
    ok,vs=T(BT+'list_variables',{'blueprint':B}); have=json.dumps(vs)
    if '"PartituraV7"' not in have: T(BT+'add_object_variable',{'blueprint':B,'name':'PartituraV7','object_class':{'refPath':PF+'/BP_PartituraV7_SC.BP_PartituraV7_SC_C'}})
    if '"BlancoV7"' not in have: T(BT+'add_variable',{'blueprint':B,'name':'BlancoV7','type_name':'LinearColor'})
    for n in ['bV7Salto','bV7PortalPedido','bV7Libre','bV7Cmd']:
        if '"'+n+'"' not in have: T(BT+'add_variable',{'blueprint':B,'name':n,'type_name':'bool'})
    if '"V7ElegidoAt"' not in have: T(BT+'add_variable',{'blueprint':B,'name':'V7ElegidoAt','type_name':'float'})
    ok,gl=T(BT+'list_graphs',{'blueprint':B}); gh=json.dumps(gl)
    for f in ['V7Flow','V7Veil','V7Final','V7Salida','V7Cmd']:
        if (':'+f+'"') not in gh:
            T(BT+'add_function_graph',{'blueprint':B,'graph_name':f})
            if f=='V7Flow': T(BT+'add_function_param',{'graph':{'refPath':DBP+':V7Flow'},'param_name':'Dt','param_type':'float','input_param':True})
    n0=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':B})
    out['compile1']=len(LOG)==n0
    out['cdo']=T(OT+'set_properties',{'instance':{'refPath':DCDO},'values':json.dumps({'PartituraV7':{'refPath':DA},'BlancoV7':{'r':1.0,'g':0.92,'b':0.82,'a':1.0},'V7ElegidoAt':-1.0})})[0]
    T(BT+'compile_blueprint',{'blueprint':B})
    # sonda: getters de la hija desde el director
    T(BT+'add_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
    ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':DBP+':V7Sonda'},'code':'(fn V7Sonda ()\n  (bind _h (Actor|GetActorOfClass "/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC_C"))\n  (Variables|Default|SetV7Salto (Class|BPHallDirectorSC|GetHallDone _h))\n  (Class|BPHallDirectorV7SC|SetV7SalidaLibre :self _h :bV7SalidaLibre (Variables|Default|GetV7Libre))\n  (Variables|Default|SetV7ElegidoAt (Class|BPPartituraV7SC|GetArmadoDur (Variables|Default|GetPartituraV7))))'})
    out['sonda']=ok
    T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
    T(BT+'compile_blueprint',{'blueprint':B})
    if not ok:
        out['log']=LOG[:8]; return out
    w={}
    for f in ['V7Veil','V7Final','V7Salida','V7Cmd']:
        ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':DBP+':'+f},'code':BODIES[f]})
        w[f]=ok
        if not ok and f!='V7Cmd': break
    if all(w.get(f) for f in ['V7Veil','V7Final','V7Salida']):
        cuerpo=BODIES['V7Flow'] if w.get('V7Cmd') else BODIES['V7FlowSinCmd']
        w['V7Flow']=T(BT+'write_graph_dsl',{'graph':{'refPath':DBP+':V7Flow'},'code':cuerpo})[0]
        w['V7Flow_con_cmd']=bool(w.get('V7Cmd'))
    out['write']=w
    n2=len(LOG)
    T(BT+'compile_blueprint',{'blueprint':B})
    out['compile2']=len(LOG)==n2
    ok,rb=T(OT+'get_properties',{'instance':{'refPath':DCDO},'properties':['PartituraV7','BlancoV7','V7ElegidoAt']})
    out['cdo_rb']=rb
    out['log']=LOG[:10]
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
