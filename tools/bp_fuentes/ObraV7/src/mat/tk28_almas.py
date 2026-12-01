import json
# tk28_almas.py - MAT V7-206 / TK-28: las 5 almas soul_pick de V7_Hall pasan a la hija BP_ProtoSoulV7_SC con los MISMOS
# valores de instancia. Se pega ENTERO en execute_tool_script; la tool llama a run() (gotcha 493). Nunca levanta.
# Spawnear y quitar actores NO va aca (gotcha 383): son llamadas directas entre 'leer' y 'copiar', y despues de 'copiar'.
# MODE = 'leer'   -> solo lectura: por alma (tag soul_pick) etiqueta, transform, tags, carpeta, y las variables del BP
#                    cuyo valor en la instancia difiere del CDO (+ transform relativo de Body y HoverGizmo). -> out/mat/tk28_antes.json
#        'ocultar'-> (despues de 'copiar' con todas_ok) las 5 VIEJAS no se quitan (regla: sacar actores se pregunta; director):
#                    tags sin soul_pick/soul_idx_N + V7Off, bHidden, sin colision, Body/HoverGizmo bVisible false (receta TK-13).
#                    -> out/mat/tk28_ocultas.json
#        'pie'    -> con PIE/Simulate corriendo (REV): Souls del selector en el mundo de PIE = 5, todas BP_ProtoSoulV7_SC, y
#                    el padre del MID del Body de cada nueva en PIE = M_ProtoSoulV7_SC. -> out/mat/tk28_pie.json
#        'copiar' -> para cada alma nueva (BP_ProtoSoulV7_SC, emparejada por PAR en el orden de 'leer'): tags, carpeta y
#                    los valores leidos; relee y compara; lee el material EFECTIVO del Body (padre del MID). -> out/mat/tk28_copia.json
MODE = 'leer'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/'
BP = '/Game/SoulCharger/Core/ProtoSoul/BP_ProtoSoul_SC.BP_ProtoSoul_SC'
CDO = '/Game/SoulCharger/Core/ProtoSoul/BP_ProtoSoul_SC.Default__BP_ProtoSoul_SC_C'
NUEVA = 'BP_ProtoSoulV7_SC_C'
COMPS = ['Body', 'HoverGizmo']
CPROPS = ['relativeLocation', 'relativeRotation', 'relativeScale3D']
LOG = []
def T(name, payload):
    try:
        v = execute_tool(name, json.dumps(payload))['returnValue']
        try:
            v = json.loads(json.dumps(v))
        except BaseException:
            pass
        return True, v
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None
def G(ref, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': props})
    if not ok or v is None:
        return None
    try:
        return json.loads(v) if isinstance(v, str) else v
    except BaseException:
        return None
def NZ(v):
    """forma normal para comparar: 0 y 0.0 iguales, floats a 5 decimales"""
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, (int, float)):
        return round(float(v), 5)
    if isinstance(v, dict):
        return {k: NZ(v[k]) for k in v}
    if isinstance(v, list):
        return [NZ(x) for x in v]
    return v
def EQ(a, b):
    return json.dumps(NZ(a), sort_keys=True) == json.dumps(NZ(b), sort_keys=True)
def KI(d, name):
    """lectura sin distinguir mayusculas (el MCP puede devolver 'tags' o 'Tags')"""
    if not d:
        return None
    for k in d:
        if k.lower() == name.lower():
            return d[k]
    return None
def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]
def almas(clase):
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': 'soul_pick', 'collision_channels': []})
    refs = [x['refPath'] for x in (a or [])]
    return [r for r in refs if (clase in r.rsplit('.', 1)[1])]
def nombres_vars():
    ok, v = T(BT + 'list_variables', {'blueprint': {'refPath': BP}})
    out = []
    for x in (v or []):
        if isinstance(x, dict):
            n = x['name'] if 'name' in x else (x['Name'] if 'Name' in x else None)
        else:
            n = str(x)
        if n:
            out.append(n)
    return out
def run():
  try:
    if MODE == 'leer':
        return leer()
    if MODE == 'copiar':
        return copiar()
    if MODE == 'ocultar':
        return ocultar()
    if MODE == 'pie':
        return pie()
    return {'err': 'MODE'}
  except BaseException as e:
    return {'err': 'run :: ' + str(e)[:300], 'log': LOG}
def leer():
    viejas = [r for r in almas('BP_ProtoSoul_SC_C') if 'V7' not in r.rsplit('.', 1)[1]]
    vs = nombres_vars()
    base = G(CDO, vs) or {}
    res = []
    for r in viejas:
        d = {'ref': r}
        d['xform'] = T('editor_toolset.toolsets.actor.ActorTools.get_actor_transform', {'actor': {'refPath': r}})[1]
        g = G(r, ['Tags', 'ActorLabel']) or {}
        d['tags'] = KI(g, 'Tags')
        d['label'] = KI(g, 'ActorLabel')
        inst = G(r, vs) or {}
        d['vars'] = {k: inst[k] for k in inst if not EQ(inst[k], KI(base, k))}
        d['comps'] = {}
        for c in COMPS:
            ci = G(r + '.' + c, CPROPS)
            cb = G(CDO.rsplit('.', 1)[0] + '.Default__BP_ProtoSoul_SC_C.' + c, CPROPS) or {}
            if ci:
                d['comps'][c] = {k: ci[k] for k in ci if not EQ(ci[k], KI(cb, k))}
        res.append(d)
    ok, n = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    out = {'n_almas': len(res), 'n_vars_bp': len(vs), 'actores_nivel': len(n or []), 'almas': res, 'log': LOG[:20]}
    T(AS + 'write_file', {'file_path': OUT + 'tk28_antes.json', 'content': json.dumps(out, indent=1)})
    return {'n_almas': len(res), 'n_vars_bp': len(vs), 'actores_nivel': out['actores_nivel'],
            'resumen': [[x['label'], x['tags'], sorted(x['vars'].keys()), x['comps']] for x in res], 'log': LOG[:20]}
def copiar():
    ok, txt = T(AS + 'read_file', {'file_path': OUT + 'tk28_antes.json'})
    antes = json.loads(txt)['almas']
    nuevas = almas(NUEVA)
    if len(nuevas) != len(antes):
        # las nuevas todavia no tienen el tag: se buscan por clase en el nivel
        ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
        nuevas = [x['refPath'] for x in (a or []) if NUEVA in x['refPath'].rsplit('.', 1)[1]]
    if len(nuevas) != len(antes):
        return {'err': 'hay %d nuevas y %d viejas: no se copia nada' % (len(nuevas), len(antes)), 'log': LOG}
    res = []
    for old, new in zip(antes, nuevas):
        d = {'vieja': old['label'], 'nueva': new.rsplit('.', 1)[1]}
        if old['tags'] is not None:
            d['tags'] = S(new, {'Tags': old['tags']})
        if old['label']:
            S(new, {'ActorLabel': old['label'] + '_V7'})
        okv, malos = 0, []
        for k, v in old['vars'].items():
            if S(new, {k: v}):
                okv += 1
            else:
                malos.append(k)
        for c, vals in old['comps'].items():
            if vals:
                S(new + '.' + c, vals)
        re = G(new, list(old['vars'].keys())) or {}
        dif = [k for k in old['vars'] if not EQ(KI(re, k), old['vars'][k])]
        d['vars'] = '%d de %d' % (okv, len(old['vars']))
        d['no_puestos'] = malos
        d['distintos_al_releer'] = dif
        g = G(new, ['Tags']) or {}
        d['tags_releidos'] = KI(g, 'Tags')
        b = G(new + '.Body', ['overrideMaterials']) or {}
        om = KI(b, 'overrideMaterials') or []
        d['body_mat'] = om
        par = None
        if om and isinstance(om[0], dict) and 'refPath' in om[0]:
            par = KI(G(om[0]['refPath'], ['Parent']), 'Parent')
        d['mid_padre'] = par
        d['ok'] = (not malos) and (not dif) and par is not None and 'M_ProtoSoulV7_SC' in json.dumps(par)
        res.append(d)
    out = {'almas': res, 'todas_ok': all(x['ok'] for x in res), 'log': LOG[:20]}
    T(AS + 'write_file', {'file_path': OUT + 'tk28_copia.json', 'content': json.dumps(out, indent=1)})
    return out
def ocultar():
    ok, txt = T(AS + 'read_file', {'file_path': OUT + 'tk28_copia.json'})
    if not ok or not json.loads(txt)['todas_ok']:
        return {'err': 'la copia no esta OK: no se oculta nada', 'log': LOG}
    ok, txt = T(AS + 'read_file', {'file_path': OUT + 'tk28_antes.json'})
    antes = json.loads(txt)['almas']
    res = []
    for old in antes:
        r = old['ref']
        tags = [t for t in (old['tags'] or []) if t != 'soul_pick' and not str(t).startswith('soul_idx_')] + ['V7Off']
        d = {'vieja': old['label']}
        d['tags'] = S(r, {'Tags': tags})
        d['hidden'] = S(r, {'bHidden': True})
        d['colision'] = S(r, {'bActorEnableCollision': False})
        for c in COMPS:
            S(r + '.' + c, {'bVisible': False})
        g = G(r, ['Tags', 'bHidden', 'bActorEnableCollision']) or {}
        b = G(r + '.Body', ['bVisible']) or {}
        d['releido'] = [KI(g, 'Tags'), KI(g, 'bHidden'), KI(g, 'bActorEnableCollision'), KI(b, 'bVisible')]
        rt = KI(g, 'Tags') or []
        d['ok'] = ('V7Off' in rt and 'soul_pick' not in rt and not any(str(t).startswith('soul_idx_') for t in rt)
                   and KI(g, 'bHidden') is True and KI(g, 'bActorEnableCollision') is False and KI(b, 'bVisible') is False)
        res.append(d)
    quedan = almas('BP_ProtoSoul')
    out = {'almas': res, 'todas_ok': all(x['ok'] for x in res),
           'con_soul_pick_ahora': [q.rsplit('.', 1)[1] for q in quedan], 'log': LOG[:20]}
    T(AS + 'write_file', {'file_path': OUT + 'tk28_ocultas.json', 'content': json.dumps(out, indent=1)})
    return out
def pie():
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    refs = [x['refPath'] for x in (a or [])]
    pick = [r for r in refs if 'BP_SoulPicker_SC_C' in r.rsplit('.', 1)[1]]
    nuevas = [r for r in refs if NUEVA in r.rsplit('.', 1)[1]]
    if not pick:
        return {'err': 'no hay selector en el nivel', 'log': LOG}
    def P(r):
        a_, b_ = r.split(':', 1)
        pkg, obj = a_.rsplit('/', 1)
        return pkg + '/UEDPIE_0_' + obj + ':' + b_
    g = G(P(pick[0]), ['Souls']) or {}
    souls = KI(g, 'Souls') or []
    clases = [str(x['refPath'] if isinstance(x, dict) and 'refPath' in x else x).rsplit('.', 1)[-1] for x in souls]
    mids = {}
    for r in nuevas:
        b = G(P(r) + '.Body', ['overrideMaterials']) or {}
        om = KI(b, 'overrideMaterials') or []
        par = KI(G(om[0]['refPath'], ['Parent']), 'Parent') if om and isinstance(om[0], dict) and 'refPath' in om[0] else None
        mids[r.rsplit('.', 1)[1]] = par
    out = {'selector': pick[0].rsplit('.', 1)[1], 'n_souls': len(souls), 'souls': clases,
           'todas_v7': len(souls) == 5 and all('BP_ProtoSoulV7_SC' in c for c in clases),
           'mid_padres_pie': mids, 'mids_ok': len(mids) == 5 and all(m and 'M_ProtoSoulV7_SC' in json.dumps(m) for m in mids.values()),
           'log': LOG[:20]}
    out['ok'] = out['todas_v7'] and out['mids_ok']
    T(AS + 'write_file', {'file_path': OUT + 'tk28_pie.json', 'content': json.dumps(out, indent=1)})
    return out
