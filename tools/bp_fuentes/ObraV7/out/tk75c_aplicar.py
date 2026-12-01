# TK-75c (MEC): la plataforma nunca en su pose de referencia, sin SetVisibility. Plat (SK) en SingleNode con el armado en t=0 desde
# la construccion (OverrideAnimationData en el UCS: en el CDO quedo AnimationData, pero en la instancia colocada el struct no se
# puede escribir por MCP). PreviewPlat = SM_ScanPlat_SC solo de editor (bIsEditorOnly + bHiddenInGame; la malla la pone el UCS
# desde PreviewMalla porque el componente nuevo llega vacio a la instancia). VisorInit/VisorTickV sin SetVisibility ni PosPrev.
# Log temporal PlatLog (n, pos, escala del hueso 1 en espacio de componente) para la verificacion; se quita despues.
import json
BP='/Game/SoulCharger/ObraV7/Blueprints/BP_ScanPlatVisor_SC.BP_ScanPlatVisor_SC'
CDO={'refPath':'/Game/SoulCharger/ObraV7/Blueprints/BP_ScanPlatVisor_SC.Default__BP_ScanPlatVisor_SC_C'}
INST={'refPath':'/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos.Test_V7Objetos:PersistentLevel.BP_ScanPlatVisor_SC_C_0'}
GEN='/Game/SoulCharger/ObraV7/Blueprints/BP_ScanPlatVisor_SC.BP_ScanPlatVisor_SC_C:'
SM={'refPath':'/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/SM_ScanPlat_SC.SM_ScanPlat_SC'}
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
UCS=('(fn ConstructionScript ()\n'
     '  (Components|Animation|OverrideAnimationData (Variables|Default|GetPlat) (Variables|Default|GetAnimArmar) false false 0.0 1.0)\n'
     '  (Components|StaticMesh|SetStaticMesh (Variables|Default|GetPreviewPlat) (Variables|Default|GetPreviewMalla))\n'
     '  (Development|SetHiddeninGame (Variables|Default|GetPreviewPlat) true))')
INIT=('(fn VisorInit ()\n  (Variables|Default|SetFase 0)\n  (Variables|Default|SetTF 0.0)\n'
      '  (CallFunction|PlatLog "init")\n'
      '  (Components|Animation|PlayAnimation (Variables|Default|GetPlat) (Variables|Default|GetAnimArmar) false)\n'
      '  (Components|Animation|SetPlayRate (Variables|Default|GetPlat) (Math|Float|Max(Float) (Variables|Default|GetVelocidadArmado) 0.05)))')
TICKV=('(fn VisorTickV (Dt)\n'
       '  (CallFunction|PlatLog "tick")\n'
       '  (bind _v (Math|Float|Max(Float) (Variables|Default|GetVelocidadArmado) 0.05))\n'
       '  (CallFunction|VisorTick :Dt (select (or (== (Variables|Default|GetFase) 0) (== (Variables|Default|GetFase) 2)) (* Dt _v) Dt))\n'
       '  (Components|Animation|SetPlayRate (Variables|Default|GetPlat) _v))')
LOG=('(fn PlatLog (Etapa)\n'
     '  (if (< (Variables|Default|GetLogN) 24.0)\n'
     '    (Variables|Default|SetLogN (+ (Variables|Default|GetLogN) 1.0))\n'
     '    (Development|PrintString :InString (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "PLATLOG n=" (Utilities|String|ToString(Float) (Variables|Default|GetLogN))) " vis=") (Utilities|String|ToString(Boolean) (Rendering|IsVisible (Variables|Default|GetPlat)))) (Utilities|String|Append " pos=" (Utilities|String|ToString(Float) (Components|Animation|GetPosition (Variables|Default|GetPlat))))) (Utilities|String|Append " detHueso1=" (Utilities|String|ToString(Float) (Math|Transform|Determinant (Transformation|GetSocketTransform (Variables|Default|GetPlat) (Components|SkinnedMesh|GetBoneName (Variables|Default|GetPlat) 1) "RTS_Component"))))) :bPrintToScreen false)))')
def T(n,a):
    return execute_tool(n, json.dumps(a))
def gr(g): return {'refPath':BP+':'+g}
def ew(g,code):
    allv=T(BT+'find_nodes',{'graph':gr(g),'title':''})['returnValue']
    ent=set(e['refPath'] for e in T(BT+'find_nodes',{'graph':gr(g),'title':'','entry_points_only':True})['returnValue'])
    for x in allv:
        if x['refPath'] not in ent: T(BT+'delete_node',{'node':x})
    T(BT+'write_graph_dsl',{'graph':gr(g),'code':code})
def run():
    out={'err':[],'pasos':[]}
    try:
        have=json.dumps(T(BT+'list_variables',{'blueprint':BP}))
        if '"PreviewMalla"' not in have:
            T(BT+'add_object_variable',{'blueprint':BP,'name':'PreviewMalla','object_class':'/Script/Engine.StaticMesh'})
        if '"LogN"' not in have:
            T(BT+'add_variable',{'blueprint':BP,'name':'LogN','type_name':'float'})
        comps=json.dumps(T('editor_toolset.toolsets.actor.ActorTools.get_components',{'actor':CDO}))
        if 'PreviewPlat_GEN' not in comps:
            T('editor_toolset.toolsets.actor.ActorTools.add_component',{'owner':CDO,'component_type':{'refPath':'/Script/Engine.StaticMeshComponent'},'name':'PreviewPlat'})
        graphs=json.dumps(T(BT+'list_graphs',{'blueprint':BP}))
        if ':PlatLog"' not in graphs:
            T(BT+'add_function_graph',{'blueprint':BP,'graph_name':'PlatLog'})
            T(BT+'add_function_param',{'graph':gr('PlatLog'),'param_name':'Etapa','param_type':'string','input_param':True})
        T(BT+'compile_blueprint',{'blueprint':BP})
        T(BT+'set_variable_instance_editable',{'blueprint':BP,'variable_name':'PreviewMalla','instance_editable':True})
        T(BT+'compile_blueprint',{'blueprint':BP})
        T('editor_toolset.toolsets.object.ObjectTools.set_properties',{'instance':{'refPath':GEN+'PreviewPlat_GEN_VARIABLE'},'values':json.dumps({'StaticMesh':SM,'bIsEditorOnly':True,'bHiddenInGame':True,'CastShadow':False})})
        for o in [CDO, INST]:
            T('editor_toolset.toolsets.object.ObjectTools.set_properties',{'instance':o,'values':json.dumps({'PreviewMalla':SM})})
        out['pasos'].append('vars+comp')
        eg=T(BT+'find_nodes',{'graph':gr('EventGraph'),'title':''})['returnValue']
        inf=T(BT+'get_node_infos',{'nodes':eg})['returnValue']
        for i in inf:
            if 'OverrideAnimationData' in i['type_id']:
                T(BT+'delete_node',{'node':i['node']}); out['pasos'].append('nodo suelto borrado')
        ew('PlatLog',LOG); ew('VisorInit',INIT); ew('VisorTickV',TICKV); ew('UserConstructionScript',UCS)
        out['pasos'].append('grafos')
        if '"PosPrev"' in json.dumps(T(BT+'list_variables',{'blueprint':BP})):
            T(BT+'remove_variable',{'blueprint':BP,'name':'PosPrev'})
        T(BT+'compile_blueprint',{'blueprint':BP})
        out['ucs']=T(BT+'read_graph_dsl',{'graph':gr('UserConstructionScript')})['returnValue'][:300]
        out['errs']=T('EditorToolset.LogsToolset.GetLogEntries',{'pattern':'Error','category':'LogBlueprint','maxEntries':3})['returnValue']
        out['n']=len(T('editor_toolset.toolsets.scene.SceneTools.find_actors',{'name':'','tag':'','collision_channels':[]})['returnValue'])
    except BaseException as e:
        out['err'].append(str(e)[:400])
    return out
