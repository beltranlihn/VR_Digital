import json
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
SPEC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/src/corr1/b/spec_corr1b_build.json'
DSL = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/src/corr1/b/dsl_corr1b.json'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/21_corr1_estructura.json'
MODE = 'estructura'
ONLY = ['BP_StageRecognizing_V6_SC', 'BP_SoulV6_SC', 'BP_StageHall_V6_SC', 'BP_InstrPanel_V6_SC', 'BP_StageSurrounding_V6_SC', 'BP_LovingFocus_V6_SC', 'BP_StageAttracting_V6_SC', 'BP_PartituraV6_SC']
NEUTRO = 'Test_QuestCtrl'
STRUCTS = {'Vector': '/Script/CoreUObject.Vector', 'LinearColor': '/Script/CoreUObject.LinearColor', 'Rotator': '/Script/CoreUObject.Rotator'}
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def nm(x):
    return x['name'] if isinstance(x, dict) and 'name' in x else str(x)
def read_json(path):
    ok, txt = T(AS + 'read_file', {'file_path': path})
    if isinstance(txt, dict):
        txt = txt.get('content', '')
    return json.loads(txt)
def estructura(b):
    out = {}
    path = b['path']; name = b['name']; BPR = path + '.' + name; BPo = {'refPath': BPR}
    ok, ex = T(AS + 'exists', {'path': path})
    if not ex:
        if not b.get('create'):
            return {'err': 'no existe y create=False'}
        T(BT + 'create', {'folder_path': path.rsplit('/', 1)[0], 'asset_name': name, 'asset_type': {'refPath': '/Script/Engine.Actor'}})
        out['creado'] = True
    ok, gr0 = T(BT + 'list_graphs', {'blueprint': BPo})
    g0 = set([rp(g).split(':')[-1] for g in (gr0 or [])])
    rf = 0
    for f in b.get('remove_funcs', []):
        if f in g0:
            rf += 1 if T(BT + 'remove_function_graph', {'blueprint': BPo, 'graph_name': f})[0] else 0
    out['funcs_borradas'] = rf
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
            elif t in STRUCTS and arr:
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
    ok, gr = T(BT + 'list_graphs', {'blueprint': BPo})
    gnames = set([rp(g).split(':')[-1] for g in (gr or [])])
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
    nc = 0
    if b.get('comps'):
        ok, cdo = T(BT + 'get_default_object', {'blueprint': BPo})
        cdor = rp(cdo) if ok else None
        if cdor:
            ok, comps = T(AT + 'get_components', {'actor': {'refPath': cdor}})
            cnames = set([rp(c).split(':')[-1].replace('_GEN_VARIABLE', '') for c in (comps or [])])
            for c in b['comps']:
                if c['name'] in cnames:
                    continue
                ok, r = T(AT + 'add_component', {'owner': {'refPath': cdor}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': c['name']})
                if not ok:
                    continue
                ref = rp(r)
                nc += 1
                vals = {'StaticMesh': {'refPath': c['mesh']}, 'CastShadow': False,
                        'relativeLocation': '(X=%f,Y=%f,Z=%f)' % tuple(c['loc']), 'relativeRotation': c['rot'],
                        'relativeScale3D': '(X=%f,Y=%f,Z=%f)' % tuple(c['scale'])}
                if c.get('mat'):
                    vals['OverrideMaterials'] = [{'refPath': c['mat']}]
                T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})
                if c.get('coll'):
                    T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({'BodyInstance': {
                        'objectType': 'ECC_Destructible', 'collisionEnabled': 'QueryOnly', 'collisionProfileName': 'Custom',
                        'collisionResponses': {'responseArray': [{'channel': ch, 'response': 'ECR_Overlap'} for ch in
                                                                 ['WorldStatic', 'WorldDynamic', 'Pawn', 'Visibility', 'Camera', 'PhysicsBody', 'Vehicle', 'Destructible']]}}})})
                else:
                    T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({'BodyInstance': {'collisionEnabled': 'NoCollision', 'collisionProfileName': 'NoCollision'}})})
                if c.get('bounds') is not None:
                    T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({'BoundsScale': c['bounds']})})
                if c.get('hidden'):
                    T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({'bHiddenInGame': True})})
                if c.get('sort') is not None:
                    T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({'TranslucencySortPriority': c['sort']})})
    out['comps_nuevos'] = nc
    n0 = len(LOG)
    ok, cr = T(BT + 'compile_blueprint', {'blueprint': BPo})
    out['compile'] = str(cr)[:400] if ok else LOG[n0:n0 + 2]
    return out
def asset_ok(ref):
    pkg = ref.split('.')[0]
    if pkg.startswith('/Script/') or pkg.startswith('/Engine/'):
        return True
    ok, ex = T(AS + 'exists', {'path': pkg})
    return bool(ex)
def filtra(val, faltan):
    if isinstance(val, dict) and 'refPath' in val:
        if asset_ok(val['refPath']):
            return val
        faltan.append(val['refPath'])
        return None
    if isinstance(val, list):
        r = [filtra(x, faltan) for x in val]
        return [x for x in r if x is not None]
    return val
def cdo_mode(b):
    out = {'ok': [], 'fallan': [], 'faltan_assets': []}
    BPo = {'refPath': b['path'] + '.' + b['name']}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': BPo})
    if not ok:
        return {'err': 'sin CDO'}
    cdor = rp(cdo)
    for k, val in b.get('cdo', {}).items():
        v2 = filtra(val, out['faltan_assets'])
        if v2 is None:
            continue
        n0 = len(LOG)
        ok, _ = T(OT + 'set_properties', {'instance': {'refPath': cdor}, 'values': json.dumps({k: v2})})
        (out['ok'] if ok and len(LOG) == n0 else out['fallan']).append(k)
    ok, chk = T(OT + 'get_properties', {'instance': {'refPath': cdor}, 'properties': list(b.get('cdo', {}).keys())[:12]})
    out['canario_lectura'] = str(chk)[:600]
    n0 = len(LOG)
    ok, cr = T(BT + 'compile_blueprint', {'blueprint': BPo})
    out['compile'] = str(cr)[:300] if ok else LOG[n0:n0 + 2]
    return out
def clear(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
    for n in (ns or []):
        r = rp(n)
        if 'FunctionEntry' not in r and 'FunctionResult' not in r:
            T(BT + 'delete_node', {'node': {'refPath': r}})
def grafos(d):
    BP = d['bp']
    wr = {}
    for n in d['order']:
        clear(BP + ':' + n)
        n0 = len(LOG)
        ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':' + n}, 'code': d['codes'][n]})
        wr[n] = 'ok' if ok and len(LOG) == n0 else LOG[n0:n0 + 1]
    if d.get('evg'):
        clear(BP + ':EventGraph')
        n0 = len(LOG)
        ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': BP + ':EventGraph'}, 'code': d['evg']})
        wr['EventGraph'] = 'ok' if ok and len(LOG) == n0 else LOG[n0:n0 + 1]
    n0 = len(LOG)
    ok, c = T(BT + 'compile_blueprint', {'blueprint': {'refPath': BP}})
    return {'writes': wr, 'fallaron': [k for k, v in wr.items() if v != 'ok'], 'compile': str(c)[:1500] if ok else LOG[n0:n0 + 3]}
def run():
    res = {'mode': MODE}
    try:
        ok, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if pie:
            res['err'] = 'PIE corriendo: no se toca nada'
            return res
        ok, lv = T(ST + 'get_current_level', {})
        res['nivel'] = str(lv)[:200]
        if MODE == 'estructura' and NEUTRO not in str(lv):
            res['err'] = 'canario: la estructura se cambia con %s abierto (regla 9); nivel actual %s' % (NEUTRO, str(lv)[:120])
            return res
        spec = read_json(SPEC)
        bps = [b for b in spec['bps'] if not ONLY or b['name'] in ONLY]
        if MODE == 'estructura':
            for b in bps:
                res[b['name']] = estructura(b)
        elif MODE == 'cdo':
            for b in bps:
                res[b['name']] = cdo_mode(b)
        elif MODE == 'grafos':
            dd = read_json(DSL)
            for d in dd['bps']:
                bn = d['bp'].split('.')[-1]
                if not ONLY or bn in ONLY:
                    res[bn] = grafos(d)
        else:
            res['err'] = 'MODE desconocido: ' + MODE
        ok, lv2 = T(ST + 'get_current_level', {})
        res['canario_nivel_igual'] = str(lv2) == str(lv)
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['log'] = LOG[:60]
    T(AS + 'write_file', {'file_path': OUT, 'content': json.dumps(res, indent=1)})
    return {k: (v if k in ('err', 'mode', 'nivel', 'canario_nivel_igual') else '...') for k, v in res.items()}
