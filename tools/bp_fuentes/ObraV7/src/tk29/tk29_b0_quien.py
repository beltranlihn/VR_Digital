# tk29_b0_quien.py (INT, TK-29 B, nota de REV: "antes de prenderla, anotas quien la apago"). SOLO LECTURA, sin PIE, < 60 s:
# recorre los grafos de BP_HallDirector_SC, BP_HallDirectorV7_SC y BP_ObraV7_SC (por tramos: DESDE/HASTA, de a 40 grafos) y
# anota cada linea con HallLight (y el valor) en out/tk29_quien_<desde>.json. Ya se sabe sin editor (volcados TK-08/TK-10):
# padre HallEnterIntro (2), HallEnterExit, HallEnterReturn; hija V7EnterIntro paso 0 (arranca a oscuras) y V7EnterExit (la
# salida final). Falta saber si la Obra la llama entre el inicio y los resultados.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
EA='EditorToolset.EditorAppToolset.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
BPS=['/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC',
     '/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC',
     '/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC']
DESDE=0
HASTA=40
LOG=[]
def T(n,p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:160])
        return None
def run():
    out={'hallazgos':[],'total':0}
    try:
        if T(EA+'IsPIERunning',{}) is not False: return {'err':'hay PIE'}
        todos=[]
        for bp in BPS:
            for g in (T(BT+'list_graphs',{'blueprint':{'refPath':bp}}) or []):
                r=g['refPath'] if isinstance(g,dict) and 'refPath' in g else str(g)
                todos.append(r)
        out['total']=len(todos)
        for r in todos[DESDE:HASTA]:
            d=T(BT+'read_graph_dsl',{'graph':{'refPath':r}})
            d=d if isinstance(d,str) else json.dumps(d)
            for i,l in enumerate((d or '').split('\n')):
                if 'HallLight' in l and 'GetHallLight' not in l:
                    out['hallazgos'].append([r.split('/')[-1],i+1,l.strip()[:140]])
        out['tramo']=[DESDE,min(HASTA,len(todos))]
        out['sigue']=HASTA<len(todos)
    except BaseException as e:
        out['err']=str(e)[:300]
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'tk29_quien_'+str(DESDE)+'.json','content':json.dumps(out,indent=0)})
    return out
