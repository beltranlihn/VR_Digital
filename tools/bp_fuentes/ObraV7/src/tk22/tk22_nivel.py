# tk22_nivel.py (INT, TK-22): con V7_Hall ABIERTO. Verifica que la instancia del portal herede SK (malla + tag ArmadoSK) y Armado
# (tomas, bStartArmado false); si falta, lo escribe en la instancia; si el componente no existe, repone el actor (misma pose).
# Censo antes/despues. No guarda (se guarda aparte con el censo en verde).
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LV='/Game/SoulCharger/ObraV7/Maps/V7_Hall'
P=LV+'.V7_Hall:PersistentLevel.'
A=P+'BP_PortalV7_SC_C_0'
M='/Game/SoulCharger/ObraV7/Modelos/Portal/'
LOG=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:240])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def G(ref,props):
    ok,v=T(OT+'get_properties',{'instance':{'refPath':ref},'properties':props})
    try: return json.loads(v) if isinstance(v,str) else (v or {})
    except BaseException: return {}
def S(ref,vals):
    return T(OT+'set_properties',{'instance':{'refPath':ref},'values':json.dumps(vals)})[0]
def census():
    ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
    return len([a for a in (acts or []) if 'V7_Hall.V7_Hall:' in rp(a)])
def comps_ok(a):
    sk=G(a+'.SK',['skeletalMesh','ComponentTags'])
    ar=G(a+'.Armado',['AnimArmar','AnimDesarmar','bStartArmado'])
    return sk,ar
def run():
  try:
    out={}
    ok,cur=T(SC+'get_current_level',{})
    if LV not in str(cur): return {'err':'nivel actual '+str(cur)}
    ok,pie=T('EditorToolset.EditorAppToolset.IsPIERunning',{})
    if pie is not False: return {'err':'PIE'}
    out['antes']=census()
    sk,ar=comps_ok(A)
    out['sk']=sk; out['ar']=ar
    if not sk and not ar:
        # el componente no llego a la instancia: reponer (gotchas 111/341). La instancia no tiene valores de Beltran (TK-13).
        ok,root=T(AT+'get_root_component',{'actor':{'refPath':A}})
        xf=G(rp(root),['relativeLocation','relativeRotation'])
        T(SC+'remove_from_scene',{'actor':{'refPath':A}})
        idt={'location':{'x':0.0,'y':0.0,'z':0.0},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1.0,'y':1.0,'z':1.0}}
        ok,n=T(SC+'add_to_scene_from_asset',{'asset_path':'/Game/SoulCharger/ObraV7/Blueprints/BP_PortalV7_SC','name':'BP_PortalV7_SC_C_0','xform':idt})
        NA=rp(n)
        ok,r=T(AT+'get_root_component',{'actor':{'refPath':NA}})
        L=xf['relativeLocation'] if 'relativeLocation' in xf else {'x':350,'y':0,'z':76.97}
        R=xf['relativeRotation'] if 'relativeRotation' in xf else {'yaw':180}
        S(rp(r),{'relativeLocation':'(X=%.6f,Y=%.6f,Z=%.6f)'%(L['x'],L['y'],L['z'])})
        S(rp(r),{'relativeRotation':'(Pitch=0.000000,Yaw=%.6f,Roll=0.000000)'%R['yaw']})
        T(AT+'set_label',{'actor':{'refPath':NA},'label':'Portal_V7'})
        out['repuesto']=NA
        sk,ar=comps_ok(NA); A2=NA
    else:
        A2=A
    fix=[]
    if not ('ComponentTags' in sk and 'ArmadoSK' in [str(t) for t in sk['ComponentTags']]):
        fix.append(['tag',S(A2+'.SK',{'ComponentTags':['ArmadoSK']})])
    if not ('skeletalMesh' in sk and sk['skeletalMesh'] and 'SK_Portal_SC' in str(sk['skeletalMesh'])):
        fix.append(['mesh',S(A2+'.SK',{'skeletalMesh':{'refPath':M+'SK_Portal_SC.SK_Portal_SC'}})])
    if not ('AnimArmar' in ar and ar['AnimArmar'] and 'A_Portal_Armado_SC' in str(ar['AnimArmar'])):
        fix.append(['anims',S(A2+'.Armado',{'AnimArmar':{'refPath':M+'A_Portal_Armado_SC.A_Portal_Armado_SC'},'AnimDesarmar':{'refPath':M+'A_Portal_Desarmado_SC.A_Portal_Desarmado_SC'}})])
    if not ('bStartArmado' in ar and ar['bStartArmado'] is False):
        fix.append(['start',S(A2+'.Armado',{'bStartArmado':False})])
    vis=[G(A2+'.Aro',['bVisible']),G(A2+'.Membrana',['bVisible'])]
    for c,v in zip(['Aro','Membrana'],vis):
        if 'bVisible' in v and v['bVisible']:
            fix.append([c,S(A2+'.'+c,{'bVisible':False})])
    out['fix']=fix
    out['rb']={'sk':G(A2+'.SK',['skeletalMesh','ComponentTags']),'ar':G(A2+'.Armado',['AnimArmar','AnimDesarmar','bStartArmado']),'tags':G(A2,['tags'])}
    out['despues']=census()
    out['log']=LOG[:8]
    T(AS+'write_file',{'file_path':O+'tk22_nivel.json','content':json.dumps(out,indent=0)})
    return {'antes':out['antes'],'despues':out['despues'],'repuesto':out.get('repuesto'),'fix':fix,'rb':out['rb'],'log':LOG[:4]}
  except BaseException as e:
    return {'fatal':str(e)[:300],'log':LOG[:5]}
