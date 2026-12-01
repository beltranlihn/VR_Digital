# tk18b_paleta.py (MEC, 2026-11-23 15:10) · TK-18b: la PALETA V7 (diseño en turnos/TK-18-MEC-paleta.md, a REV antes del primer nodo).
# NO termina con result=run(). Idempotente. Regla de TURNO: < 60 s por corrida, sin PIE adentro. El sandbox no tiene exec: pegar.
# FASE 'leer_arte'  (Test_QuestCtrl, lectura): clases de los componentes viejos del arte, bounds de Base x su escala (-> PIEZAS_ESCALA,
#                   D27), los SlotColorA del director (contra los colores horneados) y el grafo de InkEnsure (arco de tinta, D25).
# FASE 'crear_arte' (Test_QuestCtrl): BP_DrawPaletteV7_SC (hija de BP_DrawPalette_SC): PiezasRaiz + 11 piezas, V7PalApply (CS),
#                   V7PalTick (despues de Parent:Tick), V7Tecla, sonidos PaletteIn/Out en el CDO, perillas PiezasEscala/bShowInkArc.
# FASE 'crear_tbpal'(Test_QuestCtrl): BP_TBPaletteV7_SC (hija de BP_TBPalette): CS -> SetChildActorClass(ArtAnchor, arte V7);
#                   EventArtSense -> V7ArtSense -> V7Zonas (mismas 7 salidas que ArtSense de hoy).
import json, math, time
FASE = 'leer_arte'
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
# piezas.json (Blender m) -> Unreal cm (x, -y, z). rot X 6,923 en todas menos el plato.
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
# ---------------------------------------------------------------- leer_arte
def leer_arte():
    out = {}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': DP}})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    clases = {}
    for c in (cs or []):
        r = rp(c); n = r.split('.')[-1].split(':')[-1].replace('_GEN_VARIABLE', '')
        ok, k = T(OT + 'get_class', {'instance': {'refPath': r}}); clases[n] = str(k)[-40:]
    out['clases'] = clases
    base = [rp(c) for c in (cs or []) if 'Base_GEN_VARIABLE' in rp(c)]
    if base:
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': base[0]}, 'properties': ['StaticMesh', 'RelativeScale3D']})
        try:
            d = json.loads(v); mesh = rp(d['StaticMesh']); sc = d['RelativeScale3D']
            ok, b = T(SM + 'get_bounds', {'mesh': {'refPath': mesh}})
            w = (b['max']['x'] - b['min']['x']) * abs(sc['x']); h = (b['max']['y'] - b['min']['y']) * abs(sc['y'])
            out['base'] = {'mesh': mesh.split('/')[-1], 'ancho_cm': round(w, 2), 'alto_cm': round(h, 2), 'PIEZAS_ESCALA_sugerida': round(max(w, h) / 35.1, 3)}
        except BaseException as e: out['base_err'] = str(e)[:120]
    ok, tcdo = T(BT + 'get_default_object', {'blueprint': {'refPath': TBD}})
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': rp(tcdo)}, 'properties': ['SlotColorA']}); out['SlotColorA'] = str(v)[:400]
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': DP + ':InkEnsure'}}); out['InkEnsure'] = str(d)[:700]
    r = resolver(DP + ':ArtTick', ESTADO); out['getters'] = r; out['faltan'] = [k for k, v in r.items() if not v]
    # nota 1 de REV: que AppearLuz no escriba SelfGlow/Tamano/ArmadoT en las piezas (V7PalTick es el unico escritor de esos)
    ap = None
    ok, f = T(AS + 'find_assets', {'folder_path': '/Game/SoulCharger', 'name': 'BPC_AppearLuz_SC'})
    for x in (f or []):
        a = rp(x).split('.')[0]
        if a.endswith('/BPC_AppearLuz_SC'): ap = a + '.BPC_AppearLuz_SC'
    if not ap:
        ok, f = T(AS + 'find_assets', {'folder_path': '/SC_Base', 'name': 'BPC_AppearLuz_SC'})
        for x in (f or []):
            a = rp(x).split('.')[0]
            if a.endswith('/BPC_AppearLuz_SC'): ap = a + '.BPC_AppearLuz_SC'
    params_ap = set()
    if ap:
        ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': ap}})
        for g in (gl or []):
            if time.time() - T0[0] > 40: out['appear_corte'] = True; break
            ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': rp(g)}})
            for linea in str(d).split(chr(10)):
                if 'ParameterValue' in linea and '"' in linea:
                    partes = linea.split('"')
                    for k in range(1, len(partes), 2):
                        if len(partes[k]) < 40 and '/' not in partes[k]: params_ap.add(partes[k])
    out['appear_bp'] = ap; out['appear_params'] = sorted(params_ap)
    out['appear_choca'] = sorted(params_ap & {'SelfGlow', 'Tamano', 'ArmadoT'})
    return out
# ---------------------------------------------------------------- crear_arte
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
# ---------------------------------------------------------------- crear_tbpal
def zonas_dsl():
    absf = lambda e: '(Math|Float|Absolute(Float) ' + e + ')'
    s = ('(fn V7Zonas ()\n  (bind _p (Variables|Z-3D|GetArtP))\n  (bind _x (.x _p))\n  (bind _y (.y _p))\n  (bind _z (.z _p))\n'
         '  (bind _d (Math|Vector|VectorLengthXY (Math|Vector|MakeVector _x (+ _y 17.8) 0.0)))\n'
         '  (bind _a (Math|Trig|Atan2(Degrees) _x (+ _y 17.8)))\n'
         '  (bind _de (Math|Vector|VectorLengthXY (Math|Vector|MakeVector _x (+ _y 12.2) 0.0)))\n')
    canal = AND('(<= ' + absf('(- _d 11.8)') + ' 1.2)', '(<= ' + absf('_a') + ' 33.976)', '(>= _z 2.5)', '(<= _z 6.5)')
    borr = AND('(<= _de 1.5)', '(>= _z 3.15)', '(<= _z 7.65)')
    s += '  (bind _canal ' + canal + ')\n  (bind _borr ' + AND(borr, '(not _canal)') + ')\n'
    def teclas(lista, hx, hy, z0, z1):
        e = '-1'
        for i in reversed(range(4)):
            cx, cy = lista[i]
            cond = AND('(<= ' + absf('(- _x %s)' % cx) + ' %s)' % hx, '(<= ' + absf('(- _y %s)' % cy) + ' %s)' % hy, '(>= _z %s)' % z0, '(<= _z %s)' % z1)
            e = '(select ' + cond + ' ' + str(i) + ' ' + e + ')'
        return e
    col = [(p[2][0], p[2][1]) for p in PIEZAS[1:5]]; bru = [(p[2][0], p[2][1]) for p in PIEZAS[5:9]]
    s += '  (bind _c ' + teclas(col, 2.3, 1.9, 2.0, 6.5) + ')\n'
    s += '  (bind _b ' + teclas(bru, 2.7, 2.2, 1.1, 5.6) + ')\n'
    s += '  (bind _antes (or _canal _borr))\n'
    s += '  (Variables|Z-3D|SetHovSlider _canal)\n'
    s += '  (Variables|Z-3D|SetSliderT (Math|Float|Clamp(Float) (/ (+ _a 33.976) 67.952) 0.0 1.0))\n'
    s += '  (Variables|Z-3D|SetHovUndo _borr)\n  (Variables|Z-3D|SetHovRedo false)\n'
    s += '  (Variables|Z-3D|SetHoverC (select _antes -1 _c))\n'
    s += '  (Variables|Z-3D|SetHoverB (select (or _antes (>= _c 0)) -1 _b))\n'
    s += '  (Variables|Z-3D|SetNearPal ' + AND('(<= ' + absf('_x') + ' 19.6)', '(<= ' + absf('_y') + ' 17.6)', '(> _z -6.0)', '(< _z 10.0)') + '))'
    return s
ARTSENSE = ('(fn V7ArtSense ()\n'
            '  (bind _pr (Class|BPDrawPaletteV7SC|GetPiezasRaiz (Utilities|Casting|CastToBP_DrawPaletteV7_SC (Variables|Z-3D|GetArt))))\n'
            '  (Utilities|IsValid _pr\n    (:"Is Valid"\n'
            '      (Variables|Z-3D|SetArtP (select (|GetbDebugTip) (Variables|3DDebug|GetDebugTipLocal) (Math|Transform|InverseTransformLocation (Transformation|GetWorldTransform _pr) (Transformation|GetWorldLocation (Variables|Default|GetTip)))))\n'
            '      (CallFunction|V7Zonas))))')
def crear_tbpal():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_DrawPaletteV7_SC'})
    if not ex: return {'err': 'primero crear_arte'}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_TBPaletteV7_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_TBPaletteV7_SC', 'asset_type': {'refPath': TP + '_C'}})[0]
    B = {'refPath': PBP}
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f in ('V7ArteClase', 'V7ArtSense', 'V7Zonas'):
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    clase = '(fn V7ArteClase ()\n  (ChildActorComponent|SetChildActorClass (Variables|Default|GetArtAnchor) "' + ABP + '_C"))'
    for f, code in (('V7ArteClase', clase), ('V7Zonas', zonas_dsl()), ('V7ArtSense', ARTSENSE)):
        out[f] = escribir(PBP, f, code)
        if out[f] is False: out['code'] = code[:600]; return out
        T(BT + 'compile_blueprint', {'blueprint': B})
    out['cs'] = enganchar(PBP, 'UserConstructionScript', '|Parent:ConstructionScript', 'V7ArteClase')
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': PBP + ':EventGraph'}})
    if 'EventArtSense' not in str(eg): T(BT + 'add_event', {'blueprint': B, 'event_name': 'ArtSense'})
    out['artsense'] = enganchar(PBP, 'EventGraph', 'AddEvent|EventArtSense', 'V7ArtSense')
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': PBP + ':EventGraph'}}); out['eventgraph'] = str(eg)[:300]
    if out['compile_0'] and conectado(out['cs']) and conectado(out['artsense']): out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_TBPaletteV7_SC']})[0]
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
    r = {'leer_arte': leer_arte, 'crear_arte': crear_arte, 'crear_tbpal': crear_tbpal}.get(FASE, lambda: {'err': 'FASE'})()
    r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
