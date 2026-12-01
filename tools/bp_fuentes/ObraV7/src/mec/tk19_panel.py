# tk19_panel.py (MEC, 2026-11-23 12:45) · TK-19: panel de instrucciones BP_InstrPanelV7_SC (V7-301). NO termina con result=run().
# FASE 'texturas' : (Test_QuestCtrl) importa T_PanelTxt_<E> (2048x1024) a ObraV7/Textures/PanelInstr, sRGB off, TC_Grayscale
#                   (guarda el canal R), mips por defecto (FromTextureGroup; potencia de 2) y crea MI_PanelInstrLamina_<E>_SC
#                   (padre M_PanelInstrLamina_SC, TextoTex). Devuelve tamano, MipGenSettings y las etiquetas del asset (R19-a).
# FASE 'sondear'  : (Test_QuestCtrl) type_id reales de los nodos que usa el grafo (no escribe).
# FASE 'crear'    : (Test_QuestCtrl) el BP. Contrato con INT (notas/MEC.md): Etapa (int, editable) · bShown (bool) · Show(K) · Hide()
#                   sin categoria; FadeTime (0,4, editable; lo escribe V7Panel desde Panel_Fade, TK-21) · LaminaMI (editable,
#                   la MI de la etapa, puesta al colocar) · TextoT / Objetivo (estado). Pasivo: no lee input, ni pawn, ni Partitura.
# FASE 'colocar'  : (una celda abierta por corrida: CELDA) TargetPoint sc<K>_panel + el panel, a 1,5 m del ojo (PlayerStart + 120)
#                   en el tercio de arriba (+25 cm), con +Y local hacia el usuario (yaw = frente + 90). Oculto al empezar (BeginPlay).
#                   Conteo antes/despues; NO guarda: se mira con captura desde el asiento y se guarda aparte.
# Idempotente (gotcha 489): lista antes de crear.
import json, math
FASE = 'sondear'
CELDA = 'V7_Entering'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
TX = 'editor_toolset.toolsets.texture.TextureTools.'
MI = 'editor_toolset.toolsets.material_instance.MaterialInstanceTools.'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/src/mec/panel_txt/'
TXF = '/Game/SoulCharger/ObraV7/Textures/PanelInstr'
MIF = '/Game/SoulCharger/ObraV7/Materials/PanelInstr'
HF = '/Game/SoulCharger/ObraV7/Blueprints'
HBP = HF + '/BP_InstrPanelV7_SC.BP_InstrPanelV7_SC'
MESH = '/Game/SoulCharger/ObraV7/Modelos/PanelInstr/SM_PanelInstr_SC.SM_PanelInstr_SC'
LAM = MIF + '/M_PanelInstrLamina_SC.M_PanelInstrLamina_SC'
ETAPAS = {'V7_Entering': (0, 'Entering'), 'V7_Recognizing': (1, 'Recognizing'), 'V7_Attracting': (3, 'Attracting'), 'V7_Surrounding': (4, 'Surrounding')}
NODOS = ['SetActorHiddenInGame', 'SetActorTickEnabled', 'FInterpConstantTo', 'SetScalarParameterValueOnMaterials', 'SetMaterial']
LOG = []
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
def ids(G):
    r = {}
    for f in NODOS:
        ok, c = T(BT + 'find_node_types', {'graph': G, 'type_id_filter': f, 'context_pins': []})
        r[f] = [tid(x) for x in (c or [])][:5]
    return r
def pick(r, f, pref):
    c = [x for x in r[f] if x.startswith(pref)] or r[f]
    return c[0] if c else None
def cuerpos(r):
    HID = pick(r, 'SetActorHiddenInGame', 'Rendering|'); TICK = pick(r, 'SetActorTickEnabled', 'Utilities|')
    FIC = pick(r, 'FInterpConstantTo', 'Math|Interpolation|'); SPM = pick(r, 'SetScalarParameterValueOnMaterials', 'Rendering|Material|')
    SM = pick(r, 'SetMaterial', 'Rendering|Material|')
    if not all([HID, TICK, FIC, SPM, SM]): return None
    P = '(Variables|Default|GetPanel)'
    show = ('(fn Show (K)\n  (if (or (== K (Variables|Default|GetEtapa)) (< K 0))\n'
            '    (' + SM + ' ' + P + ' 1 (Variables|Default|GetLaminaMI))\n'
            '    (' + HID + ' self false)\n'
            '    (Variables|Default|SetObjetivo 1.0)\n'
            '    (Variables|Default|SetShown true)\n'
            '    (' + TICK + ' self true)))')
    hide = ('(fn Hide ()\n  (Variables|Default|SetObjetivo 0.0)\n  (Variables|Default|SetShown false)\n  (' + TICK + ' self true))')
    paso = ('(fn PanelStep (Dt)\n'
            '  (Variables|Default|SetTextoT (' + FIC + ' (Variables|Default|GetTextoT) (Variables|Default|GetObjetivo) (Math|Float|Min(Float) Dt 0.0333) (/ 1.0 (Math|Float|Max(Float) (Variables|Default|GetFadeTime) 0.05))))\n'
            '  (' + SPM + ' ' + P + ' "TextoOpacidad" (Variables|Default|GetTextoT))\n'
            '  (if (== (Variables|Default|GetTextoT) (Variables|Default|GetObjetivo))\n'
            '    (' + TICK + ' self false)\n'
            '    (if (< (Variables|Default|GetObjetivo) 0.5)\n'
            '      (' + HID + ' self true))))')
    inicio = ('(fn PanelInit ()\n  (Variables|Default|SetTextoT 0.0)\n  (Variables|Default|SetObjetivo 0.0)\n  (Variables|Default|SetShown false)\n'
              '  (' + SPM + ' ' + P + ' "TextoOpacidad" 0.0)\n  (' + HID + ' self true)\n  (' + TICK + ' self false))')
    return [('PanelInit', inicio), ('Show', show), ('Hide', hide), ('PanelStep', paso)]
ETAPA_TX = 'Entering'    # regla 4: UN asset por script -> una etapa y un tipo por corrida (4 etapas x 'tex' y 'mi' = 8 corridas)
KIND = 'tex'             # 'tex' (importa la textura) o 'mi' (la MI de la lamina con esa textura; despues de 'tex')
def texturas():
    out = {'etapa': ETAPA_TX, 'kind': KIND}
    e = ETAPA_TX; name = 'T_PanelTxt_' + e; tref = TXF + '/' + name + '.' + name
    if KIND == 'tex':
        ok, ex = T(AS + 'exists', {'path': TXF + '/' + name})
        if not ex: T(TX + 'import_file', {'folder_path': TXF, 'asset_name': name, 'source_file': SRC + name + '.png'})
        T(OT + 'set_properties', {'instance': {'refPath': tref}, 'values': json.dumps({'SRGB': False})})
        T(OT + 'set_properties', {'instance': {'refPath': tref}, 'values': json.dumps({'CompressionSettings': 'TC_Grayscale'})})
        ok, sz = T(TX + 'get_size', {'texture': {'refPath': tref}})
        ok, mg = T(OT + 'get_properties', {'instance': {'refPath': tref}, 'properties': ['MipGenSettings', 'SRGB', 'CompressionSettings']})
        ok, tags = T(AS + 'get_asset_tags', {'asset_path': TXF + '/' + name})
        out.update({'size': sz, 'props': str(mg)[:160], 'mips_tag': [t for t in json.dumps(tags).split('"') if 'ip' in t][:4]})
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [TXF + '/' + name]})[0]
    else:
        ok, ex = T(AS + 'exists', {'path': TXF + '/' + name})
        if not ex: return dict(out, err='primero KIND tex de ' + e)
        mname = 'MI_PanelInstrLamina_' + e + '_SC'
        ok, ex = T(AS + 'exists', {'path': MIF + '/' + mname})
        if not ex: T(MI + 'create', {'folder_path': MIF, 'asset_name': mname, 'parent': {'refPath': LAM}})
        T(MI + 'set_texture_parameter', {'instance': {'refPath': MIF + '/' + mname + '.' + mname}, 'name': 'TextoTex', 'value': {'refPath': tref}})
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [MIF + '/' + mname]})[0]
    return out
def crear():
    out = {}
    ok, ex = T(AS + 'exists', {'path': HF + '/BP_InstrPanelV7_SC'})
    if not ex: out['create'] = T(BT + 'create', {'folder_path': HF, 'asset_name': 'BP_InstrPanelV7_SC', 'asset_type': {'refPath': '/Script/Engine.Actor'}})[0]
    B = {'refPath': HBP}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    for n, t in (('Etapa', 'int'), ('bShown', 'bool'), ('FadeTime', 'float'), ('TextoT', 'float'), ('Objetivo', 'float')):
        if ('"' + n + '"') not in sv and ("'" + n + "'") not in sv: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
    if 'LaminaMI' not in sv: T(BT + 'add_object_variable', {'blueprint': B, 'name': 'LaminaMI', 'object_class': '/Script/Engine.MaterialInterface'})
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    if not any('Panel' in rp(c).split('.')[-1] for c in (cs or [])):
        T(AC + 'add_component', {'owner': {'refPath': rp(cdo)}, 'component_type': {'refPath': '/Script/Engine.StaticMeshComponent'}, 'name': 'Panel'})
    ok, gl = T(BT + 'list_graphs', {'blueprint': B}); sg = json.dumps(gl)
    for f in ('PanelInit', 'Show', 'Hide', 'PanelStep'):
        if (':' + f + '"') not in sg: T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': f})
    T(BT + 'compile_blueprint', {'blueprint': B})
    for f, p, t in (('Show', 'K', 'int'), ('PanelStep', 'Dt', 'float')):
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':' + f}})
        if (' ' + p + ')') not in str(d) and ('(' + p + ')') not in str(d):
            T(BT + 'add_function_param', {'graph': {'refPath': HBP + ':' + f}, 'param_name': p, 'param_type': t, 'input_param': True})
    for v in ('Etapa', 'FadeTime', 'LaminaMI'):
        T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': v, 'instance_editable': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, cdo = T(BT + 'get_default_object', {'blueprint': B})
    T(OT + 'set_properties', {'instance': {'refPath': rp(cdo)}, 'values': json.dumps({'FadeTime': 0.4})})
    pc = rp(cdo) + '.Panel'
    for vals in ({'StaticMesh': {'refPath': MESH}}, {'bVisible': True}, {'CastShadow': False}, {'CollisionProfileName': 'NoCollision'}):
        T(OT + 'set_properties', {'instance': {'refPath': pc}, 'values': json.dumps(vals)})
    r = ids({'refPath': HBP + ':Show'}); out['ids'] = r
    cu = cuerpos(r)
    if not cu: out['err'] = 'faltan nodos'; return out
    for f, code in cu:
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':' + f}})
        if str(d).count('(') > 2: out[f] = 'ya'; continue
        ok, _ = T(BT + 'write_graph_dsl', {'graph': {'refPath': HBP + ':' + f}, 'code': code}); out[f] = ok
        if not ok: out['code'] = code[:400]; return out
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':EventGraph'}})
    if 'PanelInit' not in str(eg) or 'PanelStep' not in str(eg):
        # EventGraph del Actor nuevo: BeginPlay/Tick vienen vacios -> cirugia: BeginPlay -> PanelInit, Tick -> PanelStep(Dt)
        ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': HBP + ':EventGraph'}, 'title': ''})
        ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []})
        for ev, fn in (('AddEvent|EventBeginPlay', 'PanelInit'), ('AddEvent|EventTick', 'PanelStep')):
            e = [i for i in (inf or []) if i['type_id'] == ev]
            if not e: e = [{'node': T(BT + 'add_event', {'blueprint': B, 'event_name': ev.split('|')[-1].replace('Event', '', 1)})[1]}]
            ok, ei = T(BT + 'get_node_infos', {'nodes': [e[0]['node']]}); ei = ei[0]
            eo = [q for q in ei['output_pins'] if q['type_id'] == 'Exec'][0]
            if eo.get('connected_pins'): out[fn + '_wire'] = 'ocupado'; continue
            ok, cn = T(BT + 'create_node', {'graph': {'refPath': HBP + ':EventGraph'}, 'type_id': 'CallFunction|' + fn, 'pos': {'x': ei['position']['x'] + 300, 'y': ei['position']['y']}})
            ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
            w = [T(BT + 'connect_pins', {'output_pin': eo['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
            if fn == 'PanelStep':
                so = [q for q in ei['output_pins'] if q['name'] == 'DeltaSeconds']; ti = [q for q in ci['input_pins'] if q['name'] == 'Dt']
                w.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin Dt')
            out[fn + '_wire'] = w
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': HBP + ':EventGraph'}}); out['eventgraph'] = str(eg)[:500]
    if out['compile_0']: out['saved'] = T(AS + 'save_assets', {'asset_paths': [HF + '/BP_InstrPanelV7_SC']})[0]
    return out
def colocar():
    out = {}
    K, E = ETAPAS[CELDA]
    ok, cur = T(SC + 'get_current_level', {})
    if CELDA not in str(cur): return {'err': 'abrir ' + CELDA + ' (is_dirty antes)', 'cur': str(cur)}
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); acts = [rp(x) for x in (a or [])]
    out['antes'] = len(acts)
    if any('BP_InstrPanelV7_SC' in x for x in acts): out['ya'] = True; return out
    ps = [x for x in acts if 'PlayerStart' in x]
    if not ps: out['err'] = 'sin PlayerStart: poner el ojo a mano'; return out
    ok, xf = T(AC + 'get_actor_transform', {'actor': {'refPath': ps[0]}})
    f = math.radians(xf['rotation']['yaw'])
    eye = [xf['location']['x'], xf['location']['y'], xf['location']['z'] + 120.0]
    pos = {'x': eye[0] + 150.0 * math.cos(f), 'y': eye[1] + 150.0 * math.sin(f), 'z': eye[2] + 25.0}
    rot = {'pitch': 0, 'yaw': xf['rotation']['yaw'] + 90.0, 'roll': 0}
    pxf = {'location': pos, 'rotation': rot, 'scale': {'x': 1, 'y': 1, 'z': 1}}
    ok, tp = T(SC + 'add_to_scene_from_class', {'actor_type': {'refPath': '/Script/Engine.TargetPoint'}, 'name': 'sc%d_panel' % K, 'xform': pxf})
    tpr = rp(tp[0] if isinstance(tp, list) else tp)
    T(AC + 'set_label', {'actor': {'refPath': tpr}, 'label': 'sc%d_panel' % K}); T(AC + 'add_tag', {'actor': {'refPath': tpr}, 'tag': 'sc%d_panel' % K})
    ok, pa = T(SC + 'add_to_scene_from_asset', {'asset_path': HF + '/BP_InstrPanelV7_SC', 'name': 'InstrPanel_' + E, 'xform': pxf})
    par = rp(pa[0] if isinstance(pa, list) else pa)
    T(AC + 'set_label', {'actor': {'refPath': par}, 'label': 'InstrPanel_' + E})
    mi = MIF + '/MI_PanelInstrLamina_' + E + '_SC.MI_PanelInstrLamina_' + E + '_SC'
    T(OT + 'set_properties', {'instance': {'refPath': par}, 'values': json.dumps({'Etapa': K})})
    T(OT + 'set_properties', {'instance': {'refPath': par}, 'values': json.dumps({'LaminaMI': {'refPath': mi}})})
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': par}, 'properties': ['Etapa', 'LaminaMI', 'FadeTime']}); out['valores'] = v
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); out['despues'] = len(a or [])
    out['panel'] = par.split('.')[-1]; out['xf'] = pxf; out['ojo'] = eye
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
    if FASE in ('texturas', 'sondear', 'crear') and not neutro(): return {'err': 'no neutro o PIE'}
    if FASE == 'texturas': r = texturas()
    elif FASE == 'sondear':
        ok, ex = T(AS + 'exists', {'path': HF + '/BP_InstrPanelV7_SC'})
        G = {'refPath': (HBP + ':EventGraph') if ex else '/Game/SoulCharger/ObraV7/Blueprints/BP_SeqRigV7_SC.BP_SeqRigV7_SC:EventGraph'}
        r = ids(G)
    elif FASE == 'crear': r = crear()
    elif FASE == 'colocar': r = colocar()
    else: r = {'err': 'FASE'}
    r['fase'] = FASE; r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
