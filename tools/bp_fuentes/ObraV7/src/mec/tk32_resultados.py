# tk32_resultados.py (MEC, 2026-11-23 13:55) · TK-32: el cuadro de resultados con la malla del panel de instrucciones (Beltran 13:55).
# NO termina con result=run(). Idempotente. Regla de TURNO: < 60 s por corrida, sin PIE ni esperas adentro (PIE: StartPIE aparte).
# Diseño minimo (ticket turnos/TK-32-MEC-resultados-panel.md):
#  - BP_ResultsArtV7_SC = HIJA de BP_ResultsArt_SC (el director y BP_JourneyContent_SC la encuentran/castean como hoy). El contenido
#    (BP_JourneyContent_SC: titulo, calma, ritmo, respiracion, melodia, tip; el dibujo, el alma, SHARE/DON'T) NO cambia.
#  - Panel = StaticMesh SM_PanelInstr_SC (slot 0 M_PanelInstr_SC, slot 1 M_PanelInstrLamina_SC = la lamina CLARA de las instrucciones,
#    D36 de Beltran 14:45; TextoTex por defecto negra = sin texto) en la raiz del cuadro,
#    girado para que su +Y (la cara) mire al +X del cuadro, con escala 1/ESCALA y corrido PANEL_X (detras del contenido).
#  - El cuadro entero (instancia del persistente) se escala por ESCALA: el contenido de hoy (~103 x 100 cm) calza en la ventana del
#    panel (~131 x 69 cm) y el panel queda en sus 137 x 75 cm aprobados. Las bandas del hover y del laser siguen en Z local (no cambian).
#  - Del marco viejo: Glass, Rim y Trace SIN MALLA (un solo escritor: nadie mas escribe sus mallas); las 4 ventanas OCULTAS pero con su
#    colision (el laser de resultados las usa para el hover: QueryOnly + Destructible, BeginPlay.SetupCollision del padre, sin tocar).
#    La cajita del tip (Tip) queda como hoy.
#  - Visibilidad del panel: un solo escritor, V7ResTick despues de Parent:Tick: visible con Appear.AppearT > 0,01 (P0; el armado de
#    1,6 s del SK lo integra ANI en P1, como en TK-19).
# FASE 'leer'    (Test_QuestCtrl): componentes del padre, grafos del director que nombran el cuadro (por nombre, < 40 s), instancia del
#                persistente (transform, etiqueta, contenido colgado) -> out/tk32_*.
# FASE 'crear'   (Test_QuestCtrl): MI de la lamina, la hija, Panel, V7ResApply (CS), V7ResTick (Tick); compila; guarda.
# FASE 'colocar' (L_SoulCharger_V7): repone el cuadro con la hija y TODOS sus valores, escala x ESCALA; quien lo referencia; conteo.
import json, time
FASE = 'leer'
ESCALA = 0.65
PANEL_X = -7.0       # cm locales del cuadro (x ESCALA = -4,55 cm de mundo): la lamina concava (R 150) queda detras del contenido plano
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
MIT = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
LV = '/Game/SoulCharger/ObraV7/L_SoulCharger_V7'
PADRE = '/Game/SoulCharger/Shared/Results/Blueprints/BP_ResultsArt_SC.BP_ResultsArt_SC'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
RBP = HF + '/BP_ResultsArtV7_SC.BP_ResultsArtV7_SC'
MESH = '/Game/SoulCharger/ObraV7/Modelos/PanelInstr/SM_PanelInstr_SC.SM_PanelInstr_SC'
MF = '/Game/SoulCharger/ObraV7/Materials/PanelInstr/'
# (sin MI propia de la lamina: D36, la lamina va clara)
DIRV7 = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObraV7_SC.BP_ObraV7_SC'
EXCLUIR = ['RootComponent', 'ActorLabel', 'Tags', 'InstanceComponents', 'BlueprintCreatedComponents', 'Owner', 'Instigator', 'AttachParent',
           'AttachSocketName', 'Children', 'ChildActor', 'ChildActorTemplate', 'actorGuid', 'ActorGuid', 'actorInstanceGuid', 'ActorInstanceGuid', 'contentBundleGuid']
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:220]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tarde(): return time.time() - T0[0] > 40.0
def neutro():
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    return str(cur) == NEUTRO and pie is False
def names(sch):
    if isinstance(sch, str):
        try: sch = json.loads(sch)
        except BaseException: return []
    if isinstance(sch, dict): return list(sch['properties'].keys()) if 'properties' in sch and isinstance(sch['properties'], dict) else list(sch.keys())
    if isinstance(sch, list): return [str(x['name']) if isinstance(x, dict) and 'name' in x else str(x) for x in sch]
    return []
def leer():
    out = {}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': PADRE}})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    out['comps'] = [rp(c).split(':')[-1] for c in (cs or [])]
    ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': PADRE}}); out['grafos_padre'] = [rp(g).split(':')[-1] for g in (gl or [])]
    ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': DIRV7}})
    gs = [rp(g) for g in (gl or []) if any(k in rp(g).split(':')[-1] for k in ('Result', 'Share', 'Sketch', 'Final', 'Res'))]
    txt = []
    for g in gs:
        if tarde(): txt.append(';; corte por tiempo'); break
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': g}})
        if 'ResultsArt' in str(d) or 'JourneyContent' in str(d): txt.append(';; ===== ' + g.split(':')[-1] + '\n' + str(d))
    T(AS + 'write_file', {'file_path': O + 'tk32_director_resultados.dsl.txt', 'content': '\n\n'.join(txt)})
    out['grafos_director_con_cuadro'] = [t.split('\n')[0][9:] for t in txt if t.startswith(';; =====')]
    return out
def cuerpos():
    G = lambda c: '(Variables|Default|Get' + c + ')'
    apply_ = ('(fn V7ResApply ()\n'
              '  (Transformation|AttachComponentToComponent ' + G('Panel') + ' (Variables|Default|GetDefaultSceneRoot))\n'
              '  (Components|StaticMesh|SetStaticMesh ' + G('Panel') + ' "' + MESH + '")\n'
              '  (Rendering|Material|SetMaterial ' + G('Panel') + ' 0 "' + MF + 'M_PanelInstr_SC.M_PanelInstr_SC")\n'
              '  (Rendering|Material|SetMaterial ' + G('Panel') + ' 1 "' + MF + 'M_PanelInstrLamina_SC.M_PanelInstrLamina_SC")\n'
              '  (Transformation|SetRelativeLocation ' + G('Panel') + ' (Math|Vector|MakeVector ' + str(PANEL_X) + ' 0.0 0.0))\n'
              '  (Transformation|SetRelativeRotation ' + G('Panel') + ' (Math|Rotator|MakeRotator 0.0 0.0 -90.0))\n'
              '  (Transformation|SetRelativeScale3D ' + G('Panel') + ' (Math|Vector|MakeVector ' + str(round(1.0 / ESCALA, 5)) + ' ' + str(round(1.0 / ESCALA, 5)) + ' ' + str(round(1.0 / ESCALA, 5)) + '))\n'
              '  (Collision|SetCollisionEnabled ' + G('Panel') + ' "NoCollision")\n'
              '  (Rendering|SetTranslucentSortPriority ' + G('Panel') + ' 1)\n'
              + ''.join('  (Components|StaticMesh|SetStaticMesh ' + G(c) + ')\n' for c in ('Glass', 'Rim', 'Trace'))
              + ''.join('  (Rendering|SetHiddenInGame ' + G(c) + ' true)\n' for c in ('WinCalm', 'WinHeart', 'WinBreath', 'WinMelody'))
              + '  (Rendering|SetVisibility ' + G('Panel') + ' false))')
    tick = ('(fn V7ResTick ()\n'
            '  (Rendering|SetVisibility (Variables|Default|GetPanel) (> (Class|BPCAppearLuzSC|GetAppearT (Variables|Default|GetAppear)) 0.01)))')
    return [('V7ResApply', apply_), ('V7ResTick', tick)]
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
def crear():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_ResultsArtV7_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_ResultsArtV7_SC', 'asset_type': {'refPath': PADRE + '_C'}})[0]
    B = {'refPath': RBP}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    if not any(rp(c).split('.')[-1].split(':')[-1].startswith('Panel') for c in (cs or [])):
        T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': 'Panel'})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f, _ in cuerpos():
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    for f, code in cuerpos():
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': RBP + ':' + f}})
        if str(d).count('(') > 2: out[f] = 'ya'; continue
        ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': RBP + ':' + f}, 'code': code}); out[f] = ok
        if not ok: out['code'] = code[:400]; return out
        T(BT + 'compile_blueprint', {'blueprint': B})
    out['cs'] = enganchar(RBP, 'UserConstructionScript', '|Parent:ConstructionScript', 'V7ResApply')
    out['tick'] = enganchar(RBP, 'EventGraph', '|Parent:Tick', 'V7ResTick')
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    if out['compile_0']: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_ResultsArtV7_SC']})[0]
    return out
def volcar(ref):
    ok, sch = T(OT + 'list_properties', {'instance': {'refPath': ref}})
    ns = [n for n in names(sch) if n not in EXCLUIR]
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': ns})
    try: return json.loads(v) if isinstance(v, str) else (v or {})
    except BaseException: return {}
def colocar():
    out = {}
    ok, cur = T(SC + 'get_current_level', {})
    if str(cur) != LV: return {'err': 'abrir ' + LV + ' (is_dirty antes)'}
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); acts = [rp(x) for x in (a or [])]
    out['antes'] = len(acts)
    olds = [x for x in acts if 'BP_ResultsArt_SC_C' in x]; news = [x for x in acts if 'BP_ResultsArtV7_SC_C' in x]
    if not olds and not news: return {'err': 'sin cuadro de resultados en el persistente', 'n': len(acts)}
    if news and not olds: out['ya'] = news[0].split('.')[-1]; return out
    old = olds[0]
    viejo = volcar(old)
    ok, xf = T(AC + 'get_actor_transform', {'actor': {'refPath': old}})
    ok, tags = T(AC + 'get_tags', {'actor': {'refPath': old}}); ok, lab = T(AC + 'get_label', {'actor': {'refPath': old}})
    T(AS + 'write_file', {'file_path': O + 'tk32_cuadro_viejo.json', 'content': json.dumps({'actor': viejo, '_xf': xf, '_tags': tags, '_label': lab})})
    nxf = json.loads(json.dumps(xf))
    for k in ('x', 'y', 'z'): nxf['scale'][k] = xf['scale'][k] * ESCALA
    if news: NEW = news[0]
    else:
        ok, n = T(SC + 'add_to_scene_from_asset', {'asset_path': HF + '/BP_ResultsArtV7_SC', 'name': 'BP_ResultsArtV7_SC_C_0', 'xform': nxf})
        if not ok: out['err'] = 'no se coloco'; return out
        NEW = rp(n[0] if isinstance(n, list) else n)
    T(AC + 'set_actor_transform', {'actor': {'refPath': NEW}, 'xform': nxf, 'worldspace': True})
    for t in (tags or []): T(AC + 'add_tag', {'actor': {'refPath': NEW}, 'tag': str(t)})
    corto = old.split('.')[-1]; nuevo = volcar(NEW); cop = []; fal = []
    for k, v in viejo.items():
        if k not in nuevo or json.dumps(nuevo[k], sort_keys=True) == json.dumps(v, sort_keys=True) or (corto + '.') in json.dumps(v): continue
        ok, _ = T(OT + 'set_properties', {'instance': {'refPath': NEW}, 'values': json.dumps({k: v})}); (cop if ok else fal).append(k)
    desp = volcar(NEW)
    out['distintas'] = [k for k, v in viejo.items() if k in desp and json.dumps(desp[k], sort_keys=True) != json.dumps(v, sort_keys=True) and (corto + '.') not in json.dumps(v)][:10]
    refs = []
    for r in acts:
        if r in (old, NEW) or tarde(): continue
        ok, sch = T(OT + 'list_properties', {'instance': {'refPath': r}})
        ns = [n for n in names(sch) if n not in EXCLUIR]
        if not ns: continue
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': ns})
        if corto in str(v): refs.append(r.split('.')[-1])
    out.update({'new': NEW.split('.')[-1], 'copiadas': cop[:12], 'fallas': fal, 'referencian': refs, 'escala': nxf['scale'], 'corte_refs': tarde()})
    if not refs and not fal and not out['distintas'] and not tarde():
        out['rm'] = T(SC + 'remove_from_scene', {'actor': {'refPath': old}})[0]
        if lab: T(AC + 'set_label', {'actor': {'refPath': NEW}, 'label': str(lab)})
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); out['despues'] = len(a or [])
    return out
# ===================================================================================================================================
# TINTA del contenido (REV 15:0x, via aprobada): BP_JourneyContentV7_SC = hija de BP_JourneyContent_SC que SOBREESCRIBE JcTarget ENTERA
# (sin Parent, como la PoC de TK-01): JcTarget(S, Wpx, Hpx) no tiene retorno -> evento EventJcTarget -> V7JcTarget(S, Wpx, Hpx) =
# los 7 nodos del padre con SourceMaterial = M_JourneyCardInk_SC (copia V7 de MAT). Un solo creador y un solo escritor de los MID
# (JcEnsure llama JcTarget una sola vez por seccion); no hay cuadro con la tarjeta vieja. Las tarjetas (Cards, sort 7) por encima
# de la lamina (Panel, sort 1, en V7ResApply). RESERVA (solo si la via no anda): cambio por Tick con las 3 condiciones de REV
# (copiar todo JcSetTex + el Fade actual, un solo cambio por Build, captura del primer cuadro sin destello). No escrita aca.
# FASE 'sondear_tinta' (Test_QuestCtrl, lectura): grafo vivo de JcTarget del padre + nombres de pines de JcSetTex/JcSetFade.
# FASE 'crear_tinta'   (Test_QuestCtrl): la hija, V7JcTarget (keywords, nunca posicionales: gotchas 179/459), EventJcTarget ->
#                      V7JcTarget (S/Wpx/Hpx por nombre), compila, verifica NODO POR NODO contra JcTarget del padre (solo cambia
#                      SourceMaterial) y guarda si pasa.
JC = '/Game/SoulCharger/Shared/Results/Blueprints/BP_JourneyContent_SC.BP_JourneyContent_SC'
JBP = HF + '/BP_JourneyContentV7_SC.BP_JourneyContentV7_SC'
INK = '/Game/SoulCharger/ObraV7/Materials/Results/M_JourneyCardInk_SC.M_JourneyCardInk_SC'
def _infos(gref):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': gref}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); return inf or []
def _firma(inf):
    ids = {json.dumps(i['node'], sort_keys=True): i['type_id'] for i in inf}
    f = []
    for i in inf:
        pins = []
        for p in i['input_pins']:
            src = [ids.get(json.dumps(c['node'], sort_keys=True), '?') for c in (p.get('connected_pins') or [])]
            pins.append([p['name'], sorted(src), str(p['value'] if 'value' in p else '')[:90]])
        f.append([i['type_id'], sorted(pins)])
    return sorted(f, key=lambda x: json.dumps(x))
def _pines_llamada(inf, fn):
    # nombres de los pines de datos de la llamada a fn (sin exec ni self), en orden: para escribir con keywords
    n = [i for i in inf if i['type_id'] in ('|' + fn, 'CallFunction|' + fn)]
    return [p['name'] for p in n[0]['input_pins'] if p['type_id'] != 'Exec' and p['name'] != 'self'] if n else None
def sondear_tinta():
    out = {}
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': JC + ':JcTarget'}}); out['jctarget_vivo'] = str(d)
    inf = _infos(JC + ':JcTarget'); out['tipos'] = [i['type_id'] for i in inf]
    out['pines_JcSetTex'] = _pines_llamada(inf, 'JcSetTex'); out['pines_JcSetFade'] = _pines_llamada(inf, 'JcSetFade')
    ok, ex = T(AS + 'exists', {'path': INK.split('.')[0]}); out['ink_existe'] = ex
    return out
def cuerpo_tinta(pt, pf):
    return ('(fn V7JcTarget (S Wpx Hpx)\n'
            '  (bind _rt (Rendering|CreateRenderTarget2D :Width Wpx :Height Hpx :Format "RTF_RGBA8" :ClearColor (Math|Color|MakeLinearColor 0.0 0.0 0.0 0.0) :bAutoGenerateMipMaps false))\n'
            '  (bind _mid (Rendering|Material|CreateDynamicMaterialInstance (Variables|Default|GetCards) :ElementIndex S :SourceMaterial "' + INK + '"))\n'
            '  (Utilities|Array|Add (Variables|Z-Journey|GetRTs) _rt)\n'
            '  (Utilities|Array|Add (Variables|Z-Journey|GetMIDs) _mid)\n'
            '  (CallFunction|JcSetTex :' + pt[0] + ' _mid :' + pt[1] + ' _rt)\n'
            '  (CallFunction|JcSetFade :' + pf[0] + ' _mid :' + pf[1] + ' 1.0))')
def crear_tinta():
    out = sondear_tinta()
    pt, pf = out['pines_JcSetTex'], out['pines_JcSetFade']
    if not out['ink_existe']: return {'err': 'falta M_JourneyCardInk_SC (MAT)'}
    if not pt or not pf or len(pt) != 2 or len(pf) != 2: return {'err': 'pines de JcSetTex/JcSetFade inesperados', 'pt': pt, 'pf': pf}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_JourneyContentV7_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_JourneyContentV7_SC', 'asset_type': {'refPath': JC + '_C'}})[0]
    B = {'refPath': JBP}
    ok, gl = T(BT + 'list_graphs', {'blueprint': B})
    if ':V7JcTarget"' not in json.dumps(gl):
        T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': 'V7JcTarget'})
        for p in ('S', 'Wpx', 'Hpx'):
            T(BT + 'add_function_param', {'graph': {'refPath': JBP + ':V7JcTarget'}, 'param_name': p, 'param_type': 'int', 'input_param': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': JBP + ':V7JcTarget'}})
    code = cuerpo_tinta(pt, pf); out['code'] = code
    if str(d).count('(') <= 3:
        out['write'] = T(BT + 'write_graph_dsl', {'graph': {'refPath': JBP + ':V7JcTarget'}, 'code': code})[0]
        if not out['write']: return out
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': JBP + ':EventGraph'}})
    if 'EventJcTarget' not in str(eg): T(BT + 'add_event', {'blueprint': B, 'event_name': 'JcTarget'})
    inf = _infos(JBP + ':EventGraph')
    if any(i['type_id'] in ('|V7JcTarget', 'CallFunction|V7JcTarget') for i in inf): out['wire'] = 'ya'
    else:
        ev = [i for i in inf if i['type_id'] == 'AddEvent|EventJcTarget']
        if not ev: return {'err': 'no aparece EventJcTarget', 'tipos': [i['type_id'] for i in inf]}
        ev = ev[0]
        ok, cn = T(BT + 'create_node', {'graph': {'refPath': JBP + ':EventGraph'}, 'type_id': 'CallFunction|V7JcTarget', 'pos': {'x': ev['position']['x'] + 400, 'y': ev['position']['y']}})
        ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
        w = [T(BT + 'connect_pins', {'output_pin': [q for q in ev['output_pins'] if q['type_id'] == 'Exec'][0]['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
        for p in ('S', 'Wpx', 'Hpx'):
            so = [q for q in ev['output_pins'] if q['name'] == p]; ti = [q for q in ci['input_pins'] if q['name'] == p]
            w.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin ' + p)
        out['wire'] = w
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    norm = lambda f: json.loads(json.dumps(f).replace(INK, 'MAT').replace('/Game/SoulCharger/Mechanics/Results/M_JourneyCard_SC.M_JourneyCard_SC', 'MAT')
                                .replace('/Game/SoulCharger/Shared/Results/Materials/M_JourneyCard_SC.M_JourneyCard_SC', 'MAT').replace('|V7JcTarget', '|JcTarget'))
    fp = norm(_firma(_infos(JC + ':JcTarget'))); fh = norm(_firma(_infos(JBP + ':V7JcTarget')))
    out['nodos'] = [len(fp), len(fh)]; out['igual_nodo_por_nodo'] = fp == fh
    if not out['igual_nodo_por_nodo']: out['solo_padre'] = [x for x in fp if x not in fh][:4]; out['solo_hija'] = [x for x in fh if x not in fp][:4]
    if out['compile_0'] and out['igual_nodo_por_nodo']:
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_JourneyContentV7_SC']})[0]
    out.pop('jctarget_vivo', None)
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
  T0[0] = time.time()
  try:
    if FASE in ('leer', 'crear', 'sondear_tinta', 'crear_tinta') and not neutro(): return {'err': 'no neutro o PIE'}
    r = {'leer': leer, 'crear': crear, 'colocar': colocar, 'sondear_tinta': sondear_tinta, 'crear_tinta': crear_tinta}.get(FASE, lambda: {'err': 'FASE'})()
    r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
