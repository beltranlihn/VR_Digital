# tk30_inventario.py (INT, TK-30 P0, condiciones C30-1 y C30-2 de REV). SOLO LECTURA, sin PIE, < 60 s POR TRAMO.
# Vuelca a out/tk30_inv/<BP>__<grafo>.dsl.txt cada grafo de la lista BPS (de DESDE a HASTA, en el orden global) y anota:
#  - C30-1: los grafos que nombran al secuenciador (BP_Sequencer_SC / BPSequencerSC); el detalle de que miembros usan se saca
#    afuera con grep sobre los volcados (incluye las lecturas "(|GetX ref)", que no llevan el nombre de clase);
#  - C30-2: cada GetActorOfClass / GetAllActorsOfClass de BP_AttractWorld_SC y BP_Harp_SC (clase buscada).
# Se corre por tramos (DESDE/HASTA de a 40) hasta que 'sigue' de false. Resumen en out/tk30_inv/_tramo_<DESDE>.json.
import json
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
AS='editor_toolset.toolsets.asset.AssetTools.'
EA='EditorToolset.EditorAppToolset.'
O='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/tk30_inv/'
BPS=['/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC',
     '/Game/SoulCharger/Obra/Blueprints/BP_StageRunner_SC.BP_StageRunner_SC',
     '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC',
     '/Game/SoulCharger/ObraV7/Blueprints/BP_SeqRigV7_SC.BP_SeqRigV7_SC',
     '/Game/SoulCharger/Shared/Results/Blueprints/BP_ResultsArt_SC.BP_ResultsArt_SC',
     '/Game/SoulCharger/Shared/Results/Blueprints/BP_JourneyContent_SC.BP_JourneyContent_SC',
     '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC',
     '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC.BP_Harp_SC']
DESDE=0
HASTA=40
LOG=[]
def T(n,p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1]+' :: '+str(e)[:160])
        return None
def _run():
    out={'secuenciador':[],'por_clase':[],'n':0}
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
            d=d or ''
            bp=r.split(':')[0].split('.')[-1]
            g=r.split(':')[-1]
            T(AS+'write_file',{'file_path':O+bp+'__'+g+'.dsl.txt','content':d})
            out['n']+=1
            if 'BP_Sequencer_SC' in d or 'BPSequencerSC' in d:
                out['secuenciador'].append(bp+':'+g)
            if bp in ('BP_AttractWorld_SC','BP_Harp_SC'):
                for i,l in enumerate(d.split('\n')):
                    if 'GetActorOfClass' in l or 'GetAllActorsOfClass' in l:
                        out['por_clase'].append([bp+':'+g,i+1,l.strip()[:200]])
        out['tramo']=[DESDE,min(HASTA,out['total'])]
        out['sigue']=HASTA<out['total']
    except BaseException as e:
        out['err']=str(e)[:300]
    out['log']=LOG[:6]
    T(AS+'write_file',{'file_path':O+'_tramo_'+str(DESDE)+'.json','content':json.dumps(out,indent=0)})
    return {'total':out.get('total'),'n':out['n'],'sigue':out.get('sigue'),'secuenciador':out['secuenciador'],'por_clase':len(out['por_clase']),'err':out.get('err'),'log':LOG[:3]}

def run():
    # Regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples (lo anidado va como texto JSON).
    try:
        r=_run()
    except BaseException as e:
        r={'fatal':str(e)[:300]}
    if not isinstance(r,dict): r={'r':str(r)}
    o={}
    for k,v in r.items():
        o[str(k)]=v if isinstance(v,(str,int,float,bool)) else ('' if v is None else json.dumps(v,default=str)[:3000])
    return o
