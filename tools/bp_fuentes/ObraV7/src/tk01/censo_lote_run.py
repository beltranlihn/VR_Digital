# censo.py (TK-01, INT): censo del nivel ABIERTO: actores por clase y tag (solo los del paquete del nivel). Solo lectura.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
LVS=["/Game/SoulCharger/Hall/Maps/Test_Hall", "/Game/SoulCharger/ObraV7/Maps/V7_Hall", "/Game/SoulCharger/Mechanics/Breath/Maps/Test_Breath", "/Game/SoulCharger/ObraV7/Maps/V7_Entering", "/Game/SoulCharger/Mechanics/Heart/Maps/Test_Heart", "/Game/SoulCharger/ObraV7/Maps/V7_Recognizing", "/Game/SoulCharger/Mechanics/Mind/Maps/Test_Mind", "/Game/SoulCharger/ObraV7/Maps/V7_Loving", "/Game/SoulCharger/Mechanics/Sequencer/Maps/Test_Sequencer", "/Game/SoulCharger/ObraV7/Maps/V7_Attracting", "/Game/SoulCharger/Mechanics/Draw/Maps/Test_Draw", "/Game/SoulCharger/ObraV7/Maps/V7_Surrounding", "/Game/SoulCharger/Obra/L_SoulCharger_Obra"]
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:150])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def census(LV):
    ok,cur=T(SC+'get_current_level',{})
    c=rp(cur)
    ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
    pkg=LV.split('/')[-1]+'.'+LV.split('/')[-1]+':'
    rows=[]; otros=0
    for a in (acts or []):
        ref=rp(a)
        if pkg not in ref:
            otros+=1
            continue
        ok,cl=T(OT+'get_class',{'instance':{'refPath':ref}})
        ok,tg=T(AT+'get_tags',{'actor':{'refPath':ref}})
        ok,lb=T(AT+'get_label',{'actor':{'refPath':ref}})
        rows.append({'n':ref.split('PersistentLevel.')[-1],'c':rp(cl).split('.')[-1],'t':sorted([str(t) for t in (tg or [])]),'l':str(lb)})
    byc={}; byt={}
    for r in rows:
        byc[r['c']]=byc.get(r['c'],0)+1
        for t in r['t']:
            byt[t]=byt.get(t,0)+1
    res={'level':c,'n':len(rows),'otros_niveles':otros,'por_clase':byc,'por_tag':byt,'actores':rows}
    T(AS+'write_file',{'file_path':O+'censo_'+LV.split('/')[-1]+'.json','content':json.dumps(res,indent=0)})
    return len(rows)
def run():
    try:
        out={}
        for LV in LVS:
            ok,cur=T(SC+'get_current_level',{})
            c=rp(cur).split('.')[0]
            ok,d=T(AS+'is_dirty',{'asset_path':c})
            if d is not False:
                out['PARADO']='nivel actual sucio o ilegible: '+c+' = '+str(d)
                break
            ok,_=T(SC+'load_level',{'level_path':LV})
            if not ok:
                out['PARADO']='load_level fallo: '+LV
                break
            out[LV.split('/')[-1]]=census(LV)
        out['err']=ERR[:5]
        return out
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:3]}
