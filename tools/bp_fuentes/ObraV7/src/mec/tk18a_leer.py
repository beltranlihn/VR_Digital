# tk18a_leer.py (MEC, 2026-11-23; partido 12:59 por la regla nueva de TURNO: execute_tool_script < 60 s, sin PIE ni esperas).
# SOLO LECTURA. NO termina con result=run(). Los BP quedan sucios por leerlos: NO guardar.
# Cada corrida hace UNA cosa y corta sola a los PRESUPUESTO s; si corta, devuelve 'siguiente' -> volver a correr con DESDE = ese valor.
# FASE 'grafos'   (Test_QuestCtrl) BPN: grafos pedidos + variables + componentes de UNA BP -> out/tk18_<BPN>.dsl.txt
#                 (BP_TBDirector_NC: ademas el argumento de clase del SpawnActor de MountPalette -> decide 18b).
# FASE 'buscar'   (Test_QuestCtrl) BPN, DESDE: find_nodes de MountPalette/SetChildActorClass/SpawnActor/ArtSense en todos los
#                 grafos de la BP, por tandas -> out/tk18_<BPN>_busca.json (acumula entre corridas).
# FASE 'restore'  (Test_QuestCtrl) BPN = BP_SeqRig_SC o BP_TBDirector_NC, DESDE: variables + nodos por grafo (conteo) para
#                 comparar con su tracker despues del Restore de las 12:53 (autosave 12:08) -> out/tk18_restore_<BPN>.json.
# FASE 'instancia'(V7_Surrounding) propiedades de TBDirector -> out/tk18_tbdirector_viejo.json.
# FASE 'refs'     (V7_Surrounding) DESDE: barrido de quien referencia a TBDirector, por tandas -> out/tk18_tbdirector_refs.json.
import json, re, time
FASE = 'grafos'
BPN = 'BP_TBDirector_NC'
DESDE = 0
PRESUPUESTO = 40.0
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
RUTAS = {'BP_TBDirector_NC': '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC',
         'BP_SeqRig_SC': '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC'}
LEER = {'BP_TBDirector_NC': ['MountPalette', 'DoInstall', 'TryInstall', 'InstallCtrl', 'MakeTrigR', 'MakeTrigL', 'TrigStep', 'FixHands', 'EventGraph'],
        'BP_TBPalette': ['ArtSense', 'ArtTouch', 'ArtPush', 'ArtColorAct', 'ArtBrushAct', 'ArtUndoAct', 'ArtSliderAct', 'ArtRedoAct', 'BuildArt', 'PickArt', 'PaletteTick', 'Setup', 'EventGraph'],
        'BP_DrawPalette_SC': ['FollowParent', 'AppearGate', 'MirrorCheck', 'SideCheck', 'ArtTick', 'UserConstructionScript', 'EventGraph']}
EXCLUIR = ['RootComponent', 'ActorLabel', 'Tags', 'InstanceComponents', 'BlueprintCreatedComponents', 'Owner', 'Instigator', 'AttachParent',
           'AttachSocketName', 'Children', 'ChildActor', 'ChildActorTemplate', 'actorGuid', 'ActorGuid', 'actorInstanceGuid', 'ActorInstanceGuid', 'contentBundleGuid']
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tarde(): return time.time() - T0[0] > PRESUPUESTO
def buscar_bp(nombre):
    if nombre in RUTAS: return RUTAS[nombre]
    for raiz in ('/SC_Draw', '/Game/SoulCharger'):
        ok, f = T(AS + 'find_assets', {'folder_path': raiz, 'name': nombre})
        for x in (f or []):
            r = rp(x)
            if r.split('/')[-1].split('.')[0] == nombre:
                a = r.split('.')[0]; return a + '.' + a.split('/')[-1]
    return None
def names(sch):
    if isinstance(sch, str):
        try: sch = json.loads(sch)
        except BaseException: return []
    if isinstance(sch, dict):
        if 'properties' in sch and isinstance(sch['properties'], dict): return list(sch['properties'].keys())
        return list(sch.keys())
    if isinstance(sch, list): return [str(x['name']) if isinstance(x, dict) and 'name' in x else str(x) for x in sch]
    return []
def leer_json(nombre, defecto):
    ok, s = T(AS + 'read_file', {'file_path': O + nombre})
    try: return json.loads(s) if ok and s else defecto
    except BaseException: return defecto
def lista_grafos(bp):
    ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': bp}}); return [rp(g).split(':')[-1] for g in (gl or [])]
def grafos():
    bp = buscar_bp(BPN)
    if not bp: return {'err': 'no encuentro ' + BPN}
    todos = lista_grafos(bp)
    txt = [';; ' + bp + '\n;; GRAFOS (' + str(len(todos)) + '): ' + ', '.join(todos)]
    for g in LEER.get(BPN, []):
        if tarde(): txt.append(';; (corte por tiempo antes de ' + g + ')'); break
        if g not in todos: txt.append(';; ===== ' + g + ' (NO EXISTE)'); continue
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + g}})
        txt.append(';; ===== ' + g + '\n' + str(d))
    ok, vs = T(BT + 'list_variables', {'blueprint': {'refPath': bp}}); txt.append(';; VARIABLES: ' + json.dumps(vs)[:6000])
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': bp}})
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    txt.append(';; COMPONENTES: ' + json.dumps([rp(c).split(':')[-1] for c in (cs or [])]))
    full = '\n\n'.join(txt)
    T(AS + 'write_file', {'file_path': O + 'tk18_' + BPN + '.dsl.txt', 'content': full})
    out = {'bp': bp, 'grafos': len(todos), 'bytes': len(full)}
    if BPN == 'BP_TBDirector_NC':
        out['mountpalette_spawn_arg'] = re.findall(r'\(Game\|SpawnActor[^\s]*\s+([^\s\)]+)', full)[:4]
    if BPN == 'BP_TBPalette':
        out['artsense_firma'] = [l for l in full.split('\n') if l.startswith('(fn ArtSense') or l.startswith('(event EventArtSense')][:2]
    return out
def por_tandas(nombre_json, items, hacer):
    acc = leer_json(nombre_json, {}) if DESDE > 0 else {}
    if not isinstance(acc, dict): acc = {}
    i = DESDE
    while i < len(items):
        if tarde(): break
        hacer(items[i], acc); i += 1
    T(AS + 'write_file', {'file_path': O + nombre_json, 'content': json.dumps(acc)})
    return {'hechos': i, 'total': len(items), 'siguiente': (i if i < len(items) else None), 'parcial': acc if i >= len(items) else len(acc)}
def buscar():
    bp = buscar_bp(BPN)
    def hacer(g, acc):
        for t in ('MountPalette', 'SetChildActorClass', 'SpawnActor', 'ArtSense'):
            ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': bp + ':' + g}, 'title': t})
            if ns: acc.setdefault(t, []).append(g + ' x' + str(len(ns)))
    return por_tandas('tk18_' + BPN + '_busca.json', lista_grafos(bp), hacer)
def restore():
    bp = buscar_bp(BPN)
    todos = lista_grafos(bp)
    if DESDE == 0:
        ok, vs = T(BT + 'list_variables', {'blueprint': {'refPath': bp}})
        T(AS + 'write_file', {'file_path': O + 'tk18_restore_' + BPN + '_vars.json', 'content': json.dumps(vs)})
    def hacer(g, acc):
        ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': bp + ':' + g}, 'title': ''})
        acc[g] = len(ns or [])
    r = por_tandas('tk18_restore_' + BPN + '.json', todos, hacer)
    r['vars_en'] = 'out/tk18_restore_' + BPN + '_vars.json'
    if isinstance(r['parcial'], dict): r['nodos_total'] = sum(r['parcial'].values()); r['parcial'] = len(r['parcial'])
    return r
def actores():
    ok, a = T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}); return [rp(x) for x in (a or [])]
def instancia():
    ok, cur = T(SC + 'get_current_level', {})
    if 'V7_Surrounding' not in str(cur): return {'err': 'abrir V7_Surrounding', 'cur': str(cur)}
    acts = actores(); tb = [x for x in acts if 'BP_TBDirector' in x]
    if not tb: return {'err': 'sin TBDirector', 'n': len(acts)}
    old = tb[0]; d = {'actor': {}}
    ok, sch = T(OT + 'list_properties', {'instance': {'refPath': old}})
    ns = [n for n in names(sch) if n not in EXCLUIR]
    for n in ns:
        if tarde(): return {'err': 'corte por tiempo en las propiedades (subir PRESUPUESTO no: pedir lectura en tandas)', 'leidas': len(d['actor'])}
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': old}, 'properties': [n]})
        if ok:
            try: d['actor'][n] = json.loads(v)[n] if isinstance(v, str) else v
            except BaseException: d['actor'][n] = v
    d['_tags'] = T(AC + 'get_tags', {'actor': {'refPath': old}})[1]; d['_label'] = T(AC + 'get_label', {'actor': {'refPath': old}})[1]
    d['_xf'] = T(AC + 'get_actor_transform', {'actor': {'refPath': old}})[1]
    T(AS + 'write_file', {'file_path': O + 'tk18_tbdirector_viejo.json', 'content': json.dumps(d, indent=0)})
    return {'n': len(acts), 'tbdirector': old.split('.')[-1], 'label': d['_label'], 'tags': d['_tags'], 'n_props': len(d['actor'])}
def refs():
    ok, cur = T(SC + 'get_current_level', {})
    if 'V7_Surrounding' not in str(cur): return {'err': 'abrir V7_Surrounding'}
    acts = actores(); tb = [x for x in acts if 'BP_TBDirector' in x]
    corto = tb[0].split('.')[-1] if tb else 'BP_TBDirector_NC_C_0'
    otros = [x for x in acts if x not in tb]
    def hacer(r, acc):
        ok, sch = T(OT + 'list_properties', {'instance': {'refPath': r}})
        ns = [n for n in names(sch) if n not in EXCLUIR]
        if not ns: return
        ok, v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': ns})
        if corto in str(v): acc.setdefault(corto, []).append(r.split('.')[-1])
    return por_tandas('tk18_tbdirector_refs.json', otros, hacer)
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
    if FASE in ('grafos', 'buscar', 'restore'):
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE'}
    r = {'grafos': grafos, 'buscar': buscar, 'restore': restore, 'instancia': instancia, 'refs': refs}.get(FASE, lambda: {'err': 'FASE'})()
    r['fase'] = FASE; r['bpn'] = BPN; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
