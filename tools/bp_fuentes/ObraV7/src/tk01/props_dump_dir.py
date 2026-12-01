# props_dump.py (TK-01): vuelca list_properties + get_properties de una instancia y del CDO. Solo lectura.
import json
AS='editor_toolset.toolsets.asset.AssetTools.'
OT='editor_toolset.toolsets.object.ObjectTools.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
INST='/Game/SoulCharger/ObraV7/L_SoulCharger_V7.L_SoulCharger_V7:PersistentLevel.BP_Obra_SC_C_0'
CDO='/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.Default__BP_ObraV7_SC_C'
TAG='dir_obra'
ERR=[]
def T(n,p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        ERR.append(n.split('.')[-1]+' :: '+str(e)[:200])
        return False, None
def names(sch):
    if isinstance(sch,str):
        try: sch=json.loads(sch)
        except BaseException: return []
    if isinstance(sch,dict):
        if 'properties' in sch and isinstance(sch['properties'],dict): return list(sch['properties'].keys())
        return list(sch.keys())
    if isinstance(sch,list): return [str(x.get('name',x)) if isinstance(x,dict) else str(x) for x in sch]
    return []
def run():
    try:
        ok,sch=T(OT+'list_properties',{'instance':{'refPath':INST}})
        T(AS+'write_file',{'file_path':O+TAG+'_schema.json','content':json.dumps(sch)})
        nm=names(sch)
        vals={}; bad=[]
        for n in nm:
            ok,v=T(OT+'get_properties',{'instance':{'refPath':INST},'properties':[n]})
            if ok: vals[n]=v
            else: bad.append(n)
        cdo={}
        for n in nm:
            ok,v=T(OT+'get_properties',{'instance':{'refPath':CDO},'properties':[n]})
            if ok: cdo[n]=v
        T(AS+'write_file',{'file_path':O+TAG+'_vals.json','content':json.dumps({'inst':vals,'cdo':cdo,'bad':bad},indent=0)})
        return {'n':len(nm),'leidas':len(vals),'bad':len(bad),'err':ERR[:3]}
    except BaseException as e:
        return {'fatal':str(e)[:300],'err':ERR[:3]}
