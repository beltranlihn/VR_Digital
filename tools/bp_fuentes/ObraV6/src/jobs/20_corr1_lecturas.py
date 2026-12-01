import json
# tpl_lib.py (CORRECCIONES-1, agente B) - cabecera COMUN de los jobs a medida de la tanda (lecturas, cirugias, niveles, Partitura).
# make_jobs_corr1.py la pega al principio de cada job y despues agrega CFG = {...} y el cuerpo (tpl_*.py). No se corre sola.
# Reglas (REGLAS-AGENTES-NOCHE.md): try/except BaseException en run(); resultado completo a out/<job>.json; canario (nivel abierto
# y PIE); nunca guarda (el agente guarda despues con save_assets([rutas]) explicitas: cada json trae la lista "guardar").
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
EA = 'EditorToolset.EditorAppToolset.'
NEUTRO = 'Test_QuestCtrl'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:300])
        return False, None


def gk(d, k, default=None):
    # los dicts que devuelven las tools son _StrictDict: sin .get(k, default) (clean_orphans.py, quirks del sandbox)
    try:
        return d[k] if (d is not None and k in d) else default
    except BaseException:
        return default


def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)


def jl(x):
    # get_properties devuelve un json en string
    if isinstance(x, str):
        try:
            return json.loads(x)
        except BaseException:
            return x
    return x


def read_json(path):
    ok, txt = T(AS + 'read_file', {'file_path': path})
    if not ok:
        return None
    if isinstance(txt, dict):
        txt = gk(txt, 'content', '')
    try:
        return json.loads(txt)
    except BaseException:
        return None


def write_json(path, obj):
    T(AS + 'write_file', {'file_path': path, 'content': json.dumps(obj, indent=1, default=str)})


def level_now():
    ok, lv = T(ST + 'get_current_level', {})
    return str(lv)


def pie_on():
    ok, pie = T(EA + 'IsPIERunning', {})
    return bool(pie)


def actors():
    """[(refPath, clase)] del nivel abierto"""
    ok, acts = T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []})
    r = []
    for a in (acts or []):
        ref = rp(a)
        ok, cl = T(OT + 'get_class', {'instance': {'refPath': ref}})
        r.append((ref, rp(cl).split('.')[-1]))
    return r


def of_class(acts, cls):
    return [r for r, c in acts if c == cls]


def tagged(tag):
    ok, acts = T(ST + 'find_actors', {'name': '', 'tag': tag, 'collision_channels': []})
    return [rp(a) for a in (acts or [])]


def props(ref, names):
    out = {}
    for i in range(0, len(names), 25):
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': names[i:i + 25]})
        v = jl(v)
        if ok and isinstance(v, dict):
            out.update(v)
        elif not ok:
            # una propiedad que no existe tumba el lote: se reintenta de a una
            for n in names[i:i + 25]:
                ok1, v1 = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': [n]})
                v1 = jl(v1)
                if ok1 and isinstance(v1, dict):
                    out.update(v1)
                else:
                    out[n] = '<no se pudo leer>'
    return out


def set_one(ref, k, val):
    """una propiedad por llamada (una que falla no tumba las demas); devuelve True si quedo escrita sin error"""
    n0 = len(LOG)
    ok, _ = T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({k: val})})
    if (not ok or len(LOG) > n0) and val is None:
        n0 = len(LOG)
        ok, _ = T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps({k: 'None'})})
    return ok and len(LOG) == n0


def bp_vars(bp):
    ok, vs = T(BT + 'list_variables', {'blueprint': {'refPath': bp}})
    out = []
    for x in (vs or []):
        out.append(gk(x, 'name') if isinstance(x, dict) else str(x))
    return out


def cdo_of(bp):
    ok, c = T(BT + 'get_default_object', {'blueprint': {'refPath': bp}})
    return rp(c) if ok else None


# ------------------------------------------------------------------------------------------------ nodos (cirugia)
def nodes(g):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
    ns = ns or []
    ok, inf = T(BT + 'get_node_infos', {'nodes': [{'refPath': rp(n)} for n in ns]})
    out = []
    for n, i in zip(ns, inf or []):
        try:
            i = dict(i)
        except BaseException:
            continue
        i['_ref'] = rp(n)
        out.append(i)
    return out


def tid(i):
    return str(gk(i, 'type_id', ''))


def short(t):
    return t.split('|')[-1]


def is_call(i, name):
    # una llamada a la funcion/variable "name": el type_id termina en |name (CallFunction|X, Class|Y|X o la forma corta |X de una
    # colision de nombres); nunca un getter/setter de variable propia
    t = tid(i)
    return short(t) == short(name) and not t.startswith('Variables|')


def find_one(ns, name):
    c = [i for i in ns if is_call(i, name)]
    return c


def pin(i, d, name):
    for p in gk(i, 'input_pins' if d == 'in' else 'output_pins', []):
        if gk(p, 'name') == name:
            return p
    return None


def pins_named(i, d):
    return [gk(p, 'name') for p in gk(i, 'input_pins' if d == 'in' else 'output_pins', [])]


def entry(ns):
    for i in ns:
        if 'FunctionEntry' in i['_ref'] or 'FunctionEntry' in tid(i):
            return i
    return None


def info(ref):
    ok, inf = T(BT + 'get_node_infos', {'nodes': [{'refPath': ref}]})
    return inf[0] if ok and inf else None


def mk(g, type_id, near=None, dy=160):
    p = gk(near or {}, 'position') or {'x': 0, 'y': 0}
    ok, n = T(BT + 'create_node', {'graph': {'refPath': g}, 'type_id': type_id, 'pos': {'x': gk(p, 'x', 0) + 40, 'y': gk(p, 'y', 0) + dy}})
    return info(rp(n)) if ok else None


def link(o, i):
    return T(BT + 'connect_pins', {'output_pin': o, 'input_pin': i})[0]


def unlink(o, i):
    return T(BT + 'break_pins', {'output_pin': o, 'input_pin': i})[0]


def compile_bp(bp):
    n0 = len(LOG)
    ok, c = T(BT + 'compile_blueprint', {'blueprint': {'refPath': bp}})
    return {'ok': ok and len(LOG) == n0, 'r': str(c)[:300], 'log': LOG[n0:n0 + 3]}


def read_dsl(g):
    ok, s = T(BT + 'read_graph_dsl', {'graph': {'refPath': g}})
    return str(s) if ok else None

# ======== job 20_corr1_lecturas (armado por src/corr1/b/make_jobs_corr1.py: no editar a mano)
CFG = {'job': '20_corr1_lecturas', 'out_dir': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/', 'graphs': {'/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC': ['HeartZoneFx', 'ReadBPM', 'CacheBio', 'BeatBackup', 'SenseHeart'], '/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC': ['SRePrep', 'SReMech'], '/Game/SoulCharger/ObraV6/Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC': ['SHaTick', 'SHaMech'], '/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC': ['DemoTick'], '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC': ['StageIntro', 'SSuMech'], '/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC.BP_LovingFocus_V6_SC': ['EventGraph', 'LfStep'], '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC': ['SAtMech'], '/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC': ['V6Run']}, 'cdos': {'cdo_obra': ('/Game/SoulCharger/Obra/Blueprints/BP_Obra_SC.BP_Obra_SC', ['AmbClips', 'AmbVolumes', 'AmbFadeIn', 'AmbFadeOut']), 'cdo_tb': ('/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC', ['SlotColorA', 'SlotColorB']), 'cdo_hm': ('/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC', ['BackupAfter', 'ActivateDelay', 'DeactivateDelay', 'BeatDiv', 'StageBeats', 'OrbitAtBeat', 'HeartHorizMax', 'HeartVDropMin', 'HeartVDropMax', 'VO16', 'VO16h', 'VO17a', 'VO17c', 'bAutoHand', 'bRightHand', 'bIgnoreTracking', 'bFakeBeat', 'bForceZone']), 'cdo_aw': ('/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC', ['bDismantle', 'PadStagger', 'PadFlyTime', 'BodyFrom', 'BodySinkTime', 'EyePos', 'HangDrop', 'EndHold', 'LoopLen', 'Voice', 'Harp', 'Mode'])}, 'bpvars': ['/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC', '/Game/SoulCharger/Core/Signals/BP_BioHub.BP_BioHub', '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC', '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_FluidMedium_SC.BP_FluidMedium_SC', '/Game/SoulCharger/Demo/Blueprints/BP_DemoAmb_SC.BP_DemoAmb_SC', '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_LovingCell_SC.BP_LovingCell_SC'], 'verif': [{'id': 'Class|BPSoulV6SC|BornObra', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC:SHaMech'}, {'id': 'Class|BPInstrPanelV6SC|SetSlotA', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC:SSuMech'}, {'id': 'Class|BPInstrPanelV6SC|SetSlotB', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC:SSuMech'}, {'id': 'Class|BPInstrPanelV6SC|PanelLabel', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC:SSuMech'}, {'id': 'Class|BPInstrPanelV6SC|Demo7Play', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC:SSuMech'}, {'id': 'Class|BPAttractWorldSC|GetClock', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPAttractWorldSC|GetEyePos', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPAttractWorldSC|GetHangDrop', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPPartituraV6SC|GetAttrHangSaleA', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPPartituraV6SC|GetAttrHangSaleTope', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPPartituraV6SC|GetAttrCodaCola', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPAttractWorldSC|GetEvLast', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Class|BPAttractWorldSC|GetAirComps', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC:SAtMech'}, {'id': 'Audio|SpawnSoundatLocation', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC:V6Run', 'pins': True}, {'id': 'Class|AudioComponent|SetVolumeMultiplier', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC:V6Run', 'pins': True}, {'id': 'Class|BPHeartManagerSC|SetAutoHand', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC:SRePrep', 'pins': True}, {'id': 'Class|BPProtoSoulSC|GetSize', 'graph': '/Game/SoulCharger/ObraV6/Blueprints/BP_SoulV6_SC.BP_SoulV6_SC:Born', 'pins': True}], 'ops': [{'op': 'insert_first', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC', 'graph': 'SReMech', 'new': 'CallFunction|SReGate'}, {'op': 'set_pin', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageRecognizing_V6_SC.BP_StageRecognizing_V6_SC', 'graph': 'SRePrep', 'anchor': 'Class|BPHeartManagerSC|SetAutoHand', 'pin': 'bAutoHand', 'value': 'true', 'getter': 'Variables|A-Autor|GetYes'}, {'op': 'insert_after', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC', 'graph': 'SHaTick', 'anchor': 'CallFunction|SHaMech', 'new': ['CallFunction|SHaRing']}, {'op': 'bypass', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageHall_V6_SC.BP_StageHall_V6_SC', 'graph': 'SHaMech', 'anchor': 'CallFunction|SHaBorn'}, {'op': 'branch_true', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC', 'graph': 'DemoTick', 'literal': '7', 'new': 'CallFunction|Demo7Tick'}, {'op': 'replace', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC', 'graph': 'StageIntro', 'anchor': 'CallFunction|SSuPanelUp', 'new': 'CallFunction|SSuPanelUpC1'}, {'op': 'replace', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageSurrounding_V6_SC.BP_StageSurrounding_V6_SC', 'graph': 'SSuMech', 'anchor': 'CallFunction|SSuTut', 'new': 'CallFunction|SSuTutC1'}, {'op': 'insert_after', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC.BP_LovingFocus_V6_SC', 'graph': 'EventGraph', 'anchor': 'CallFunction|LfStep', 'new': ['CallFunction|LfFocusFx']}, {'op': 'replace', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC.BP_LovingFocus_V6_SC', 'graph': 'LfStep', 'anchor': 'CallFunction|LfDot', 'new': 'CallFunction|LfDotC1'}, {'op': 'replace', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC', 'graph': 'SAtMech', 'anchor': 'CallFunction|SAtCoda', 'new': 'CallFunction|SAtCodaC1'}, {'op': 'replace', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_StageAttracting_V6_SC.BP_StageAttracting_V6_SC', 'graph': 'SAtMech', 'anchor': 'CallFunction|SAtRise', 'new': 'CallFunction|SAtRiseC1'}, {'op': 'insert_after', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC', 'graph': 'V6Run', 'anchor': 'CallFunction|V6TitleTick', 'new': ['CallFunction|V6AmbPick', 'CallFunction|V6AmbTick', 'CallFunction|V6SfxTick']}], 'niveles': {'/Game/SoulCharger/Demo/Maps/L_Demo_Heart': {'actores': [{'cls': 'BP_BioHub_C', 'props': '@vars:/Game/SoulCharger/Core/Signals/BP_BioHub.BP_BioHub'}, {'cls': 'BP_HeartManager_SC_C', 'props': ['BackupAfter', 'ActivateDelay', 'DeactivateDelay', 'BeatDiv', 'StageBeats', 'OrbitAtBeat', 'HeartHorizMax', 'HeartVDropMin', 'HeartVDropMax', 'VO16', 'VO16h', 'VO17a', 'VO17c', 'bAutoHand', 'bRightHand', 'bIgnoreTracking', 'bFakeBeat', 'bForceZone']}]}, '/Game/SoulCharger/ObraV6/Maps/V6_Recognizing': {'actores': [{'cls': 'BP_HeartManager_SC_C', 'props': ['BackupAfter', 'ActivateDelay', 'DeactivateDelay', 'BeatDiv', 'StageBeats', 'OrbitAtBeat', 'HeartHorizMax', 'HeartVDropMin', 'HeartVDropMax', 'VO16', 'VO16h', 'VO17a', 'VO17c', 'bAutoHand', 'bRightHand', 'bIgnoreTracking', 'bFakeBeat', 'bForceZone']}, {'cls': 'BP_BioHub_C', 'props': []}, {'cls': 'BP_DemoAmb_SC_C', 'props': ['Clip', 'Volume']}, {'cls': 'BP_StageRecognizing_V6_SC_C', 'props': ['ZoneHold', 'HeartForceAt', 'bYes', 'GatePh']}]}, '/Game/SoulCharger/ObraV6/Maps/V6_Hall': {'actores': [{'cls': 'BP_StageHall_V6_SC_C', 'props': ['RingFrom', 'RingForce', 'RingUntil', 'RingNearCm']}, {'cls': 'BP_ProtoSoul_SC_C', 'props': ['Size'], 'xform': True}], 'tags': ['hall_soul_present']}, '/Game/SoulCharger/ObraV6/Maps/V6_Surrounding': {'actores': [{'cls': 'BP_TBDirector_NC_C', 'props': ['SlotColorA', 'SlotColorB']}, {'cls': 'BP_ICTutor_IC_C', 'props': []}, {'cls': 'BP_ICFlow_IC_C', 'props': []}, {'cls': 'BP_DemoAmb_SC_C', 'props': ['Clip', 'Volume']}]}, '/Game/SoulCharger/ObraV6/Maps/V6_Loving': {'actores': [{'cls': 'BP_LovingCell_SC_C', 'props': [], 'xform': True, 'bounds': True}, {'cls': 'BP_FluidMedium_SC_C', 'props': ['FarCellCount', 'MidCellCount']}, {'cls': 'BP_LovingFocus_V6_SC_C', 'props': ['bWords', 'FocusLight', 'LightTol', 'NoiseStir', 'AgitActive', 'AgitCalm', 'SleepDim', 'FocusRise', 'FocusFallMul', 'GazeDeg', 'GazeOut', 'StirVol', 'HapFocus', 'MergeGap', 'MergeTime', 'ShrinkBy', 'MainScaleHi', 'MainScaleLo', 'DotSize', 'DotDist', 'Mode']}]}, '/Game/SoulCharger/ObraV6/Maps/V6_Attracting': {'actores': [{'cls': 'BP_AttractWorld_SC_C', 'props': ['bDismantle', 'PadStagger', 'PadFlyTime', 'BodyFrom', 'BodySinkTime', 'EyePos', 'HangDrop', 'EndHold', 'LoopLen', 'Voice', 'Harp', 'Mode']}, {'cls': 'BP_Harp_SC_C', 'props': [], 'comps': True}, {'cls': 'BP_StageAttracting_V6_SC_C', 'props': ['HangLeaveSpan', 'HomeBlend', 'SfxVol']}], 'tags': ['v6_start', 'sc3_melody']}, '/Game/SoulCharger/ObraV6/Maps/V6_Entering': {'actores': [{'cls': 'BP_DemoAmb_SC_C', 'props': ['Clip', 'Volume']}]}, '/Game/SoulCharger/ObraV6/L_SoulCharger_V6': {'actores': [{'cls': 'BP_ObraV6_SC_C', 'props': ['DebugStage', 'Speed', 'bAuto', 'SfxVol', 'AmbFadeIn']}, {'cls': 'BP_SoulV6_SC_C', 'props': ['BodyBig', 'BigScale', 'HallRingFit']}]}, '/Game/SoulCharger/Obra/L_SoulCharger_Obra': {'actores': [{'cls': 'BP_Obra_SC_C', 'props': ['AmbClips', 'AmbVolumes', 'AmbFadeIn', 'AmbFadeOut']}]}, '/Game/SoulCharger/ObraV6/Maps/Test_SoulV6': {'actores': [{'cls': 'BP_SoulV6_SC_C', 'props': ['BodyBig', 'HallRingFit']}]}}}
# tpl_cirugia.py - cuerpo de los jobs de CIRUGIA de la tanda (CFG['ops']). Regla 10: un grafo existente no se reescribe; cada op toca
# uno o dos nodos y reconecta. Idempotente: si el nodo nuevo ya esta en el grafo, la op se salta ("ya"). Con CFG['dry'] solo
# localiza las anclas (lo usa el job 20 de lecturas) y no crea ni conecta nada.
# Ops:
#   insert_first  graph, new            FunctionEntry.then -> new -> lo que seguia
#   insert_after  graph, anchor, new[]  anchor.then -> new[0] -> ... -> lo que seguia
#   replace       graph, anchor, new    el nodo nuevo toma los enlaces de exec y los de datos (por nombre de pin) del viejo; el viejo
#                                       queda suelto (clean_orphans.py lo barre)
#   bypass        graph, anchor         lo que entraba al anchor va a lo que salia de el; el anchor queda suelto
#   set_pin       graph, anchor, pin, value, getter   set_pin_value + get_pin_value; si no queda, cablea el getter (bYes)
#   branch_true   graph, literal, new   el Branch cuya condicion compara contra el literal: su salida True -> new


def op_insert(g, ns, src_node, new_ids, res):
    outp = pin(src_node, 'out', 'then')
    if outp is None:
        res['err'] = 'sin pin then en ' + tid(src_node); return
    olds = list(gk(outp, 'connected_pins') or [])
    prev, made = src_node, []
    for t in new_ids:
        n = mk(g, t, prev)
        if not n:
            res['err'] = 'create_node fallo: ' + t; return
        made.append(n)
        prev = n
    for o in olds:
        unlink(outp['pin_id'], o)
    link(outp['pin_id'], pin(made[0], 'in', 'execute')['pin_id'])
    for a, b in zip(made, made[1:]):
        link(pin(a, 'out', 'then')['pin_id'], pin(b, 'in', 'execute')['pin_id'])
    for o in olds:
        link(pin(made[-1], 'out', 'then')['pin_id'], o)
    res['hecho'] = 'insertados %s; seguian %d' % ([tid(m) for m in made], len(olds))


def op_replace(g, ns, old, new_id, res):
    n = mk(g, new_id, old, 0)
    if not n:
        res['err'] = 'create_node fallo: ' + new_id; return
    moved = []
    for p in gk(old, 'input_pins', []):
        q = pin(n, 'in', p['name'])
        for s in list(gk(p, 'connected_pins') or []):
            if q is None:
                res.setdefault('sin_par', []).append('in ' + p['name']); continue
            unlink(s, p['pin_id']); link(s, q['pin_id']); moved.append('in ' + p['name'])
    for p in gk(old, 'output_pins', []):
        q = pin(n, 'out', p['name'])
        for d in list(gk(p, 'connected_pins') or []):
            if q is None:
                res.setdefault('sin_par', []).append('out ' + p['name']); continue
            unlink(p['pin_id'], d); link(q['pin_id'], d); moved.append('out ' + p['name'])
    res['hecho'] = 'reemplazado %s -> %s; enlaces movidos %s' % (tid(old), tid(n), moved)


def op_bypass(old, res):
    ex, th = pin(old, 'in', 'execute'), pin(old, 'out', 'then')
    srcs, dsts = list(gk(ex, 'connected_pins') or []), list(gk(th, 'connected_pins') or [])
    for s in srcs:
        unlink(s, ex['pin_id'])
    for d in dsts:
        unlink(th['pin_id'], d)
    for s in srcs:
        for d in dsts:
            link(s, d)
    res['hecho'] = 'puenteado %s (%d entradas -> %d salidas)' % (tid(old), len(srcs), len(dsts))


def op_set_pin(g, node, o, res):
    p = pin(node, 'in', o['pin'])
    if p is None:
        res['err'] = 'pin %s no existe; pines: %s' % (o['pin'], pins_named(node, 'in')); return
    T(BT + 'set_pin_value', {'pin': p['pin_id'], 'value': o['value']})
    ok, v = T(BT + 'get_pin_value', {'pin': p['pin_id']})
    res['valor'] = str(v)
    if str(v).lower() in (str(o['value']).lower(), '1', '1.0'):
        res['hecho'] = 'pin %s = %s' % (o['pin'], v); return
    gt = mk(g, o['getter'], node, -120)
    if gt and gk(gt, 'output_pins'):
        for s in list(gk(p, 'connected_pins') or []):
            unlink(s, p['pin_id'])
        link(gt['output_pins'][0]['pin_id'], p['pin_id'])
        res['hecho'] = 'set_pin_value no quedo (%s): cableado %s' % (v, tid(gt))
    else:
        res['err'] = 'ni set_pin_value ni el getter ' + o['getter']


def lit_of(node):
    out = []
    for p in gk(node, 'input_pins', []):
        if not gk(p, 'connected_pins'):
            ok, v = T(BT + 'get_pin_value', {'pin': p['pin_id']})
            out.append(str(v))
    return out


def op_branch_true(g, ns, o, res):
    cands = []
    for i in ns:
        t = tid(i) + ' ' + i['_ref']
        if 'Branch' not in t and 'IfThenElse' not in t:
            continue
        c = pin(i, 'in', 'Condition')
        if not c or not gk(c, 'connected_pins'):
            continue
        src = info(rp(gk(c['connected_pins'][0], 'node')))
        if src is None:
            continue
        lits = [x.split('.')[0] for x in lit_of(src)]
        if str(o['literal']) in lits:
            cands.append(i)
    res['candidatos'] = [c['_ref'].split(':')[-1] for c in cands]
    if len(cands) != 1:
        res['err'] = 'Branch con literal %s: %d candidatos (tiene que ser 1)' % (o['literal'], len(cands)); return
    br = cands[0]
    if gk(res, 'dry'):
        res['hecho'] = 'ancla ok (dry)'; return
    th = pin(br, 'out', 'then')
    for d in list(gk(th, 'connected_pins') or []):
        unlink(th['pin_id'], d)
    n = mk(g, o['new'], br)
    link(th['pin_id'], pin(n, 'in', 'execute')['pin_id'])
    res['hecho'] = 'True del Branch (== %s) -> %s; la cadena vieja queda suelta' % (o['literal'], tid(n))


def cirugia(o, dry):
    g = o['bp'] + ':' + o['graph']
    res = {'op': o['op'], 'grafo': o['graph'], 'bp': o['bp'].split('.')[-1], 'dry': dry}
    ns = nodes(g)
    res['nodos'] = len(ns)
    if not ns:
        res['err'] = 'grafo vacio o inexistente'; return res
    newn = gk(o, 'new')
    for nn in (newn if isinstance(newn, list) else [newn] if newn else []):
        if find_one(ns, nn) and o['op'] != 'set_pin':
            res['ya'] = 'el nodo %s ya esta en el grafo: no se repite' % nn
            return res
    if o['op'] == 'insert_first':
        e = entry(ns)
        if not e:
            res['err'] = 'sin FunctionEntry'; return res
        res['ancla'] = 'FunctionEntry'
        if not dry:
            op_insert(g, ns, e, [o['new']], res)
    elif o['op'] == 'branch_true':
        op_branch_true(g, ns, o, res)
    else:
        c = find_one(ns, o['anchor'])
        res['ancla'] = '%s x%d' % (o['anchor'], len(c))
        if len(c) != 1:
            res['err'] = 'ancla %s: %d nodos (tiene que ser 1)' % (o['anchor'], len(c)); return res
        a = c[0]
        if o['op'] == 'set_pin':
            p = pin(a, 'in', o['pin'])
            ok, v = (T(BT + 'get_pin_value', {'pin': p['pin_id']}) if p else (False, None))
            res['antes'] = str(v) if p else 'pin %s no existe: %s' % (o['pin'], pins_named(a, 'in'))
            if not dry:
                op_set_pin(g, a, o, res)
        elif dry:
            res['enlaces'] = {'exec_in': len(gk(pin(a, 'in', 'execute') or {}, 'connected_pins') or []),
                              'then': len(gk(pin(a, 'out', 'then') or {}, 'connected_pins') or [])}
        elif o['op'] == 'insert_after':
            op_insert(g, ns, a, o['new'], res)
        elif o['op'] == 'replace':
            op_replace(g, ns, a, o['new'], res)
        elif o['op'] == 'bypass':
            op_bypass(a, res)
    return res


def run_cirugias(ops, dry):
    out = []
    for o in ops:
        n0 = len(LOG)
        try:
            r = cirugia(o, dry)
        except BaseException as e:
            r = {'op': o['op'], 'grafo': o['graph'], 'err': 'excepcion: ' + str(e)[:200]}
        r['log'] = LOG[n0:n0 + 4]
        out.append(r)
    return out


def run_cirugia_job():
    res = {'job': CFG['job']}
    try:
        if pie_on():
            res['err'] = 'PIE corriendo: no se toca nada (regla 8)'
            return res
        lv = level_now()
        res['nivel'] = lv
        res['cirugias'] = run_cirugias(CFG['ops'], False)
        res['compilar'] = {}
        res['lectura'] = {}
        for bp in sorted(set(o['bp'] for o in CFG['ops'])):
            res['compilar'][bp.split('.')[-1]] = compile_bp(bp)
        for j, o in enumerate(CFG['ops']):
            s = read_dsl(o['bp'] + ':' + o['graph']) or ''
            res['lectura'][o['graph']] = s[:3000]
            want = [o['new']] if isinstance(gk(o, 'new'), str) else (gk(o, 'new') or [])
            res.setdefault('chequeo', {})['%d %s %s' % (j, o['graph'], o['op'])] = {w: (w.split('|')[-1] in s) for w in want}
        res['guardar'] = sorted(set(o['bp'].split('.')[0] for o in CFG['ops']))
        res['canario_nivel_igual'] = level_now() == lv
        res['errores'] = [r for r in res['cirugias'] if gk(r, 'err')]
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['log'] = LOG[:60]
    write_json(CFG['out'], res)
    return {'job': CFG['job'], 'err': gk(res, 'err'), 'errores_ops': len(gk(res, 'errores', [])),
            'hechas': [gk(r, 'hecho') or gk(r, 'ya') for r in gk(res, 'cirugias', [])], 'canario_nivel_igual': gk(res, 'canario_nivel_igual')}
# tpl_lecturas.py - cuerpo del job 20 (LECTURAS DE CONFIRMACION de SPEC-CORRECCIONES-1 §9 paso 1). Solo lee: no crea, no conecta,
# no compila, no guarda. Escribe out/20_corr1_lect_comun.json (siempre) y out/20_corr1_lect_<nivel>.json (lo del nivel abierto).
# Se corre una vez en cada nivel de CFG['niveles'] (A abre cada uno con is_dirty antes del load_level); la parte comun se repite
# igual en todas (es barata). Lo que leen los jobs siguientes:
#   23c (V6_Recognizing)  <- 20_corr1_lect_L_Demo_Heart.json   (todas las propiedades del BP_BioHub de BDW)
#   28e (L_SoulCharger_V6) <- 20_corr1_lect_comun.json          (AmbClips de BP_Obra_SC)


def run():
    res = {'job': CFG['job']}
    try:
        lv = level_now()
        res['nivel'] = lv
        res['pie'] = pie_on()
        com = {'grafos': {}, 'chequeos': {}}
        # 3.1: el umbral del latido (bBioOk en la condicion de bHeartZone)
        for bp, fns in CFG['graphs'].items():
            for f in fns:
                s = read_dsl(bp + ':' + f)
                com['grafos'][bp.split('.')[-1] + '.' + f] = s
        hz = com['grafos'].get('BP_HeartManager_SC.HeartZoneFx') or ''
        com['chequeos']['HeartZoneFx_usa_BioOk'] = ('BioOk' in hz) if hz else 'sin lectura'
        for k, (bp, names) in CFG['cdos'].items():
            c = cdo_of(bp)
            com[k] = props(c, names) if c else 'sin CDO'
        com['variables'] = {}
        for bp in CFG['bpvars']:
            com['variables'][bp.split('.')[-1]] = bp_vars(bp)
        # los VERIFICAR: find_node_types (y los pines) sin escribir nada
        com['verificar'] = {}
        for x in CFG['verif']:
            ok, r = T(BT + 'find_node_types', {'graph': {'refPath': x['graph']}, 'type_id_filter': x['id'], 'context_pins': []})
            hits = [str(gk(t, 'type_id', t)) if not isinstance(t, str) else t for t in (r or [])]
            e = {'exacto': x['id'] in hits, 'parecidos': hits[:6]}
            if x.get('pins'):
                ok, pp = T(BT + 'get_node_type_pins', {'graph': {'refPath': x['graph']}, 'type_id': x['id']})
                e['pines'] = str(pp)[:600]
            com['verificar'][x['id']] = e
        # las anclas de todas las cirugias (en seco)
        com['anclas'] = run_cirugias(CFG['ops'], True)
        com['anclas_mal'] = [a for a in com['anclas'] if gk(a, 'err')]
        write_json(CFG['out_dir'] + '20_corr1_lect_comun.json', {'nivel_al_leer': lv, 'comun': com, 'log': LOG[:40]})
        res['comun'] = {'anclas_mal': len(com['anclas_mal']), 'verificar_no_exactos': [k for k, v in com['verificar'].items() if not v['exacto']],
                        'HeartZoneFx_usa_BioOk': com['chequeos']['HeartZoneFx_usa_BioOk']}
        # lo del nivel abierto
        name = lv.split('/')[-1]
        spec = CFG['niveles'].get(lv)
        if spec is None:
            res['nivel_datos'] = 'nivel sin lecturas propias (%s): solo la parte comun' % name
        else:
            acts = actors()
            nd = {'n_actores': len(acts), 'clases': sorted(set(c for r, c in acts)), 'actores': {}, 'tags': {}}
            for a in spec.get('actores', []):
                refs = of_class(acts, a['cls'])
                if not refs:
                    nd['actores'][a['cls']] = None
                    continue
                for j, ref in enumerate(refs):
                    names = a['props']
                    if isinstance(names, str) and names.startswith('@vars:'):
                        names = bp_vars(names[6:])
                    d = props(ref, names) if names else {}
                    if a.get('xform'):
                        ok, t = T(AT + 'get_actor_transform', {'actor': {'refPath': ref}})
                        d['_transform'] = jl(t)
                    if a.get('bounds'):
                        ok, b = T(AT + 'get_actor_bounds', {'actor': {'refPath': ref}})
                        d['_bounds'] = jl(b)
                    if a.get('comps'):
                        ok, cs = T(AT + 'get_components', {'actor': {'refPath': ref}})
                        d['_comps'] = [rp(c).split('.')[-1] for c in (cs or [])]
                    d['_ref'] = ref
                    nd['actores'][a['cls'] + ('' if j == 0 else '#%d' % j)] = d
            for t in spec.get('tags', []):
                rs = tagged(t)
                nd['tags'][t] = []
                for r in rs:
                    ok, tr = T(AT + 'get_actor_transform', {'actor': {'refPath': r}})
                    nd['tags'][t].append({'ref': r, 'transform': jl(tr)})
            write_json(CFG['out_dir'] + '20_corr1_lect_%s.json' % name, {'nivel': lv, 'datos': nd, 'log': LOG[:40]})
            res['nivel_datos'] = {'n_actores': nd['n_actores'], 'leidos': {k: (v is not None) for k, v in nd['actores'].items()},
                                  'tags': {k: len(v) for k, v in nd['tags'].items()}}
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['nlog'] = len(LOG)
    return res
