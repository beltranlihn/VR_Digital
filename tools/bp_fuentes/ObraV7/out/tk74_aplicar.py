import json
BP='/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
INST={'refPath':'/Game/SoulCharger/ObraV7/Maps/Test_V7Objetos.Test_V7Objetos:PersistentLevel.BP_ObjetosLab_SC_C_0'}
D='C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
TPS=[('Lab_MandoR',90,-259,132,1.0),('Lab_MandoL',90,-331,132,1.0),('Lab_Sensor1',90,-277,132,1.0),('Lab_Sensor2',90,-313,132,1.0),('Lab_Paleta',90,-295,132,0.635)]
BT='editor_toolset.toolsets.blueprint.BlueprintTools.'
def T(n,a):
    return execute_tool(n, json.dumps(a))
def gr(g): return {'refPath':BP+':'+g}
def nnodes(g): return len(T(BT+'find_nodes',{'graph':gr(g),'title':''})['returnValue'])
def run():
    out={'err':[],'pasos':[]}
    try:
        F=json.loads(T('editor_toolset.toolsets.asset.AssetTools.read_file',{'file_path':D+'tk74_funcs.json'})['returnValue'])
        NEWPREV=T('editor_toolset.toolsets.asset.AssetTools.read_file',{'file_path':D+'tk74_labprev_new.txt'})['returnValue']
        ORIGPREV=T('editor_toolset.toolsets.asset.AssetTools.read_file',{'file_path':D+'tk74_labprev_orig.txt'})['returnValue']
        have=json.dumps(T(BT+'list_variables',{'blueprint':BP}))
        for k in range(5):
            if '"PuntoLab%d"'%k not in have:
                T(BT+'add_object_variable',{'blueprint':BP,'name':'PuntoLab%d'%k,'object_class':'/Script/Engine.Actor'})
        T(BT+'compile_blueprint',{'blueprint':BP})
        for k in range(5):
            T(BT+'set_variable_instance_editable',{'blueprint':BP,'variable_name':'PuntoLab%d'%k,'instance_editable':True})
        graphs=json.dumps(T(BT+'list_graphs',{'blueprint':BP}))
        for n in F:
            if ':'+n+'"' not in graphs:
                T(BT+'add_function_graph',{'blueprint':BP,'graph_name':n})
        T(BT+'compile_blueprint',{'blueprint':BP})
        out['pasos'].append('vars+graphs')
        for n in F:
            if n!='LabMundo' and nnodes(n)<=1:
                T(BT+'write_graph_dsl',{'graph':gr(n),'code':F[n]})
        T(BT+'compile_blueprint',{'blueprint':BP})
        if nnodes('LabMundo')<=1:
            T(BT+'write_graph_dsl',{'graph':gr('LabMundo'),'code':F['LabMundo']})
        out['pasos'].append('hojas+LabMundo')
    except BaseException as e:
        out['err'].append('A: '+str(e)[:400]); return out
    try:
        cur=T(BT+'read_graph_dsl',{'graph':gr('LabPrev')})['returnValue']
        if 'GetPF0) (Variables|Default|GetBase0)' in cur:
            allv=T(BT+'find_nodes',{'graph':gr('LabPrev'),'title':''})['returnValue']
            ent=set(e['refPath'] for e in T(BT+'find_nodes',{'graph':gr('LabPrev'),'title':'','entry_points_only':True})['returnValue'])
            for x in allv:
                if x['refPath'] not in ent: T(BT+'delete_node',{'node':x})
            try:
                T(BT+'write_graph_dsl',{'graph':gr('LabPrev'),'code':NEWPREV}); out['pasos'].append('LabPrev nueva')
            except BaseException as e:
                out['err'].append('prev: '+str(e)[:300])
                allv=T(BT+'find_nodes',{'graph':gr('LabPrev'),'title':''})['returnValue']
                for x in allv:
                    if x['refPath'] not in ent: T(BT+'delete_node',{'node':x})
                T(BT+'write_graph_dsl',{'graph':gr('LabPrev'),'code':ORIGPREV}); out['pasos'].append('LabPrev RESTAURADA')
        else:
            out['pasos'].append('LabPrev ya estaba')
    except BaseException as e:
        out['err'].append('B: '+str(e)[:400])
    try:
        acts=T('editor_toolset.toolsets.scene.SceneTools.find_actors',{'name':'','tag':'','collision_channels':[]})['returnValue']
        labels={}
        for a in acts:
            if 'TargetPoint' in a['refPath']:
                labels[T('editor_toolset.toolsets.actor.ActorTools.get_label',{'actor':a})['returnValue']]=a
        refs={}
        for k,(lab,x,y,z,s) in enumerate(TPS):
            xf={'location':{'x':x,'y':y,'z':z},'rotation':{'pitch':0,'yaw':180,'roll':0},'scale':{'x':s,'y':s,'z':s}}
            if lab in labels:
                a=labels[lab]
            else:
                a=T('editor_toolset.toolsets.scene.SceneTools.add_to_scene_from_class',{'actor_type':{'refPath':'/Script/Engine.TargetPoint'},'name':lab,'xform':xf})['returnValue']
                T('editor_toolset.toolsets.actor.ActorTools.set_actor_transform',{'actor':a,'xform':xf,'worldspace':True})
                T('editor_toolset.toolsets.actor.ActorTools.set_label',{'actor':a,'label':lab})
            refs['PuntoLab%d'%k]=a
        T('editor_toolset.toolsets.object.ObjectTools.set_properties',{'instance':INST,'values':json.dumps(refs)})
        out['pasos'].append('puntos')
    except BaseException as e:
        out['err'].append('C: '+str(e)[:400])
    try:
        g=gr('EventGraph')
        ns=T(BT+'find_nodes',{'graph':g,'title':''})['returnValue']
        inf=T(BT+'get_node_infos',{'nodes':ns})['returnValue']
        bp=[i for i in inf if i['type_id']=='AddEvent|EventBeginPlay'][0]
        then=[p for p in bp['output_pins'] if p['name']=='then'][0]
        tgt=then['connected_pins'][0]['node']['refPath'] if then['connected_pins'] else ''
        tinfo=[i for i in inf if i['node']['refPath']==tgt]
        if tinfo and 'LabMundo' not in tinfo[0]['type_id']:
            init_exec=[p for p in tinfo[0]['input_pins'] if p['name']=='execute'][0]['pin_id']
            r=T(BT+'create_node',{'graph':g,'type_id':'CallFunction|LabMundo','pos':{'x':150,'y':-150}})['returnValue']
            node=r if (isinstance(r,dict) and 'refPath' in r) else r['node']
            ni=T(BT+'get_node_infos',{'nodes':[node]})['returnValue'][0]
            m_exec=[p for p in ni['input_pins'] if p['name']=='execute'][0]['pin_id']
            m_then=[p for p in ni['output_pins'] if p['name']=='then'][0]['pin_id']
            T(BT+'break_pins',{'output_pin':then['pin_id'],'input_pin':init_exec})
            T(BT+'connect_pins',{'output_pin':then['pin_id'],'input_pin':m_exec})
            T(BT+'connect_pins',{'output_pin':m_then,'input_pin':init_exec})
            out['pasos'].append('cableado BeginPlay->LabMundo->LabInit')
        else:
            out['pasos'].append('cableado ya estaba: '+str(tinfo[0]['type_id'] if tinfo else tgt))
        T(BT+'compile_blueprint',{'blueprint':BP})
        out['eg']=T(BT+'read_graph_dsl',{'graph':g})['returnValue'][:250]
        out['errs']=T('EditorToolset.LogsToolset.GetLogEntries',{'pattern':'Error','category':'LogBlueprint','maxEntries':5})['returnValue']
        out['n']=len(T('editor_toolset.toolsets.scene.SceneTools.find_actors',{'name':'','tag':'','collision_channels':[]})['returnValue'])
    except BaseException as e:
        out['err'].append('D: '+str(e)[:400])
    return out
