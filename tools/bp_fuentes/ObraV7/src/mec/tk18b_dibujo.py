# tk18b_dibujo.py (MEC, 2026-11-23 12:45) · TK-18b: el dibujo V7. NO termina con result=run(). Idempotente (gotcha 489).
# FASE 'mando'   (Test_QuestCtrl): crea BP_TBDirectorV7_NC (hija de BP_TBDirector_NC) con la RECETA DEL TICK (DECISIONES #20;
#                no existe Parent:InstallCtrl por MCP): EventTick = Parent:Tick -> V7ManoTick -> V7VisteR / V7VisteL: si la malla
#                de SM_RHand/SM_LHand (o del gatillo TrigR/TrigL que crea MakeTrig*) no es la del mando v2, la pone + MI_Mando2_SC.
#                Compara antes de escribir (no reescribe cada cuadro). La pose del gatillo (MakeTrig*/TrigStep) no se toca.
# FASE 'colocar' (V7_Surrounding abierto; despues de tk18a_leer 'instancia'): repone TBDirector con la hija, TODOS sus valores
#                (out/tk18_tbdirector_viejo.json), diff, quita el viejo si nadie lo referencia; conteo. NO guarda (se guarda tras PIE).
# FASE 'zonas'   (Test_QuestCtrl): escribe en BP_DrawPaletteV7_SC la funcion pura V7Zona(P) -> (Zona, S): el diseño aprobado
#                (notas/MEC.md "Diseño de los toques"): canal -> ERASER -> colores -> pinceles, marco local de PiezasRaiz.
#                Zona: -1 nada · 0..3 color · 10..13 pincel · 20 ERASER · 30 canal (S = 0..1 grosor).
# FASE 'paleta'  : obsoleta. 18a dio 'literal' y REV eligio la opcion (c): fases 'sondear_montar' y 'montar' (al final del archivo).
# OPCION (c) de REV (13:45): MountPalette sobrescrita como EVENTO en BP_TBDirectorV7_NC (solo la llama DoInstall, sobre self, fuera
#                del Construction Script, como la PoC de TK-01). Cuerpo = los mismos 6 pasos del padre desde fuente propia
#                (tk18b_mountpalette_padre.dsl, volcado vivo de 13:37) con la clase V7 en el spawn y en el cast. Un solo escritor de Palette.
# FASE 'sondear_montar' (Test_QuestCtrl, solo lectura): pines reales del Setup del padre y type_id posibles del spawn/cast.
# FASE 'montar'  (Test_QuestCtrl): BP_TBPaletteV7_SC (hija de BP_TBPalette) y BP_TBDirectorV7_NC si faltan; V7MountPalette;
#                EventMountPalette -> V7MountPalette; compila; VERIFICA nodo por nodo contra el padre (mismos type_id y enlaces salvo
#                spawn y cast); guarda solo si pasa. SPAWN_ID / CAST_ID = los elegidos en 'sondear_montar'.
import json
FASE = 'mando'
SPAWN_ID = ''
CAST_ID = ''
DECISION = ''
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
PARENT = '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C'
DBP = HF + '/BP_TBDirectorV7_NC.BP_TBDirectorV7_NC'
ABP = HF + '/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC'
M2 = '/Game/SoulCharger/ObraV7/Modelos/MandoV2/'
MI = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC.MI_Mando2_SC'
EXCLUIR = ['RootComponent', 'ActorLabel', 'Tags', 'InstanceComponents', 'BlueprintCreatedComponents', 'Owner', 'Instigator', 'AttachParent',
           'AttachSocketName', 'Children', 'ChildActor', 'ChildActorTemplate', 'actorGuid', 'ActorGuid', 'actorInstanceGuid', 'ActorInstanceGuid', 'contentBundleGuid']
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def mesh(n): return '"' + M2 + n + '.' + n + '"'
def neutro():
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    return str(cur) == NEUTRO and pie is False
def viste(lado, GSM):
    hand = '(|GetSM_' + lado + 'Hand)'
    trig = '(Variables|Z-Mando|GetTrig' + lado + ')'
    return ('(fn V7Viste' + lado + ' ()\n'
            '  (if (Utilities|NotEqual(Object) (' + GSM + ' ' + hand + ') ' + mesh('SM_Mando2_Cuerpo_' + lado + '_SC') + ')\n'
            '    (Components|StaticMesh|SetStaticMesh ' + hand + ' ' + mesh('SM_Mando2_Cuerpo_' + lado + '_SC') + ')\n'
            '    (Rendering|Material|SetMaterial ' + hand + ' 0 "' + MI + '"))\n'
            '  (CallFunction|V7Gatillo' + lado + '))')
def gatillo(lado, GSM):
    trig = '(Variables|Z-Mando|GetTrig' + lado + ')'
    return ('(fn V7Gatillo' + lado + ' ()\n'
            '  (Utilities|IsValid ' + trig + '\n'
            '    (:"Is Valid"\n'
            '      (if (Utilities|NotEqual(Object) (' + GSM + ' ' + trig + ') ' + mesh('SM_Mando2_Gatillo_' + lado + '_SC') + ')\n'
            '        (Components|StaticMesh|SetStaticMesh ' + trig + ' ' + mesh('SM_Mando2_Gatillo_' + lado + '_SC') + ')\n'
            '        (Rendering|Material|SetMaterial ' + trig + ' 0 "' + MI + '")))))')
def enganchar(bp, g, ptype, fn):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': bp + ':' + g}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf or []
    if any(i['type_id'] in ('|' + fn, 'CallFunction|' + fn) for i in inf): return 'ya'
    par = [i for i in inf if i['type_id'] == ptype]
    if not par: return 'sin ' + ptype
    p = par[0]; eo = [q for q in p['output_pins'] if q['type_id'] == 'Exec'][0]
    if eo.get('connected_pins'): return 'salida ocupada'
    ok, cn = T(BT + 'create_node', {'graph': {'refPath': bp + ':' + g}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': p['position']['x'] + 400, 'y': p['position']['y']}})
    ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]})
    return T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci[0]['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]
def escribir(bp, fn, code):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + fn}})
    if str(d).count('(') > 2: return 'ya'
    return T(BT + 'write_graph_dsl', {'graph': {'refPath': bp + ':' + fn}, 'code': code})[0]
def mando():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_TBDirectorV7_NC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_TBDirectorV7_NC', 'asset_type': {'refPath': PARENT}})[0]
    B = {'refPath': DBP}
    ok, c = T(BT + 'find_node_types', {'graph': {'refPath': DBP + ':EventGraph'}, 'type_id_filter': 'GetStaticMesh', 'context_pins': []})
    cand = [tid(x) for x in (c or [])]; out['getstaticmesh'] = cand[:4]
    GSM = ([x for x in cand if x.startswith('Components|') and x.endswith('GetStaticMesh')] or [x for x in cand if x.endswith('GetStaticMesh')] or [None])[0]
    if not GSM: out['err'] = 'sin GetStaticMesh'; return out
    FUN = ['V7ManoTick', 'V7VisteR', 'V7VisteL', 'V7GatilloR', 'V7GatilloL']
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f in FUN:
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    codes = [('V7GatilloR', gatillo('R', GSM)), ('V7GatilloL', gatillo('L', GSM)), ('V7VisteR', viste('R', GSM)), ('V7VisteL', viste('L', GSM)),
             ('V7ManoTick', '(fn V7ManoTick ()\n  (CallFunction|V7VisteR)\n  (CallFunction|V7VisteL))')]
    for f, code in codes:
        out[f] = escribir(DBP, f, code)
        if out[f] is False: out['code'] = code[:500]; return out
        T(BT + 'compile_blueprint', {'blueprint': B})
    out['tick'] = enganchar(DBP, 'EventGraph', '|Parent:Tick', 'V7ManoTick')
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': DBP + ':EventGraph'}}); out['eventgraph'] = str(eg)[:400]
    if out['compile_0'] and 'V7ManoTick' in str(eg): out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_TBDirectorV7_NC']})[0]
    return out
def names(sch):
    if isinstance(sch, str):
        try: sch = json.loads(sch)
        except BaseException: return []
    if isinstance(sch, dict):
        if 'properties' in sch and isinstance(sch['properties'], dict): return list(sch['properties'].keys())
        return list(sch.keys())
    if isinstance(sch, list): return [str(x['name']) if isinstance(x, dict) and 'name' in x else str(x) for x in sch]
    return []
def volcar(ref):
    ok, sch = T(OT + 'list_properties', {'instance': {'refPath': ref}}); vals = {}
    for n in names(sch):
        if n in EXCLUIR: continue
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': [n]})
        if ok:
            try: vals[n] = json.loads(v)[n] if isinstance(v, str) else v
            except BaseException: vals[n] = v
    return vals
def colocar():
    out = {}
    ok, cur = T(SC + 'get_current_level', {})
    if 'V7_Surrounding' not in str(cur): return {'err': 'abrir V7_Surrounding'}
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk18_tbdirector_viejo.json'})
    viejo = json.loads(s)
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); acts = [rp(x) for x in (a or [])]
    out['antes'] = len(acts)
    olds = [x for x in acts if 'BP_TBDirector_NC_C' in x]
    news = [x for x in acts if 'BP_TBDirectorV7_NC_C' in x]
    if news: NEW = news[0]
    else:
        ok, n = T(SC + 'add_to_scene_from_asset', {'asset_path': HF + '/BP_TBDirectorV7_NC', 'name': 'BP_TBDirectorV7_NC_C_0', 'xform': viejo['_xf']})
        if not ok: out['err'] = 'no se coloco'; return out
        NEW = rp(n[0] if isinstance(n, list) else n)
    T(AC + 'set_actor_transform', {'actor': {'refPath': NEW}, 'xform': viejo['_xf'], 'worldspace': True})
    for t in (viejo['_tags'] or []): T(AC + 'add_tag', {'actor': {'refPath': NEW}, 'tag': str(t)})
    corto = olds[0].split('.')[-1] if olds else 'BP_TBDirector_NC_C_0'
    nuevo = volcar(NEW); cop = []; fal = []; prop = []
    for k, v in viejo['actor'].items():
        if k not in nuevo or json.dumps(nuevo[k], sort_keys=True) == json.dumps(v, sort_keys=True): continue
        if (corto + '.') in json.dumps(v) or (corto + '"') in json.dumps(v): prop.append(k); continue
        ok, _ = T(OT + 'set_properties', {'instance': {'refPath': NEW}, 'values': json.dumps({k: v})})
        (cop if ok else fal).append(k)
    desp = volcar(NEW)
    dif = [k for k, v in viejo['actor'].items() if k in desp and json.dumps(desp[k], sort_keys=True) != json.dumps(v, sort_keys=True) and k not in prop]
    out.update({'new': NEW.split('.')[-1], 'copiadas': cop[:20], 'fallas': fal, 'distintas': dif[:12], 'propias': prop[:12]})
    if olds and not fal and not dif:
        out['rm'] = T(SC + 'remove_from_scene', {'actor': {'refPath': olds[0]}})[0]
        if viejo['_label']: T(AC + 'set_label', {'actor': {'refPath': NEW}, 'label': str(viejo['_label'])})
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); out['despues'] = len(a or [])
    T(AS + 'write_file', {'file_path': O + 'tk18_tbdirector_poner.json', 'content': json.dumps(out)})
    return out
# Zonas del diseño aprobado (cm, marco local de PiezasRaiz, ejes de Unreal). Orden: canal -> ERASER -> colores -> pinceles.
COLORES = [(-8.09, -2.17), (-2.79, -0.42), (2.79, -0.42), (8.09, -2.17)]
PINCELES = [(-9.66, 6.34), (-3.29, 7.99), (3.29, 7.99), (9.66, 6.34)]
def zona_py(x, y, z):
    # gemela en Python de V7Zona (para la prueba en seco y para comparar con el PIE)
    d = ((x) ** 2 + (y + 17.8) ** 2) ** 0.5
    phi = __import__('math').atan2(x, y + 17.8)
    if abs(d - 11.8) <= 1.2 and abs(phi) <= 0.593 and 2.5 <= z <= 6.5: return 30, max(0.0, min(1.0, (phi + 0.593) / 1.186))
    if (x ** 2 + (y + 12.2) ** 2) ** 0.5 <= 1.5 and 3.15 <= z <= 7.65: return 20, 0.0
    for i, (cx, cy) in enumerate(COLORES):
        if abs(x - cx) <= 2.3 and abs(y - cy) <= 1.9 and 2.0 <= z <= 6.5: return i, 0.0
    for i, (cx, cy) in enumerate(PINCELES):
        if abs(x - cx) <= 2.7 and abs(y - cy) <= 2.2 and 1.1 <= z <= 5.6: return 10 + i, 0.0
    return -1, 0.0
def zona_dsl():
    s = '(fn V7Zona (P)\n  (bind _x (.x P))\n  (bind _y (.y P))\n  (bind _z (.z P))\n  (bind _phi (Math|Trig|Atan2(Radians) _x (+ _y 17.8)))\n'
    s += '  (bind _d (Math|Float|Sqrt (+ (* _x _x) (* (+ _y 17.8) (+ _y 17.8)))))\n'
    s += '  (Variables|Default|SetZonaS (Math|Float|Clamp(Float) (/ (+ _phi 0.593) 1.186) 0.0 1.0))\n'
    s += '  (Variables|Default|SetZona\n    (select (and (<= (Math|Float|Absolute(Float) (- _d 11.8)) 1.2) (<= (Math|Float|Absolute(Float) _phi) 0.593) (>= _z 2.5) (<= _z 6.5)) 30\n'
    s += '    (select (and (<= (Math|Float|Sqrt (+ (* _x _x) (* (+ _y 12.2) (+ _y 12.2)))) 1.5) (>= _z 3.15) (<= _z 7.65)) 20\n'
    cierre = 2
    for i, (cx, cy) in enumerate(COLORES):
        s += '    (select (and (<= (Math|Float|Absolute(Float) (- _x %s)) 2.3) (<= (Math|Float|Absolute(Float) (- _y %s)) 1.9) (>= _z 2.0) (<= _z 6.5)) %d\n' % (cx, cy, i); cierre += 1
    for i, (cx, cy) in enumerate(PINCELES):
        s += '    (select (and (<= (Math|Float|Absolute(Float) (- _x %s)) 2.7) (<= (Math|Float|Absolute(Float) (- _y %s)) 2.2) (>= _z 1.1) (<= _z 5.6)) %d\n' % (cx, cy, 10 + i); cierre += 1
    s += '    -1' + ')' * cierre + '))'
    return s
def zonas():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_DrawPaletteV7_SC'})
    if not ex: out['err'] = 'BP_DrawPaletteV7_SC no existe todavia (se crea en 18b con PiezasRaiz)'; out['dsl'] = zona_dsl()[:300]; return out
    B = {'refPath': ABP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    if '"Zona"' not in sv and "'Zona'" not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'Zona', 'type_name': 'int'})
    if 'ZonaS' not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'ZonaS', 'type_name': 'float'})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B})
    if ':V7Zona"' not in json.dumps(gl):
        T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': 'V7Zona'}); T(BT + 'compile_blueprint', {'blueprint': B})
        T(BT + 'add_struct_function_param', {'graph': {'refPath': ABP + ':V7Zona'}, 'param_name': 'P', 'struct_type': '/Script/CoreUObject.Vector', 'input_param': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    out['V7Zona'] = escribir(ABP, 'V7Zona', zona_dsl())
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    return out
def prueba_zonas():
    # control positivo (centro de cada tecla) y negativo (1 cm fuera); s = 0,55 en la perilla de piezas.json
    r = {}
    for i, (cx, cy) in enumerate(COLORES): r['color%d' % i] = [zona_py(cx, cy, 3.5)[0], zona_py(cx, cy + 1.9 + 1.0, 3.5)[0]]
    for i, (cx, cy) in enumerate(PINCELES): r['pincel%d' % i] = [zona_py(cx, cy, 2.6)[0], zona_py(cx, cy + 2.2 + 1.0, 2.6)[0]]
    r['eraser'] = [zona_py(0, -12.2, 4.65)[0], zona_py(0, -12.2 + 1.5 + 1.0, 4.65)[0]]
    z, s = zona_py(0.70, -6.02, 4.0); r['perilla_055'] = [z, round(s, 3)]
    return r
# ---- opcion (c): MountPalette como evento en la hija ----
TBPAL = '/SC_Draw/Blueprints/BP_TBPalette.BP_TBPalette'
PBP = HF + '/BP_TBPaletteV7_SC.BP_TBPaletteV7_SC'
PADRE_MP = '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC:MountPalette'
def _infos(gref):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': gref}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); return inf or []
def _firma(inf):
    # por nodo: (type_id, [(pin, tipos de los nodos conectados, valor)]) ordenado -> comparar padre e hija nodo por nodo
    ids = {json.dumps(i['node'], sort_keys=True): i['type_id'] for i in inf}
    f = []
    for i in inf:
        pins = []
        for p in i['input_pins']:
            src = [ids.get(json.dumps(c['node'], sort_keys=True), '?') for c in (p.get('connected_pins') or [])]
            pins.append([p['name'], sorted(src), str(p['value'] if 'value' in p else '')[:80]])
        f.append([i['type_id'], sorted(pins)])
    return sorted(f, key=lambda x: json.dumps(x))
def sondear_montar():
    out = {}
    inf = _infos(PADRE_MP)
    out['padre_tipos'] = [i['type_id'] for i in inf]
    ids = {json.dumps(i['node'], sort_keys=True): i['type_id'] for i in inf}
    st = [i for i in inf if i['type_id'].endswith('|Setup')]
    if st:
        out['setup'] = [[p['name'], p['type_id'], [ids.get(json.dumps(c['node'], sort_keys=True), '?') for c in (p.get('connected_pins') or [])]] for p in st[0]['input_pins']]
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_TBDirectorV7_NC'})
    G = {'refPath': (DBP + ':EventGraph') if ex else PADRE_MP}
    for f in ('SpawnActor', 'CastToBP_TBPalette'):
        ok, c = T(BT + 'find_node_types', {'graph': G, 'type_id_filter': f, 'context_pins': []})
        out[f] = [tid(x) for x in (c or [])][:8]
    return out
def cuerpo_v7(setup_pins):
    # setup_pins: [(pin, fuente)] con fuente en pal/tool/tip -> keywords, nunca posicionales (gotchas 394/654)
    src = {'pal': '_asbp', 'tool': '(Variables|Default|GetTBTool)', 'tip': '(|GetSM_Tip)'}
    setup = ' '.join(':' + p + ' ' + src[s] for p, s in setup_pins)
    return ('(fn V7MountPalette ()\n'
            '  (bind _leftgrip (Variables|Default|GetLeftGrip))\n'
            '  (bind _sm_lhand (|GetSM_LHand))\n'
            '  (Utilities|IsValid _leftgrip\n'
            '    (:"Is Valid"\n'
            '      (bind _returnvalue (' + SPAWN_ID + ' "' + PBP + '_C" (Math|Transform|MakeTransform (Math|Vector|Vector_Zero)) "AlwaysSpawn" "MultiplyWithRoot" 0 0))\n'
            '      (bind _asbp (' + CAST_ID + ' _returnvalue))\n'
            '      (Variables|Default|SetPalette _asbp)\n'
            '      (Transformation|AttachActorToComponent _asbp _leftgrip "None" "SnapToTarget" "SnapToTarget" "KeepWorld")\n'
            '      (Class|BPCTBToolNC|Setup ' + setup + ')\n'
            '      (Transformation|AttachComponentToComponent _sm_lhand _leftgrip)\n'
            '      (Rendering|SetVisibility _sm_lhand true))))')
def _norm(f):
    s = json.dumps(f)
    for a, b in ((SPAWN_ID, 'SPAWN'), ('Game|SpawnActorBPTBPalette', 'SPAWN'), (CAST_ID, 'CAST'), ('Utilities|Casting|CastToBP_TBPalette', 'CAST'),
                 ('|V7MountPalette', '|MountPalette'), (PBP + '_C', 'CLASE'), (TBPAL + '_C', 'CLASE')):
        if a: s = s.replace(a, b)
    return json.loads(s)
def montar():
    out = {}
    if not SPAWN_ID or not CAST_ID: return {'err': 'poner SPAWN_ID y CAST_ID (salen de sondear_montar)'}
    inf = _infos(PADRE_MP)
    ids = {json.dumps(i['node'], sort_keys=True): i['type_id'] for i in inf}
    st = [i for i in inf if i['type_id'].endswith('|Setup')]
    if not st: return {'err': 'no encuentro Setup en MountPalette del padre'}
    sp = []
    for p in st[0]['input_pins']:
        if p['type_id'] == 'Exec': continue
        fu = [ids.get(json.dumps(c['node'], sort_keys=True), '') for c in (p.get('connected_pins') or [])]
        if not fu: continue
        s = 'tool' if any('TBTool' in x for x in fu) else 'tip' if any('SM_Tip' in x for x in fu) else 'pal' if any('Cast' in x for x in fu) else None
        if s is None: return {'err': 'fuente desconocida en Setup.' + p['name'], 'fu': fu}
        sp.append((p['name'], s))
    out['setup_pins'] = sp
    if sorted(s for _, s in sp) != ['pal', 'tip', 'tool']:
        out['err'] = 'el Setup del padre no tiene las 3 fuentes esperadas (paleta, TBTool, SM_Tip): parar y mirar sondear_montar'; return out
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_TBPaletteV7_SC'})
    if not ex: return dict(out, err='falta BP_TBPaletteV7_SC: crearla antes con tk18b_paleta.py crear_tbpal (regla 4: un asset por script)')
    T(BT + 'compile_blueprint', {'blueprint': {'refPath': PBP}})
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_TBDirectorV7_NC'})
    if not ex: out['create_dir'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_TBDirectorV7_NC', 'asset_type': {'refPath': PARENT}})[0]
    B = {'refPath': DBP}
    ok, gl = T(BT + 'list_graphs', {'blueprint': B})
    if ':V7MountPalette"' not in json.dumps(gl): T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': 'V7MountPalette'})
    T(BT + 'compile_blueprint', {'blueprint': B})
    code = cuerpo_v7(sp); out['code'] = code
    out['write'] = escribir(DBP, 'V7MountPalette', code)
    if out['write'] is False: return out
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': DBP + ':EventGraph'}})
    if 'EventMountPalette' not in str(eg): T(BT + 'add_event', {'blueprint': B, 'event_name': 'MountPalette'})
    out['wire'] = enganchar(DBP, 'EventGraph', 'AddEvent|EventMountPalette', 'V7MountPalette')
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    fp = _norm(_firma(inf)); fh = _norm(_firma(_infos(DBP + ':V7MountPalette')))
    out['nodos'] = [len(fp), len(fh)]
    out['igual_nodo_por_nodo'] = fp == fh
    if not out['igual_nodo_por_nodo']:
        out['solo_padre'] = [x for x in fp if x not in fh][:4]; out['solo_hija'] = [x for x in fh if x not in fp][:4]
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': DBP + ':EventGraph'}}); out['eventgraph'] = str(eg)[:300]
    if out['compile_0'] and out['igual_nodo_por_nodo'] and 'V7MountPalette' in str(eg):
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_TBDirectorV7_NC']})[0]
    return out
def plano(d):
    # regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples; lo demas va como texto JSON
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def run():
  return plano(_run())
def _run():
  try:
    if FASE in ('mando', 'zonas') and not neutro(): return {'err': 'no neutro o PIE'}
    if FASE == 'mando': r = mando()
    elif FASE == 'colocar': r = colocar()
    elif FASE == 'zonas': r = zonas()
    elif FASE == 'prueba': r = prueba_zonas()
    elif FASE in ('sondear_montar', 'montar'):
        if not neutro(): return {'err': 'no neutro o PIE'}
        r = sondear_montar() if FASE == 'sondear_montar' else montar()
    else: r = {'err': 'FASE'}
    r['fase'] = FASE; r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
