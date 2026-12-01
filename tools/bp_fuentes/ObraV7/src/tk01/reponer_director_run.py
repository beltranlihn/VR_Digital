# reponer_director.py (TK-01): en L_SoulCharger_V7 ABIERTO coloca BP_ObraV7_SC con los valores de instancia del director
# de la Obra (SETS, calculados contra el CDO), su transform, tags y label; coloca la marca inerte. NO borra el viejo.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LV='/Game/SoulCharger/ObraV7/L_SoulCharger_V7'
P=LV+'.L_SoulCharger_V7:PersistentLevel.'
OLD=P+'BP_Obra_SC_C_0'
SETS={'ambVolumes':[0.38,0.38,0.38,0.38,0.38,0.38,0.38,0.38,0.38]}
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:200])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def run():
    try:
        out={}
        ok,cur=T(SC+'get_current_level',{})
        if LV not in rp(cur):
            return {'err':'nivel actual '+rp(cur)}
        ok,root=T(AT+'get_root_component',{'actor':{'refPath':OLD}})
        ok,xf=T(OT+'get_properties',{'instance':{'refPath':rp(root)},'properties':['relativeLocation','relativeRotation','relativeScale3D']})
        ok,tags=T(AT+'get_tags',{'actor':{'refPath':OLD}})
        ok,lab=T(AT+'get_label',{'actor':{'refPath':OLD}})
        out['old']={'xf':xf,'tags':tags,'label':lab}
        idt={'location':{'x':0.0,'y':0.0,'z':0.0},'rotation':{'pitch':0.0,'yaw':0.0,'roll':0.0},'scale':{'x':1.0,'y':1.0,'z':1.0}}
        ok,new=T(SC+'add_to_scene_from_asset',{'asset_path':'/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC','name':'BP_ObraV7_SC_C_0','xform':idt})
        NEW=rp(new); out['new']=NEW
        if not ok:
            out['err']=ERR; return out
        ok,nroot=T(AT+'get_root_component',{'actor':{'refPath':NEW}})
        if isinstance(xf,str):
            try: xf=json.loads(xf)
            except BaseException: pass
        def fmt(v,keys,names):
            return '('+','.join('%s=%.6f'%(nm,float(v[k])) for k,nm in zip(keys,names))+')'
        try:
            L=xf['relativeLocation']; R=xf['relativeRotation']; S=xf['relativeScale3D']
            sv={'relativeLocation':fmt(L,['x','y','z'],['X','Y','Z']),'relativeRotation':fmt(R,['pitch','yaw','roll'],['Pitch','Yaw','Roll']),'relativeScale3D':fmt(S,['x','y','z'],['X','Y','Z'])}
            ok,_=T(OT+'set_properties',{'instance':{'refPath':rp(nroot)},'values':json.dumps(sv)})
        except BaseException as e:
            ERR.append('xf :: '+str(e)[:150])
        fails=[]
        for k,v in SETS.items():
            ok,_=T(OT+'set_properties',{'instance':{'refPath':NEW},'values':json.dumps({k:v})})
            if not ok: fails.append(k)
        out['set_fail']=fails
        for t in (tags or []):
            T(AT+'add_tag',{'actor':{'refPath':NEW},'tag':str(t)})
        T(AT+'set_label',{'actor':{'refPath':NEW},'label':'Obra_V7'})
        back={}
        for k in SETS:
            ok,v=T(OT+'get_properties',{'instance':{'refPath':NEW},'properties':[k]})
            back[k]=v
        ok,nxf=T(OT+'get_properties',{'instance':{'refPath':rp(nroot)},'properties':['relativeLocation','relativeRotation','relativeScale3D']})
        ok,ntags=T(AT+'get_tags',{'actor':{'refPath':NEW}})
        out['new_xf']=nxf; out['new_tags']=ntags
        ok,mk=T(SC+'add_to_scene_from_asset',{'asset_path':'/Game/SoulCharger/ObraV7/Blueprints/BP_ObraMarcaV7_SC','name':'ObraMarcaV7','xform':idt})
        out['marca']=rp(mk)
        if ok:
            ok,mr=T(AT+'get_root_component',{'actor':{'refPath':rp(mk)}})
            T(OT+'set_properties',{'instance':{'refPath':rp(mr)},'values':json.dumps({'relativeLocation':'(X=0.000000,Y=0.000000,Z=-5000.000000)'})})
            T(OT+'set_properties',{'instance':{'refPath':rp(mk)},'values':json.dumps({'bHidden':True})})
            T(AT+'set_label',{'actor':{'refPath':rp(mk)},'label':'ObraMarcaV7'})
            ok,mt=T(AT+'get_tags',{'actor':{'refPath':rp(mk)}})
            for t in (mt or []):
                T(AT+'remove_tag',{'actor':{'refPath':rp(mk)},'tag':str(t)})
            T(OT+'set_properties',{'instance':{'refPath':rp(mk)},'values':json.dumps({'bActorEnableCollision':False})})
            T(OT+'set_properties',{'instance':{'refPath':rp(mk)},'values':json.dumps({'primaryActorTick':{'bStartWithTickEnabled':False}})})
            ok,mt2=T(AT+'get_tags',{'actor':{'refPath':rp(mk)}})
            ok,mp=T(OT+'get_properties',{'instance':{'refPath':rp(mk)},'properties':['bHidden','bActorEnableCollision','primaryActorTick']})
            out['marca_tags_antes']=mt; out['marca_tags']=mt2; out['marca_props']=mp
            ok,mxf=T(OT+'get_properties',{'instance':{'refPath':rp(mr)},'properties':['relativeLocation']})
            out['marca_xf']=mxf
        comp={}
        for who,ref in [('old',OLD),('new',NEW)]:
            for c in ['Veil','Title']:
                ok,pc=T(AT+'get_parent_component',{'component':{'refPath':ref+'.'+c}})
                ok,cp=T(OT+'get_properties',{'instance':{'refPath':ref+'.'+c},'properties':['relativeLocation','relativeScale3D','bAbsoluteLocation','bAbsoluteRotation','bVisible','bHiddenInGame','overrideMaterials','staticMesh']})
                comp[who+'_'+c]={'parent':pc,'props':cp}
        out['comp']=comp
        out['err']=ERR
        T(AS+'write_file',{'file_path':O+'tk01_reponer.json','content':json.dumps({'out':out,'back':back},indent=0)})
        return {'new':NEW,'set_fail':fails,'marca':out.get('marca'),'nerr':len(ERR),'err':ERR[:4]}
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:3]}
