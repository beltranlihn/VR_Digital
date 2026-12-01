import json, math, time
FASE = 'crear_arte'
PIEZAS_ESCALA = 1.0      # se fija con 'leer_arte' (ancho del arte viejo / 35,1 cm). Perilla.
ROLL = -6.923            # pendiente de la cuña (Blender rot X +6,923 -> Unreal roll -6,923; se verifica en el recorte)
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
DP = '/SC_Draw/Blueprints/BP_DrawPalette_SC.BP_DrawPalette_SC'
TP = '/SC_Draw/Blueprints/BP_TBPalette.BP_TBPalette'
TBD = '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC'
ABP = HF + '/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC'
PBP = HF + '/BP_TBPaletteV7_SC.BP_TBPaletteV7_SC'
MOD = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/'
MAT = '/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteTerr4_SC.M_PaletteTerr4_SC'
AUD = '/Game/SoulCharger/ObraV7/Audio/Objetos/'
VIEJOS = ['Base', 'Color0', 'Color1', 'Color2', 'Color3', 'Brush0', 'Brush1', 'Brush2', 'Brush3', 'Undo', 'Redo', 'Knob', 'Slider', 'Swatch']
PIEZAS = [('PZPlate', 'SM_PaletteTerr4_Plate_SC', (0.0, 0.0, 0.0), 0.0),
          ('PZColor0', 'SM_PaletteTerr4_Color0_SC', (-8.085, -2.167, 3.545), ROLL), ('PZColor1', 'SM_PaletteTerr4_Color1_SC', (-2.788, -0.422, 3.465), ROLL),
          ('PZColor2', 'SM_PaletteTerr4_Color2_SC', (2.788, -0.422, 3.465), ROLL), ('PZColor3', 'SM_PaletteTerr4_Color3_SC', (8.085, -2.167, 3.545), ROLL),
          ('PZBrush0', 'SM_PaletteTerr4_Brush0_SC', (-9.663, 6.338, 2.729), ROLL), ('PZBrush1', 'SM_PaletteTerr4_Brush1_SC', (-3.291, 7.991, 2.582), ROLL),
          ('PZBrush2', 'SM_PaletteTerr4_Brush2_SC', (3.291, 7.991, 2.582), ROLL), ('PZBrush3', 'SM_PaletteTerr4_Brush3_SC', (9.663, 6.338, 2.729), ROLL),
          ('PZErase', 'SM_PaletteTerr4_Erase_SC', (0.0, -12.2, 4.653), ROLL), ('PZKnob', 'SM_PaletteTerr4_ScaleKnob_SC', (0.7, -6.021, 3.742), ROLL)]
ESTADO = ['SelectedColor', 'SelectedBrush', 'HoverColor', 'HoverBrush', 'HoverUndo', 'UndoPulse', 'Thickness',
          'KeyLift', 'HoverLift', 'PressDepth', 'PressGlow', 'SelGlow', 'HoverGlow', 'BaseGlow', 'AnimRate']
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def neutro():
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    return str(cur) == NEUTRO and pie is False
def AND(*xs):
    # el DSL de hoy usa and binario: se anida
    return xs[0] if len(xs) == 1 else '(and ' + xs[0] + ' ' + AND(*xs[1:]) + ')'
def resolver(graph, nombres):
    # type_id real de cada getter de variable del arte (las categorias no se conocen sin editor)
    m = {}
    for n in nombres:
        ok, c = T(BT + 'find_node_types', {'graph': {'refPath': graph}, 'type_id_filter': 'Get' + n, 'context_pins': []})
        ids = [tid(x) for x in (c or []) if tid(x).endswith('|Get' + n) and tid(x).startswith('Variables|')]
        m[n] = ids[0] if ids else None
    return m
def leer_arte():
    # version recortada (TK-39 fase 2, 17:55): solo clases de los componentes viejos y getters del estado
    out = {}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': DP}})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    clases = {}
    for c in (cs or []):
        r = rp(c); n = r.split('.')[-1].split(':')[-1].replace('_GEN_VARIABLE', '')
        ok, k = T(OT + 'get_class', {'instance': {'refPath': r}}); clases[n] = str(k)[-40:]
    out['clases'] = clases
    r = resolver(DP + ':ArtTick', ESTADO); out['getters'] = r; out['faltan'] = [k for k, v in r.items() if not v]
    return out
def tick_dsl(G):
    g = lambda n: '(' + G[n] + ')'
    s = '(fn V7PalTick (Dt)\n'
    s += '  (bind _s (Transformation|GetActorScale3D))\n'
    s += '  (bind _sg (select (< (* (.x _s) (* (.y _s) (.z _s))) 0.0) -1.0 1.0))\n'
    s += '  (bind _e (Variables|Default|GetPiezasEscala))\n'
    s += '  (Transformation|SetRelativeScale3D (Variables|Default|GetPiezasRaiz) (Math|Vector|MakeVector (* _sg _e) _e _e))\n'
    for i in range(4):
        sel = '(== ' + g('SelectedColor') + ' ' + str(i) + ')'; hov = '(== ' + g('HoverColor') + ' ' + str(i) + ')'
        s += ('  (CallFunction|V7Tecla :C (Variables|Default|GetPZColor%d) :BaseZ %s :Lift (+ (select %s %s 0.0) (select %s %s 0.0)) :Glow (select %s %s (select %s %s %s)) :Dt Dt)\n'
              % (i, PIEZAS[1 + i][2][2], sel, g('KeyLift'), hov, g('HoverLift'), sel, g('SelGlow'), hov, g('HoverGlow'), g('BaseGlow')))
    for i in range(4):
        sel = '(== ' + g('SelectedBrush') + ' ' + str(i) + ')'; hov = '(== ' + g('HoverBrush') + ' ' + str(i) + ')'
        s += ('  (CallFunction|V7Tecla :C (Variables|Default|GetPZBrush%d) :BaseZ %s :Lift (+ (select %s %s 0.0) (select %s %s 0.0)) :Glow (select %s %s (select %s %s %s)) :Dt Dt)\n'
              % (i, PIEZAS[5 + i][2][2], sel, g('KeyLift'), hov, g('HoverLift'), sel, g('SelGlow'), hov, g('HoverGlow'), g('BaseGlow')))
    s += ('  (CallFunction|V7Tecla :C (Variables|Default|GetPZErase) :BaseZ %s :Lift (- (select %s %s 0.0) (* %s %s)) :Glow (+ (select %s %s %s) (* %s %s)) :Dt Dt)\n'
          % (PIEZAS[9][2][2], g('HoverUndo'), g('HoverLift'), g('PressDepth'), g('UndoPulse'), g('HoverUndo'), g('HoverGlow'), g('BaseGlow'), g('PressGlow'), g('UndoPulse')))
    s += '  (bind _phi (+ -0.593 (* 1.186 (Math|Float|Clamp(Float) ' + g('Thickness') + ' 0.0 1.0))))\n'
    s += '  (Transformation|SetRelativeLocation (Variables|Default|GetPZKnob) (Math|Vector|MakeVector (* 11.8 (Math|Trig|Sin(Radians) _phi)) (+ -17.8 (* 11.8 (Math|Trig|Cos(Radians) _phi))) 3.77))\n'
    s += '  (Rendering|Material|SetScalarParameterValueOnMaterials (Variables|Default|GetPZPlate) "Tamano" ' + g('Thickness') + '))'
    return s
TECLA = ('(fn V7Tecla (C BaseZ Lift Glow Dt)\n'
         '  (bind _l (Class|SceneComponent|GetRelativeLocation C))\n'
         '  (Transformation|SetRelativeLocation C (Math|Vector|MakeVector (.x _l) (.y _l) (Math|Interpolation|FInterpTo (.z _l) (+ BaseZ Lift) Dt AnimRateV7)))\n'
         '  (Rendering|Material|SetScalarParameterValueOnMaterials C "SelfGlow" Glow))')
def apply_dsl(clases):
    G = lambda c: '(Variables|Default|Get' + c + ')'
    s = '(fn V7PalApply ()\n'
    for v in VIEJOS:
        k = clases.get(v, '')
        if 'StaticMeshComponent' in k: s += '  (Components|StaticMesh|SetStaticMesh ' + G(v) + ')\n'
        elif k: s += '  (Rendering|SetHiddenInGame ' + G(v) + ' true)\n'
    s += '  (Transformation|AttachComponentToComponent (Variables|Default|GetPiezasRaiz) (Variables|Default|GetDefaultSceneRoot))\n'
    for c, mesh, (x, y, z), roll in PIEZAS:
        s += ('  (Transformation|AttachComponentToComponent %s (Variables|Default|GetPiezasRaiz))\n'
              '  (Components|StaticMesh|SetStaticMesh %s "%s%s.%s")\n'
              '  (Rendering|Material|SetMaterial %s 0 "%s")\n'
              '  (Transformation|SetRelativeLocation %s (Math|Vector|MakeVector %s %s %s))\n'
              '  (Transformation|SetRelativeRotation %s (Math|Rotator|MakeRotator %s 0.0 0.0))\n'
              '  (Collision|SetCollisionEnabled %s "NoCollision")\n'
              '  (Rendering|Material|SetScalarParameterValueOnMaterials %s "ArmadoT" 1.5)\n'
              % (G(c), G(c), MOD, mesh, mesh, G(c), MAT, G(c), x, y, z, G(c), roll, G(c), G(c)))
    s += '  (Transformation|SetRelativeScale3D (Variables|Default|GetPiezasRaiz) (Math|Vector|MakeVector (Variables|Default|GetPiezasEscala) (Variables|Default|GetPiezasEscala) (Variables|Default|GetPiezasEscala))))'
    return s
def enganchar(bp, g, ptype, fn, con_dt=False):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': bp + ':' + g}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); inf = inf or []
    if any(i['type_id'] in ('|' + fn, 'CallFunction|' + fn) for i in inf): return 'ya'
    par = [i for i in inf if i['type_id'] == ptype]
    if not par: return 'sin ' + ptype
    p = par[0]; eo = [q for q in p['output_pins'] if q['type_id'] == 'Exec'][0]
    if eo.get('connected_pins'): return 'salida ocupada'
    ok, cn = T(BT + 'create_node', {'graph': {'refPath': bp + ':' + g}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': p['position']['x'] + 400, 'y': p['position']['y']}})
    ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
    w = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
    if con_dt:
        # el Dt sale del evento Tick (DeltaSeconds): buscar ese nodo
        ev = [i for i in inf if i['type_id'] == 'AddEvent|EventTick']
        so = [q for q in ev[0]['output_pins'] if q['name'] == 'DeltaSeconds'] if ev else []
        ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
        w.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
    return w
def escribir(bp, fn, code):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + fn}})
    if str(d).count('(') > 3: return 'ya'
    return T(BT + 'write_graph_dsl', {'graph': {'refPath': bp + ':' + fn}, 'code': code})[0]
def params(bp, fn, lista):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + fn}})
    for n, t in lista:
        if (' ' + n + ' ') in str(d) or ('(' + n + ' ') in str(d) or (' ' + n + ')') in str(d) or ('(' + n + ')') in str(d): continue
        if t == 'smc': T(BT + 'add_object_function_param', {'graph': {'refPath': bp + ':' + fn}, 'param_name': n, 'object_class': '/Script/Engine.StaticMeshComponent', 'input_param': True})
        else: T(BT + 'add_function_param', {'graph': {'refPath': bp + ':' + fn}, 'param_name': n, 'param_type': t, 'input_param': True})
def crear_arte():
    out = {}
    la = leer_arte(); out['faltan_getters'] = la['faltan']
    if la['faltan']: out['err'] = 'getters sin resolver: ' + str(la['faltan']); return out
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
        if (c + '_GEN') not in have and ('.' + c + '"') not in have: T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': c})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f in ('V7PalApply', 'V7PalTick', 'V7Tecla'):
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
    T(OT + 'set_properties', {'instance': {'refPath': rp(cdo)}, 'values': json.dumps({'PiezasEscala': PIEZAS_ESCALA})})
    T(OT + 'set_properties', {'instance': {'refPath': rp(cdo)}, 'values': json.dumps({'AppearSound': {'refPath': AUD + 'PaletteIn_SC.PaletteIn_SC'}})})
    T(OT + 'set_properties', {'instance': {'refPath': rp(cdo)}, 'values': json.dumps({'VanishSound': {'refPath': AUD + 'PaletteOut_SC.PaletteOut_SC'}})})
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': rp(cdo)}, 'properties': ['PiezasEscala', 'AppearSound', 'VanishSound']}); out['cdo'] = str(v)[:300]
    params(ABP, 'V7PalTick', [('Dt', 'float')])
    params(ABP, 'V7Tecla', [('C', 'smc'), ('BaseZ', 'float'), ('Lift', 'float'), ('Glow', 'float'), ('Dt', 'float')])
    T(BT + 'compile_blueprint', {'blueprint': B})
    G = resolver(ABP + ':V7PalTick', ESTADO)
    if [k for k, v in G.items() if not v]: out['err'] = 'getters en la hija sin resolver'; out['G'] = G; return out
    tecla = TECLA.replace('AnimRateV7', '(' + G['AnimRate'] + ')')
    for f, code in (('V7PalApply', apply_dsl(la['clases'])), ('V7Tecla', tecla), ('V7PalTick', tick_dsl(G))):
        out[f] = escribir(ABP, f, code)
        if out[f] is False: out['code'] = code[:600]; return out
        T(BT + 'compile_blueprint', {'blueprint': B})
    out['cs'] = enganchar(ABP, 'UserConstructionScript', '|Parent:ConstructionScript', 'V7PalApply')
    out['tick'] = enganchar(ABP, 'EventGraph', '|Parent:Tick', 'V7PalTick', con_dt=True)
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    if out['compile_0'] and conectado(out['cs']) and conectado(out['tick']): out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_DrawPaletteV7_SC']})[0]
    else: out['no_guardado'] = 'falta una conexion o el compilado'
    return out
def conectado(w):
    return w == 'ya' or (isinstance(w, list) and all(x is True for x in w))
def plano(d):
    # regla 4 (crash 15:57): el return lleva solo claves de texto y valores simples; lo demas va como texto JSON
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def run():
  return plano(_run())
def _run():
  T0[0] = time.time()
  try:
    if not neutro(): return {'err': 'no neutro o PIE'}
    r = {'leer_arte': leer_arte, 'crear_arte': crear_arte}.get(FASE, lambda: {'err': 'FASE'})()
    r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
