# tk39_arte_fases.py (MEC 18:50) · BP_DrawPaletteV7_SC en fases CORTAS (la de crear_arte duro 55,6 s y la de V7Tecla+V7PalTick 60,7 s).
# NO termina con result=run(). Nivel neutro, sin PIE. Un asset por corrida (solo BP_DrawPaletteV7_SC). Idempotente.
#  'getters' : resuelve UNA vez los 15 getters del estado + InkArc y los guarda en out/tk39_getters.json (la parte lenta, sola).
#  'base'    : crea la hija, variables (PiezasEscala, bShowInkArc), PiezasRaiz + 11 piezas, grafos vacios; CDO (escala, sonidos, bShowInkArc false).
#  'apply'   : escribe V7PalApply (lee las clases de los componentes viejos: 15 get_class, rapido).
#  'tecla'   : escribe V7Tecla.   'tick': escribe V7PalTick.   (una funcion por corrida; usan out/tk39_getters.json)
#  'enganche': CS -> V7PalApply; Tick -> V7PalTick con Dt (del EventTick); compila; guarda si compila y todo esta conectado.
#  'tinta'   : D25. V7Tinta (si InkArc es valido: SetVisibility(InkArc, bShowInkArc)) enganchada DESPUES de V7PalTick; CDO bShowInkArc
#              false; compila; guarda. El arco lo crea el padre en runtime (InitArt -> InkBuild -> InkEnsure, ProceduralMesh): no hay plantilla.
import json, time
FASE = 'getters'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
DP = '/SC_Draw/Blueprints/BP_DrawPalette_SC.BP_DrawPalette_SC'
ABP = HF + '/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC'
MOD = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/'
MAT = '/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteTerr4_SC.M_PaletteTerr4_SC'
AUD = '/Game/SoulCharger/ObraV7/Audio/Objetos/'
ROLL = -6.923
VIEJOS = ['Base', 'Color0', 'Color1', 'Color2', 'Color3', 'Brush0', 'Brush1', 'Brush2', 'Brush3', 'Undo', 'Redo', 'Knob', 'Slider', 'Swatch']
PIEZAS = [('PZPlate', 'SM_PaletteTerr4_Plate_SC', (0.0, 0.0, 0.0), 0.0),
          ('PZColor0', 'SM_PaletteTerr4_Color0_SC', (-8.085, -2.167, 3.545), ROLL), ('PZColor1', 'SM_PaletteTerr4_Color1_SC', (-2.788, -0.422, 3.465), ROLL),
          ('PZColor2', 'SM_PaletteTerr4_Color2_SC', (2.788, -0.422, 3.465), ROLL), ('PZColor3', 'SM_PaletteTerr4_Color3_SC', (8.085, -2.167, 3.545), ROLL),
          ('PZBrush0', 'SM_PaletteTerr4_Brush0_SC', (-9.663, 6.338, 2.729), ROLL), ('PZBrush1', 'SM_PaletteTerr4_Brush1_SC', (-3.291, 7.991, 2.582), ROLL),
          ('PZBrush2', 'SM_PaletteTerr4_Brush2_SC', (3.291, 7.991, 2.582), ROLL), ('PZBrush3', 'SM_PaletteTerr4_Brush3_SC', (9.663, 6.338, 2.729), ROLL),
          ('PZErase', 'SM_PaletteTerr4_Erase_SC', (0.0, -12.2, 4.653), ROLL), ('PZKnob', 'SM_PaletteTerr4_ScaleKnob_SC', (0.7, -6.021, 3.742), ROLL)]
ESTADO = ['SelectedColor', 'SelectedBrush', 'HoverColor', 'HoverBrush', 'HoverUndo', 'UndoPulse', 'Thickness',
          'KeyLift', 'HoverLift', 'PressDepth', 'PressGlow', 'SelGlow', 'HoverGlow', 'BaseGlow', 'AnimRate', 'InkArc']
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def leer_g():
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk39_getters.json'})
    try: return json.loads(s)
    except BaseException: return None
def getters():
    m = {}
    for n in ESTADO:
        if time.time() - T0[0] > 40: return {'corte': n, 'parcial': m}
        ok, c = T(BT + 'find_node_types', {'graph': {'refPath': ABP + ':V7PalTick'}, 'type_id_filter': 'Get' + n, 'context_pins': []})
        ids = [tid(x) for x in (c or []) if tid(x).endswith('|Get' + n) and tid(x).startswith('Variables|')]
        m[n] = ids[0] if ids else None
    falt = [k for k, v in m.items() if not v]
    if not falt: T(AS + 'write_file', {'file_path': O + 'tk39_getters.json', 'content': json.dumps(m)})
    return {'G': m, 'faltan': falt}
def base():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_DrawPaletteV7_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_DrawPaletteV7_SC', 'asset_type': {'refPath': DP + '_C'}})[0]
    B = {'refPath': ABP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    if 'PiezasEscala' not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'PiezasEscala', 'type_name': 'float'})
    if 'bShowInkArc' not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': 'bShowInkArc', 'type_name': 'bool'})
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}}); have = json.dumps([rp(c) for c in (cs or [])])
    if 'PiezasRaiz' not in have: T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.SceneComponent'}, 'name': 'PiezasRaiz'})
    for c, _, _, _ in PIEZAS:
        if (c + '_GEN') not in have: T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': c})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f in ('V7PalApply', 'V7PalTick', 'V7Tecla', 'V7Tinta'):
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    params('V7PalTick', [('Dt', 'float')])
    params('V7Tecla', [('C', 'smc'), ('BaseZ', 'float'), ('Lift', 'float'), ('Glow', 'float'), ('Dt', 'float')])
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
    for k, v in (('PiezasEscala', 1.0), ('bShowInkArc', False), ('AppearSound', {'refPath': AUD + 'PaletteIn_SC.PaletteIn_SC'}), ('VanishSound', {'refPath': AUD + 'PaletteOut_SC.PaletteOut_SC'})):
        T(OT + 'set_properties', {'instance': {'refPath': rp(cdo)}, 'values': json.dumps({k: v})})
    T(BT + 'compile_blueprint', {'blueprint': B})
    return out
def params(fn, lista):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': ABP + ':' + fn}})
    for n, t in lista:
        if (' ' + n + ' ') in str(d) or ('(' + n + ' ') in str(d) or (' ' + n + ')') in str(d) or ('(' + n + ')') in str(d): continue
        if t == 'smc': T(BT + 'add_object_function_param', {'graph': {'refPath': ABP + ':' + fn}, 'param_name': n, 'object_class': '/Script/Engine.StaticMeshComponent', 'input_param': True})
        else: T(BT + 'add_function_param', {'graph': {'refPath': ABP + ':' + fn}, 'param_name': n, 'param_type': t, 'input_param': True})
def escribir(fn, code):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': ABP + ':' + fn}})
    if str(d).count('(') > 3: return 'ya'
    return T(BT + 'write_graph_dsl', {'graph': {'refPath': ABP + ':' + fn}, 'code': code})[0]
def apply_dsl():
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': DP}})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    clases = {}
    for c in (cs or []):
        r = rp(c); n = r.split('.')[-1].split(':')[-1].replace('_GEN_VARIABLE', '')
        ok, k = T(OT + 'get_class', {'instance': {'refPath': r}}); clases[n] = str(k)[-40:]
    G = lambda c: '(Variables|Default|Get' + c + ')'
    s = '(fn V7PalApply ()\n'
    for v in VIEJOS:
        k = clases.get(v, '')
        if 'StaticMeshComponent' in k: s += '  (Components|StaticMesh|SetStaticMesh ' + G(v) + ')\n'
        elif k: s += '  (Rendering|SetHiddenInGame ' + G(v) + ' true)\n'
    s += '  (Transformation|AttachComponentToComponent (Variables|Default|GetPiezasRaiz) (Variables|Default|GetDefaultSceneRoot))\n'
    for c, mesh, (x, y, z), roll in PIEZAS:
        s += ('  (Transformation|AttachComponentToComponent %s (Variables|Default|GetPiezasRaiz))\n  (Components|StaticMesh|SetStaticMesh %s "%s%s.%s")\n'
              '  (Rendering|Material|SetMaterial %s 0 "%s")\n  (Transformation|SetRelativeLocation %s (Math|Vector|MakeVector %s %s %s))\n'
              '  (Transformation|SetRelativeRotation %s (Math|Rotator|MakeRotator %s 0.0 0.0))\n  (Collision|SetCollisionEnabled %s "NoCollision")\n'
              '  (Rendering|Material|SetScalarParameterValueOnMaterials %s "ArmadoT" 1.5)\n'
              % (G(c), G(c), MOD, mesh, mesh, G(c), MAT, G(c), x, y, z, G(c), roll, G(c), G(c)))
    s += '  (Transformation|SetRelativeScale3D (Variables|Default|GetPiezasRaiz) (Math|Vector|MakeVector (Variables|Default|GetPiezasEscala) (Variables|Default|GetPiezasEscala) (Variables|Default|GetPiezasEscala))))'
    return s
def tecla_dsl(G):
    return ('(fn V7Tecla (C BaseZ Lift Glow Dt)\n  (bind _l (Class|SceneComponent|GetRelativeLocation C))\n'
            '  (Transformation|SetRelativeLocation C (Math|Vector|MakeVector (.x _l) (.y _l) (Math|Interpolation|FInterpTo (.z _l) (+ BaseZ Lift) Dt (' + G['AnimRate'] + '))))\n'
            '  (Rendering|Material|SetScalarParameterValueOnMaterials C "SelfGlow" Glow))')
def tick_dsl(G):
    g = lambda n: '(' + G[n] + ')'
    s = '(fn V7PalTick (Dt)\n  (bind _s (Transformation|GetActorScale3D))\n  (bind _sg (select (< (* (.x _s) (* (.y _s) (.z _s))) 0.0) -1.0 1.0))\n'
    s += '  (bind _e (Variables|Default|GetPiezasEscala))\n  (Transformation|SetRelativeScale3D (Variables|Default|GetPiezasRaiz) (Math|Vector|MakeVector (* _sg _e) _e _e))\n'
    for base, sel_v, hov_v, off in (('PZColor', 'SelectedColor', 'HoverColor', 1), ('PZBrush', 'SelectedBrush', 'HoverBrush', 5)):
        for i in range(4):
            sel = '(== ' + g(sel_v) + ' ' + str(i) + ')'; hov = '(== ' + g(hov_v) + ' ' + str(i) + ')'
            s += ('  (CallFunction|V7Tecla :C (Variables|Default|Get%s%d) :BaseZ %s :Lift (+ (select %s %s 0.0) (select %s %s 0.0)) :Glow (select %s %s (select %s %s %s)) :Dt Dt)\n'
                  % (base, i, PIEZAS[off + i][2][2], sel, g('KeyLift'), hov, g('HoverLift'), sel, g('SelGlow'), hov, g('HoverGlow'), g('BaseGlow')))
    s += ('  (CallFunction|V7Tecla :C (Variables|Default|GetPZErase) :BaseZ %s :Lift (- (select %s %s 0.0) (* %s %s)) :Glow (+ (select %s %s %s) (* %s %s)) :Dt Dt)\n'
          % (PIEZAS[9][2][2], g('HoverUndo'), g('HoverLift'), g('PressDepth'), g('UndoPulse'), g('HoverUndo'), g('HoverGlow'), g('BaseGlow'), g('PressGlow'), g('UndoPulse')))
    s += '  (bind _phi (+ -0.593 (* 1.186 (Math|Float|Clamp(Float) ' + g('Thickness') + ' 0.0 1.0))))\n'
    s += '  (Transformation|SetRelativeLocation (Variables|Default|GetPZKnob) (Math|Vector|MakeVector (* 11.8 (Math|Trig|Sin(Radians) _phi)) (+ -17.8 (* 11.8 (Math|Trig|Cos(Radians) _phi))) 3.77))\n'
    s += '  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetPZPlate) "Tamano" ' + g('Thickness') + '))'
    return s
def tinta_dsl(G):
    a = '(' + G['InkArc'] + ')'
    return '(fn V7Tinta ()\n  (Utilities|IsValid %s\n    (:"Is Valid" (Rendering|SetVisibility %s (Variables|Default|GetbShowInkArc)))))' % (a, a)
def nodos(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': ABP + ':' + g}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); return inf or []
def tras(g, tipo_prev, fn):
    # crea CallFunction|fn y lo encadena a la salida de ejecucion de un nodo tipo_prev (que tiene que estar libre)
    inf = nodos(g)
    if any(i['type_id'] in ('|' + fn, 'CallFunction|' + fn) for i in inf): return 'ya'
    par = [i for i in inf if i['type_id'] == tipo_prev]
    if not par: return 'sin ' + tipo_prev
    p = par[0]; eo = [q for q in p['output_pins'] if q['type_id'] == 'Exec']
    if not eo: return 'sin salida exec'
    eo = eo[0]
    if 'connected_pins' in eo and eo['connected_pins']: return 'salida ocupada'
    ok, cn = T(BT + 'create_node', {'graph': {'refPath': ABP + ':' + g}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': p['position']['x'] + 400, 'y': p['position']['y']}})
    ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
    return [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
def enganche():
    out = {'cs': tras('UserConstructionScript', '|Parent:ConstructionScript', 'V7PalApply'), 'tick': tras('EventGraph', '|Parent:Tick', 'V7PalTick')}
    inf = nodos('EventGraph')
    ev = [i for i in inf if i['type_id'] == 'AddEvent|EventTick']; fn = [i for i in inf if i['type_id'] in ('|V7PalTick', 'CallFunction|V7PalTick')]
    if ev and fn:
        so = [q for q in ev[0]['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in fn[0]['input_pins'] if q['name'] == 'Dt']
        ya = 'connected_pins' in ti[0] and ti[0]['connected_pins'] if ti else False
        out['dt'] = 'ya' if ya else (T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pines')
    return cerrar(out, [out['cs'], out['tick']] + ([out['dt']] if 'dt' in out else ['falta dt']))
def tinta():
    G = leer_g()
    if not G or not G.get('InkArc'): return {'err': 'correr getters (InkArc)'}
    out = {'V7Tinta': escribir('V7Tinta', tinta_dsl(G))}
    T(BT + 'compile_blueprint', {'blueprint': {'refPath': ABP}})
    out['enganche'] = tras('EventGraph', '|V7PalTick', 'V7Tinta')
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': ABP}})
    T(OT + 'set_properties', {'instance': {'refPath': rp(cdo)}, 'values': json.dumps({'bShowInkArc': False})})
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': rp(cdo)}, 'properties': ['bShowInkArc']}); out['cdo'] = g
    return cerrar(out, [out['enganche']])
def ok_w(w): return w == 'ya' or w is True or (isinstance(w, list) and all(x is True for x in w))
def cerrar(out, ws):
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': {'refPath': ABP}}); out['compile_0'] = len(LOG) == n0
    if out['compile_0'] and all(ok_w(w) for w in ws): out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_DrawPaletteV7_SC']})[0]
    else: out['no_guardado'] = 'conexion o compilado (y mirar el log: compile no avisa por aqui)'
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': ABP + ':EventGraph'}}); out['eventgraph'] = str(eg)[-300:]
    return out
def run():
    return plano(_run())
def _run():
    T0[0] = time.time()
    try:
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
        if FASE == 'getters': r = getters()
        elif FASE == 'base': r = base()
        elif FASE == 'apply': r = {'V7PalApply': escribir('V7PalApply', apply_dsl())}
        elif FASE in ('tecla', 'tick'):
            G = leer_g()
            if not G: return {'err': 'correr getters'}
            r = {'V7Tecla': escribir('V7Tecla', tecla_dsl(G))} if FASE == 'tecla' else {'V7PalTick': escribir('V7PalTick', tick_dsl(G))}
        elif FASE == 'enganche': r = enganche()
        elif FASE == 'tinta': r = tinta()
        else: r = {'err': 'FASE'}
        r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:6]
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
