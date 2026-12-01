# TK-75 (MEC): plataforma de escaneo sin el cuadro armado al nacer + armado/desarmado al doble de lento (perilla VelocidadArmado 0,5).
# VisorTickV(Dt) envuelve a VisorTick: en las fases 0 (armar) y 2 (desarmar) le pasa Dt*V, asi los umbrales (0,9 / 0,72 s) y los
# parametros del material (ManosDibujadas, LuzEncendida, leidos de TF) siguen encadenados con la animacion; la fase 1 (escaneo) y
# la 3 (pausa) van a tiempo real. SetPlayRate(Plat, V) cada cuadro. VisorInit oculta la malla al empezar; se muestra cuando TF > 0
# (la animacion ya corre) y nunca en la fase 4 (fin sin ciclo, que la oculta VisorTick).
import json
BP='/Game/SoulCharger/ObraV7/Blueprints/BP_ScanPlatVisor_SC.BP_ScanPlatVisor_SC'
CDO={'refPath':'/Game/SoulCharger/ObraV7/Blueprints/BP_ScanPlatVisor_SC.Default__BP_ScanPlatVisor_SC_C'}
INST={'refPath':'/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos.Test_V7Objetos:PersistentLevel.BP_ScanPlatVisor_SC_C_0'}
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
INIT=('(fn VisorInit ()\n  (Variables|Default|SetFase 0)\n  (Variables|Default|SetTF 0.0)\n'
      '  (Rendering|SetVisibility (Variables|Default|GetPlat) false)\n'
      '  (Components|Animation|PlayAnimation (Variables|Default|GetPlat) (Variables|Default|GetAnimArmar))\n'
      '  (Components|Animation|SetPlayRate (Variables|Default|GetPlat) (Math|Float|Max(Float) (Variables|Default|GetVelocidadArmado) 0.05)))')
TICKV=('(fn VisorTickV (Dt)\n'
       '  (bind _v (Math|Float|Max(Float) (Variables|Default|GetVelocidadArmado) 0.05))\n'
       '  (CallFunction|VisorTick :Dt (select (or (== (Variables|Default|GetFase) 0) (== (Variables|Default|GetFase) 2)) (* Dt _v) Dt))\n'
       '  (Components|Animation|SetPlayRate (Variables|Default|GetPlat) _v)\n'
       '  (if (and (< (Variables|Default|GetFase) 4) (> (Variables|Default|GetTF) 0.0))\n'
       '    (Rendering|SetVisibility (Variables|Default|GetPlat) true)))')
def T(n,a):
    return execute_tool(n, json.dumps(a))
def gr(g): return {'refPath':BP+':'+g}
def empty_write(g,code):
    allv=T(BT+'find_nodes',{'graph':gr(g),'title':''})['returnValue']
    ent=set(e['refPath'] for e in T(BT+'find_nodes',{'graph':gr(g),'title':'','entry_points_only':True})['returnValue'])
    for x in allv:
        if x['refPath'] not in ent: T(BT+'delete_node',{'node':x})
    T(BT+'write_graph_dsl',{'graph':gr(g),'code':code})
def run():
    out={'err':[],'pasos':[]}
    try:
        have=json.dumps(T(BT+'list_variables',{'blueprint':BP}))
        if '"VelocidadArmado"' not in have:
            T(BT+'add_variable',{'blueprint':BP,'name':'VelocidadArmado','type_name':'float'})
        graphs=json.dumps(T(BT+'list_graphs',{'blueprint':BP}))
        if ':VisorTickV"' not in graphs:
            T(BT+'add_function_graph',{'blueprint':BP,'graph_name':'VisorTickV'})
            T(BT+'add_function_param',{'graph':gr('VisorTickV'),'param_name':'Dt','param_type':'float','input_param':True})
        T(BT+'compile_blueprint',{'blueprint':BP})
        T(BT+'set_variable_instance_editable',{'blueprint':BP,'variable_name':'VelocidadArmado','instance_editable':True})
        T(BT+'compile_blueprint',{'blueprint':BP})
        for o in [CDO, INST]:
            T('editor_toolset.toolsets.object.ObjectTools.set_properties',{'instance':o,'values':json.dumps({'VelocidadArmado':0.5})})
        out['pasos'].append('var+fn')
        empty_write('VisorTickV',TICKV); out['pasos'].append('VisorTickV')
        empty_write('VisorInit',INIT); out['pasos'].append('VisorInit')
        T(BT+'compile_blueprint',{'blueprint':BP})
    except BaseException as e:
        out['err'].append('A: '+str(e)[:400]); return out
    try:
        g=gr('EventGraph')
        ns=T(BT+'find_nodes',{'graph':g,'title':''})['returnValue']
        inf=T(BT+'get_node_infos',{'nodes':ns})['returnValue']
        old=[i for i in inf if i['type_id']=='CallFunction|VisorTick']
        if old:
            o=old[0]
            src_exec=[p for p in o['input_pins'] if p['name']=='execute'][0]['connected_pins'][0]
            dst_exec=[p for p in o['output_pins'] if p['name']=='then'][0]['connected_pins'][0]
            src_dt=[p for p in o['input_pins'] if p['name']=='Dt'][0]['connected_pins'][0]
            r=T(BT+'create_node',{'graph':g,'type_id':'CallFunction|VisorTickV','pos':o['position']})['returnValue']
            node=r if (isinstance(r,dict) and 'refPath' in r) else r['node']
            ni=T(BT+'get_node_infos',{'nodes':[node]})['returnValue'][0]
            pin=lambda arr,nm: [p for p in ni[arr] if p['name']==nm][0]['pin_id']
            T(BT+'delete_node',{'node':o['node']})
            T(BT+'connect_pins',{'output_pin':src_exec,'input_pin':pin('input_pins','execute')})
            T(BT+'connect_pins',{'output_pin':pin('output_pins','then'),'input_pin':dst_exec})
            T(BT+'connect_pins',{'output_pin':src_dt,'input_pin':pin('input_pins','Dt')})
            out['pasos'].append('EventTick -> VisorTickV')
        else:
            out['pasos'].append('EventTick ya cableado')
        T(BT+'compile_blueprint',{'blueprint':BP})
        out['eg']=T(BT+'read_graph_dsl',{'graph':g})['returnValue'][-200:]
        out['init']=T(BT+'read_graph_dsl',{'graph':gr('VisorInit')})['returnValue']
        out['errs']=T('EditorToolset.LogsToolset.GetLogEntries',{'pattern':'Error','category':'LogBlueprint','maxEntries':5})['returnValue']
        out['n']=len(T('editor_toolset.toolsets.scene.SceneTools.find_actors',{'name':'','tag':'','collision_channels':[]})['returnValue'])
        out['pos']=T('editor_toolset.toolsets.actor.ActorTools.get_actor_transform',{'actor':INST})['returnValue']['location']
    except BaseException as e:
        out['err'].append('B: '+str(e)[:400])
    return out
