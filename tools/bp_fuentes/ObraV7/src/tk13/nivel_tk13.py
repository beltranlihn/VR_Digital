# nivel_tk13.py (TK-13, INT): en V7_Hall ABIERTO coloca Hall2 y el portal, el TP del umbral, corta 'hall_arch' del Hall viejo
# (REV C13-1: ocultar no alcanza, BP_HallAmbience_SC los vuelve a mostrar por ese tag), mueve StopDoor, hall_alma_exit y el haz.
# Anota los valores anteriores (acta). Nunca guarda: se guarda en una llamada aparte con el censo en verde.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LV='/Game/SoulCharger/ObraV7/Maps/V7_Hall'
P=LV+'.V7_Hall:PersistentLevel.'
HF='/Game/SoulCharger/ObraV7/Blueprints/'
OFF=['StaticMeshActor_1','StaticMeshActor_2','StaticMeshActor_3','StaticMeshActor_4','StaticMeshActor_5','StaticMeshActor_6','StaticMeshActor_7',
     'NiagaraActor_0','NiagaraActor_1','BP_HallTitle_SC_C_0','BP_HallTitle_SC_C_1','BP_HallGlow_SC_C_0']
SHAFT='BP_LightShaft_SC_C_0'
BEAM={'r':1.0,'g':0.807,'b':0.604,'a':1.0}      # #FFE8CC (sRGB) en lineal (MAT)
OCULO_SOBRE_PISO=766.0                           # piezas.json: SM_Hall2_Boveda_SC max z 766,2
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def J(v):
    try: return json.loads(v) if isinstance(v,str) else v
    except BaseException: return v
def census():
    ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
    byc={}; n=0
    for a in (acts or []):
        r=rp(a)
        if 'V7_Hall.V7_Hall:' not in r: continue
        n+=1
        ok,cl=T(OT+'get_class',{'instance':{'refPath':r}})
        k=rp(cl).split('.')[-1]; byc[k]=byc.get(k,0)+1
    return n,byc
def place(asset,name,label,loc,yaw):
    idt={'location':{'x':0.0,'y':0.0,'z':0.0},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1.0,'y':1.0,'z':1.0}}
    ok,a=T(SC+'add_to_scene_from_asset',{'asset_path':asset,'name':name,'xform':idt})
    if not ok: return None
    ok,r=T(AT+'get_root_component',{'actor':{'refPath':rp(a)}})
    T(OT+'set_properties',{'instance':{'refPath':rp(r)},'values':json.dumps({'relativeLocation':'(X=%.6f,Y=%.6f,Z=%.6f)'%tuple(loc),'relativeRotation':'(Pitch=0.000000,Yaw=%.6f,Roll=0.000000)'%yaw})})
    T(AT+'set_label',{'actor':{'refPath':rp(a)},'label':label})
    ok,v=T(OT+'get_properties',{'instance':{'refPath':rp(r)},'properties':['relativeLocation','relativeRotation']})
    return {'ref':rp(a),'xf':J(v)}
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    if LV not in str(cur): return {'err':'nivel actual '+str(cur)}
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if pie is not False: return {'err':'PIE'}
    out['antes']=census()
    # piso: rayo hacia abajo desde el PlayerStart (antes de tocar nada; el piso viejo todavia tiene colision)
    ok,ps=T(OT+'get_properties',{'instance':{'refPath':P+'PlayerStart_0.CollisionCapsule'},'properties':['relativeLocation']})
    ok,psx=T(AT+'get_actor_transform',{'actor':{'refPath':P+'PlayerStart_0'}})
    psl=J(psx)['location'] if ok else {'x':-980.0,'y':0.0,'z':76.97}
    ok,dist=T(SC+'trace_world',{'start':{'x':psl['x'],'y':psl['y'],'z':psl['z']},'end':{'x':psl['x'],'y':psl['y'],'z':psl['z']-1000.0}})
    floor=psl['z']-float(dist) if ok and dist is not None and float(dist)>=0 else 0.0
    out['piso']={'playerstart':psl,'dist':dist,'piso_z':floor}
    # 1) Hall2 en el centro del Hall, girado (puerta en -X)
    out['hall2']=place(HF+'BP_Hall2_V7_SC','BP_Hall2_V7_SC_C_0','Hall2',[0.0,0.0,floor],90.0)
    # 2) portal (oculto en juego; la hija lo pone en su TP y lo arma)
    out['portal']=place(HF+'BP_PortalV7_SC','BP_PortalV7_SC_C_0','Portal_V7',[350.0,0.0,76.97],180.0)
    # 3) TP del umbral (z 0 = la del director, asi AdentroDir es horizontal)
    ok,a=T(SC+'add_to_scene_from_class',{'actor_type':{'refPath':'/Script/Engine.TargetPoint'},'name':'TP_hall2_umbral','xform':{'location':{'x':0.0,'y':0.0,'z':0.0},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1.0,'y':1.0,'z':1.0}}})
    if ok:
        ok,r=T(AT+'get_root_component',{'actor':{'refPath':rp(a)}})
        T(OT+'set_properties',{'instance':{'refPath':rp(r)},'values':json.dumps({'relativeLocation':'(X=-833.000000,Y=0.000000,Z=0.000000)'})})
        T(AT+'add_tag',{'actor':{'refPath':rp(a)},'tag':'hall2_umbral'})
        T(AT+'set_label',{'actor':{'refPath':rp(a)},'label':'TP_hall2_umbral'})
        out['umbral']=rp(a)
    # 4) Hall viejo: cortar 'hall_arch' (C13-1), tag V7Off y oculto. Se conservan 'hall_leaf' y 'hall_tiles' (los usa HallBoot)
    off=[]
    for n in OFF:
        ref=P+n
        ok,tg=T(AT+'get_tags',{'actor':{'refPath':ref}})
        if 'hall_arch' in (tg or []): T(AT+'remove_tag',{'actor':{'refPath':ref},'tag':'hall_arch'})
        if 'V7Off' not in (tg or []): T(AT+'add_tag',{'actor':{'refPath':ref},'tag':'V7Off'})
        T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps({'bHidden':True})})
        ok,tg2=T(AT+'get_tags',{'actor':{'refPath':ref}})
        ok,h=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':['bHidden']})
        off.append([n,tg,tg2,J(h)])
    out['off']=off
    # 5) StopDoor a -1080 (GUION 2) en la hija
    HD=P+'BP_HallDirectorV7_SC_C_0'
    ok,sd0=T(OT+'get_properties',{'instance':{'refPath':HD+'.StopDoor'},'properties':['relativeLocation']})
    T(OT+'set_properties',{'instance':{'refPath':HD+'.StopDoor'},'values':json.dumps({'relativeLocation':'(X=-1080.000000,Y=0.000000,Z=76.970000)'})})
    ok,sd1=T(OT+'get_properties',{'instance':{'refPath':HD+'.StopDoor'},'properties':['relativeLocation']})
    out['stopdoor']={'antes':J(sd0),'despues':J(sd1)}
    # 6) hall_alma_exit a la membrana de hall_portal (x 350), misma z
    ok,ax=T(AT+'get_root_component',{'actor':{'refPath':P+'TargetPoint_3'}})
    ok,a0=T(OT+'get_properties',{'instance':{'refPath':rp(ax)},'properties':['relativeLocation']})
    z=J(a0)['relativeLocation']['z'] if ok else 200.0
    T(OT+'set_properties',{'instance':{'refPath':rp(ax)},'values':json.dumps({'relativeLocation':'(X=350.000000,Y=0.000000,Z=%.6f)'%z})})
    ok,a1=T(OT+'get_properties',{'instance':{'refPath':rp(ax)},'properties':['relativeLocation']})
    out['alma_exit']={'antes':J(a0),'despues':J(a1)}
    # 7) el haz al oculo de Hall2 + BeamColor (MAT); se anota lo anterior
    ok,sr=T(AT+'get_root_component',{'actor':{'refPath':P+SHAFT}})
    ok,s0=T(OT+'get_properties',{'instance':{'refPath':rp(sr)},'properties':['relativeLocation','relativeRotation','relativeScale3D']})
    ok,b0=T(OT+'get_properties',{'instance':{'refPath':P+SHAFT},'properties':['BeamColor']})
    T(OT+'set_properties',{'instance':{'refPath':rp(sr)},'values':json.dumps({'relativeLocation':'(X=0.000000,Y=0.000000,Z=%.6f)'%(floor+OCULO_SOBRE_PISO)})})
    T(OT+'set_properties',{'instance':{'refPath':P+SHAFT},'values':json.dumps({'BeamColor':BEAM})})
    ok,s1=T(OT+'get_properties',{'instance':{'refPath':rp(sr)},'properties':['relativeLocation']})
    ok,b1=T(OT+'get_properties',{'instance':{'refPath':P+SHAFT},'properties':['BeamColor']})
    out['haz']={'antes':{'xf':J(s0),'beam':J(b0)},'despues':{'xf':J(s1),'beam':J(b1)}}
    out['despues']=census()
    out['log']=LOG[:12]
    T(AS+'write_file',{'file_path':O+'tk13_nivel.json','content':json.dumps(out,indent=0)})
    return {'antes':out['antes'][0],'despues':out['despues'][0],'piso':floor,'nlog':len(LOG),'log':LOG[:4]}
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
