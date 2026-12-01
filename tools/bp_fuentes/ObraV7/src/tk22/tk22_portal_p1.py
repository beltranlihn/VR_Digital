# tk22_portal_p1.py (INT, TK-22): parte BP, con Test_QuestCtrl abierto. El portal pasa a P1 con BPC_ArmadoV7_SC.
# SK (tag ArmadoSK, aparte: R22-b) + Armado (tomas, bStartArmado false) + PartituraV7 + Armar/Ocultar nuevos. Aro/Membrana invisibles.
# Nunca levanta. La parte del nivel (instancia en V7_Hall) es tk22_nivel.py.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
SRC='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk22/'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
PB='/Game/SoulCharger/ObraV7/Blueprints/BP_PortalV7_SC'
PBP=PB+'.BP_PortalV7_SC'
CDO=PB+'.Default__BP_PortalV7_SC_C'
TPL=PB+'.BP_PortalV7_SC_C:'
M='/Game/SoulCharger/ObraV7/Modelos/Portal/'
MT='/Game/SoulCharger/ObraV7/Materials/Portal/'
DA='/Game/SoulCharger/ObraV7/Partitura/DA_PartituraV7.DA_PartituraV7'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def S(ref,vals):
    return T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps(vals)})[0]
def G(ref,props):
    ok,v=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
    try: return json.loads(v) if isinstance(v,str) else v
    except BaseException: return v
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
    B={'refPath':PBP}
    # componentes nuevos sobre el CDO
    ok,cs=T(AT+'get_components',{'actor':{'refPath':CDO}})
    have=json.dumps(cs)
    if 'SK_GEN_VARIABLE' not in have and ':SK"' not in have:
        ok,r=T(AT+'add_component',{'owner':{'refPath':CDO},'component_type':{'refPath':'/Script/Engine.SkeletalMeshComponent'},'name':'SK'})
        out['add_SK']=ok
    if 'Armado' not in have:
        ok,r=T(AT+'add_component',{'owner':{'refPath':CDO},'component_type':{'refPath':'/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC.BPC_ArmadoV7_SC_C'},'name':'Armado'})
        out['add_Armado']=ok
    T(BT+'compile_blueprint',{'blueprint':B})
    sk=TPL+'SK_GEN_VARIABLE'; ar=TPL+'Armado_GEN_VARIABLE'
    out['sk_mesh']=S(sk,{'skeletalMesh':{'refPath':M+'SK_Portal_SC.SK_Portal_SC'}})
    out['sk_mats']=S(sk,{'overrideMaterials':[{'refPath':MT+'M_Portal_SC.M_Portal_SC'},{'refPath':MT+'M_PortalMembrana_SC.M_PortalMembrana_SC'}]})
    out['sk_loc']=S(sk,{'relativeLocation':'(X=0.000000,Y=0.000000,Z=120.000000)'})
    out['sk_rot']=S(sk,{'relativeRotation':'(Pitch=0.000000,Yaw=-90.000000,Roll=0.000000)'})
    S(sk,{'CastShadow':False})
    S(sk,{'BodyInstance':{'collisionEnabled':'NoCollision','collisionProfileName':'NoCollision'}})
    out['sk_tag']=S(sk,{'ComponentTags':['ArmadoSK']})          # R22-b: aparte
    out['ar_anims']=S(ar,{'AnimArmar':{'refPath':M+'A_Portal_Armado_SC.A_Portal_Armado_SC'},'AnimDesarmar':{'refPath':M+'A_Portal_Desarmado_SC.A_Portal_Desarmado_SC'}})
    out['ar_start']=S(ar,{'bStartArmado':False})
    out['p0_off']=[S(TPL+'Aro_GEN_VARIABLE',{'bVisible':False}),S(TPL+'Membrana_GEN_VARIABLE',{'bVisible':False})]
    # variable PartituraV7
    ok,vs=T(BT+'list_variables',{'blueprint':B})
    if '"PartituraV7"' not in json.dumps(vs):
        T(BT+'add_object_variable',{'blueprint':B,'name':'PartituraV7','object_class':{'refPath':'/Game/SoulCharger/ObraV7/Partitura/BP_PartituraV7_SC.BP_PartituraV7_SC_C'}})
    T(BT+'compile_blueprint',{'blueprint':B})
    out['cdo_part']=S(CDO,{'PartituraV7':{'refPath':DA}})
    T(BT+'compile_blueprint',{'blueprint':B})
    # sonda de ids
    T(BT+'add_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
    ok,_=T(BT+'write_graph_dsl',{'graph':{'refPath':PBP+':V7Sonda'},'code':'(fn V7Sonda ()\n  (Class|BPCArmadoV7SC|SetDuraciones :self (Variables|Default|GetArmado) :DurA (Class|BPPartituraV7SC|GetArmadoDur (Variables|Default|GetPartituraV7)) :DurD 1.2))'})
    out['sonda']=ok
    T(BT+'remove_function_graph',{'blueprint':B,'graph_name':'V7Sonda'})
    T(BT+'compile_blueprint',{'blueprint':B})
    if not ok: out['log']=LOG[-3:]; return out
    # Armar / Ocultar (P0 -> P1): se vacian y se reescriben
    w={}
    for fn,src in [('Armar','bp_Portal_Armar'),('Ocultar','bp_Portal_Ocultar')]:
        Gr={'refPath':PBP+':'+fn}
        w[fn+'_vaciado']=vaciar(Gr)
        ok,t=T(AS+'read_file',{'file_path':SRC+src+'.dsl.txt'})
        body=txt(t).replace('Variables|Portal|GetPartituraV7','Variables|Default|GetPartituraV7')
        n1=len(LOG); ok,_=T(BT+'write_graph_dsl',{'graph':Gr,'code':body}); w[fn]=ok if ok else LOG[n1:n1+1]
    out['write']=w
    n2=len(LOG); T(BT+'compile_blueprint',{'blueprint':B}); out['compile']=len(LOG)==n2
    out['rb_sk']=G(sk,['skeletalMesh','ComponentTags','relativeRotation','relativeLocation'])
    out['rb_ar']=G(ar,['AnimArmar','AnimDesarmar','bStartArmado'])
    out['rb_cdo']=G(CDO,['PartituraV7'])
    okk=out['compile'] and all(v is True for k,v in w.items() if not k.endswith('_vaciado'))
    if okk: out['saved']=T(AS+'save_assets',{'asset_paths':[PB]})[0]
    out['log']=LOG[:8]
    T(AS+'write_file',{'file_path':O+'tk22_bp.json','content':json.dumps(out,indent=0)})
    return out
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
