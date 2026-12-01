# build_v6.py (ObraV6, 2026-11-21) - constructor de ESTRUCTURA de BP de la V6. Copia de tools/bp_fuentes/InnerCanvas/build_ic.py
# con: tipo de componente (StaticMesh / Niagara / Scene), varios materiales por slot, prioridad de translucidez, y una segunda pasada
# que escribe los valores del CDO (despues de compilar). Idempotente, nunca levanta (gotcha 60). Escribe su resultado a OUTF.
# Correr con Test_QuestCtrl abierto (gotcha 402). SPEC y OUTF se reemplazan al mandar el script.
import json
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
SPEC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/tk13/spec_tk13.json'
OUTF = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/tk13_build.json'
LOG = []
STRUCTS = {'Vector': '/Script/CoreUObject.Vector', 'LinearColor': '/Script/CoreUObject.LinearColor', 'Rotator': '/Script/CoreUObject.Rotator',
           'Transform': '/Script/CoreUObject.Transform'}


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:220])
        return False, None


def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]


def nm(x):
    return x['name'] if isinstance(x, dict) else str(x)


def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)


def cdoval(x):
    if isinstance(x, str) and x.startswith('/'):
        return {'refPath': x}
    return x


def build(b):
    out = {}
    path, name = b['path'], b['name']
    BPR = path + '.' + name
    BPo = {'refPath': BPR}
    ok, ex = T(AS + 'exists', {'path': path})
    if not ex and b.get('create'):
        T(BT + 'create', {'folder_path': path.rsplit('/', 1)[0], 'asset_name': name, 'asset_type': {'refPath': b.get('parent', '/Script/Engine.Actor')}})
        out['creado'] = True
    ok, gr = T(BT + 'list_graphs', {'blueprint': BPo})
    gnames = set([rp(g).split(':')[-1] for g in (gr or [])])
    ok, have = T(BT + 'list_variables', {'blueprint': BPo})
    have = set([nm(h) for h in (have or [])])
    added = 0
    for vname, t, cat, ed, arr in b['vars']:
        if vname not in have:
            args = {'blueprint': BPo, 'name': vname}
            if arr:
                args['container_type'] = 'Array'
            if t.startswith('obj:'):
                args['object_class'] = {'refPath': t[4:]}
                ok, _ = T(BT + 'add_object_variable', args)
            elif t in STRUCTS and (arr or t == 'Transform'):
                args['struct_type'] = {'refPath': STRUCTS[t]}
                ok, _ = T(BT + 'add_struct_variable', args)
            else:
                args['type_name'] = t
                ok, _ = T(BT + 'add_variable', args)
            added += 1 if ok else 0
        T(BT + 'set_variable_category', {'blueprint': BPo, 'variable_name': vname, 'category': cat})
        if ed:
            T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': vname, 'instance_editable': True})
    out['vars_nuevas'] = added
    fadded = 0
    for fn, params in b['funcs']:
        if fn in gnames:
            continue
        ok, _ = T(BT + 'add_function_graph', {'blueprint': BPo, 'graph_name': fn})
        if not ok:
            continue
        fadded += 1
        g = {'refPath': BPR + ':' + fn}
        for pn, pt, inp in params:
            if pt.startswith('obj:'):
                T(BT + 'add_object_function_param', {'graph': g, 'param_name': pn, 'object_class': {'refPath': pt[4:]}, 'input_param': inp})
            elif pt in STRUCTS:
                T(BT + 'add_struct_function_param', {'graph': g, 'param_name': pn, 'struct_type': {'refPath': STRUCTS[pt]}, 'input_param': inp})
            else:
                T(BT + 'add_function_param', {'graph': g, 'param_name': pn, 'param_type': pt, 'input_param': inp})
    out['funcs_nuevas'] = fadded
    ok, cdo = T(BT + 'get_default_object', {'blueprint': BPo})
    cdor = rp(cdo) if ok else None
    nc = 0
    if cdor and b.get('comps'):
        ok, comps = T(AT + 'get_components', {'actor': {'refPath': cdor}})
        cnames = set([rp(c).split(':')[-1].replace('_GEN_VARIABLE', '') for c in (comps or [])])
        for c in b['comps']:
            if c['name'] in cnames:
                continue
            ok, r = T(AT + 'add_component', {'owner': {'refPath': cdor}, 'component_type': {'refPath': c['type']}, 'name': c['name']})
            if not ok:
                continue
            ref = rp(r)
            nc += 1
            vals = {'relativeLocation': '(X=%f,Y=%f,Z=%f)' % tuple(c['loc']), 'relativeRotation': c['rot'],
                    'relativeScale3D': '(X=%f,Y=%f,Z=%f)' % tuple(c['scale'])}
            if c['type'].endswith('StaticMeshComponent'):
                vals['StaticMesh'] = {'refPath': c['mesh']}
                vals['CastShadow'] = False
                if c.get('mats'):
                    vals['OverrideMaterials'] = [{'refPath': m} for m in c['mats']]
                if c.get('sort') is not None:
                    vals['TranslucencySortPriority'] = c['sort']
            if c['type'].endswith('NiagaraComponent'):
                vals['bAutoActivate'] = False
                if c.get('mesh'):
                    vals['Asset'] = {'refPath': c['mesh']}
            S(ref, vals)
            if c['type'].endswith('StaticMeshComponent'):
                S(ref, {'BodyInstance': {'collisionEnabled': 'NoCollision', 'collisionProfileName': 'NoCollision'}})
            if c.get('hidden'):
                S(ref, {'bVisible': False})
    out['comps_nuevos'] = nc
    ok, cr = T(BT + 'compile_blueprint', {'blueprint': BPo})
    out['compile1'] = str(cr)[:200]
    if cdor and b.get('cdo'):
        bad = []
        for k, val in b['cdo'].items():
            if not S(cdor, {k: cdoval(val) if not isinstance(val, list) else [cdoval(x) for x in val]}):
                bad.append(k)
        out['cdo_fallidos'] = bad
        ok, cr = T(BT + 'compile_blueprint', {'blueprint': BPo})
        out['compile2'] = str(cr)[:200]
    return out


def run():
    res = {}
    try:
        ok, a0 = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
        res['canario_antes'] = len(a0 or [])
        ok, txt = T(AS + 'read_file', {'file_path': SPEC})
        spec = json.loads(txt)
        for b in spec['bps']:
            res[b['name']] = build(b)
        ok, a1 = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
        res['canario_despues'] = len(a1 or [])
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['log'] = LOG[:40]
    try:
        execute_tool(AS + 'write_file', json.dumps({'file_path': OUTF, 'content': json.dumps(res, indent=1)}))
    except BaseException:
        pass
    return {'ok': 'err' not in res, 'nlog': len(LOG)}
