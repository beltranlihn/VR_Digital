# T10: quita de la COPIA V6 los actores de las clases de QUITAR (+ hijos GEN_VARIABLE de HIJOS) y pone tags.
# Canario: nivel actual == LV (si no, no hace nada). Solo remove_from_scene / add_tag; nunca guarda.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
AT='editor_toolset.toolsets.actor.ActorTools.'
SC='editor_toolset.toolsets.scene.SceneTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/'
LV='__LV__'
QUITAR=__QUITAR__
HIJOS=__HIJOS__
TAGS=__TAGS__
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:150])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x,dict) and 'refPath' in x else str(x)
def inv():
    ok,acts=T(SC+'find_actors',{'name':'','tag':'','collision_channels':[]})
    r=[]
    for a in (acts or []):
        ref=rp(a)
        ok,cl=T(OT+'get_class',{'instance':{'refPath':ref}})
        r.append((ref,rp(cl).split('.')[-1]))
    return r
def run():
    try:
        ok,cur=T(SC+'get_current_level',{})
        if str(cur)!=LV:
            return {'err':'nivel actual '+str(cur)+' != '+LV}
        a0=inv()
        quit=[]
        for ref,cl in a0:
            if cl in QUITAR:
                ok,_=T(SC+'remove_from_scene',{'actor':{'refPath':ref}})
                quit.append([ref.split('PersistentLevel.')[-1],cl,ok])
        a1=inv()
        for ref,cl in a1:
            if cl in HIJOS:
                ok,_=T(SC+'remove_from_scene',{'actor':{'refPath':ref}})
                quit.append([ref.split('PersistentLevel.')[-1],cl,ok,'hijo'])
        tg=[]
        for ref,cl in inv():
            if cl in TAGS:
                ok,_=T(AT+'add_tag',{'actor':{'refPath':ref},'tag':TAGS[cl]})
                tg.append([ref.split('PersistentLevel.')[-1],TAGS[cl],ok])
        a2=inv()
        res={'level':cur,'antes':len(a0),'despues':len(a2),'quitados':quit,'tags':tg,'quedan':[[r.split('PersistentLevel.')[-1],c] for r,c in a2],'err':ERR}
        T(AS+'write_file',{'file_path':O+'t10_quitar_'+LV.split('/')[-1]+'.json','content':json.dumps(res,indent=0)})
        return {'antes':len(a0),'despues':len(a2),'nq':len(quit),'nerr':len(ERR)}
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:3]}
