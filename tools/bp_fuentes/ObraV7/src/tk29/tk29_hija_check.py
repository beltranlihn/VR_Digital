# tk29_hija_check.py (INT, pedido del director 13:0x): el Restore del crash de las 12:53 pudo pisar BP_HallDirectorV7_SC con el
# autosave de las 06:45. SOLO LECTURA (sin PIE, < 60 s): lista los grafos y vuelca el DSL del EventGraph (los 5 overrides) y de
# las funciones V7* a out/tk29_hija/<grafo>.dsl.txt, para compararlos fuera del editor con src/tk09 y src/tk13. No compila ni guarda.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
EA='EditorToolset.EditorAppToolset.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/tk29_hija/'
BP='/Game/SoulCharger/ObraV7/Blueprints/BP_HallDirectorV7_SC.BP_HallDirectorV7_SC'
LOG=[]
def T(n,p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:160])
        return None
def run():
    out={'grafos':[],'volcados':[]}
    try:
        if T(EA+'IsPIERunning',{}) is not False: return {'err':'hay PIE'}
        gl=T(BT+'list_graphs',{'blueprint':{'refPath':BP}}) or []
        nombres=[]
        for g in gl:
            r=g['refPath'] if isinstance(g,dict) and 'refPath' in g else str(g)
            nombres.append(r.split(':')[-1])
        out['grafos']=nombres
        for n in nombres:
            if n=='EventGraph' or n.startswith('V7'):
                d=T(BT+'read_graph_dsl',{'graph':{'refPath':BP+':'+n}})
                d=d if isinstance(d,str) else json.dumps(d)
                T(AS+'write_file',{'file_path':O+n+'.dsl.txt','content':d or ''})
                out['volcados'].append([n,len(d or '')])
    except BaseException as e:
        out['err']=str(e)[:300]
    out['log']=LOG[:6]
    return out
