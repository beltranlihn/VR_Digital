import json
SC='editor_toolset.toolsets.scene.SceneTools.'
AC='editor_toolset.toolsets.actor.ActorTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.asset.AssetTools.'
ERRS=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERRS.append(n.split('.')[-1]+' :: '+str(e)[:200]); return False, None
def run():
    try:
        ok,lv=T(SC+'get_current_level',{})
        ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
        rows=[]
        for a in (acts or []):
            rp=a['refPath'] if isinstance(a,dict) else str(a)
            ok,lab=T(AC+'get_label',{'actor':{'refPath':rp}})
            ok,cl=T(OT+'get_class',{'instance':{'refPath':rp}})
            ok,tr=T(AC+'get_actor_transform',{'actor':{'refPath':rp}})
            loc=''
            try:
                l=tr['location']; r=tr['rotation']; s=tr.get('scale') if hasattr(tr,'get') else None
                loc='%.0f,%.0f,%.0f yaw %.0f'%(l['x'],l['y'],l['z'],r['yaw'])
            except BaseException:
                loc=str(tr)[:80]
            c=str(cl).split('.')[-1][:-2]
            rows.append(str(lab)+' | '+c+' | '+loc+' | '+rp.split('PersistentLevel.')[-1])
        res={'errores':ERRS,'level':lv,'n':len(rows),'rows':rows}
        T(AT+'write_file',{'file_path':'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoElegante/out/actores.json','content':json.dumps(res,indent=1)})
        return res
    except BaseException as e:
        return {'errores':ERRS+['run :: '+str(e)[:300]]}
