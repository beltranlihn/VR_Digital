# tk_gatillo.py (MEC, 2026-11-23; v2 15:55 = VIA B de REV) · el gatillo del mando no se anima en el visor. NO termina con result=run().
# Causa: QCtrlHand (BP_SeqRig_SC) y ToolTrigger (BP_UserTool_SC) leen SOLO IA_Hand_IndexCurl; con IMC_Weapon (prioridad 1000) activo el
# curl no llega (trampa de IC). Target = 0 siempre; en PIE giraba solo por bDemo.
# VIA B (REV 15:5x; la A se descarto: en el visor OpenXR solo da input a los contextos de DefaultInput.ini, gotcha 426, y el MCP no
# escribe Mappings): la HIJA sobrescribe la funcion como EVENTO (la llama el padre sobre self, fuera del Construction Script: PoC TK-01)
# -> V7<Fn>: COPIA del grafo vivo del padre con UN solo cambio: cada lectura de IA_Hand_IndexCurl_<L|R> pasa a
#    max(IA_Shoot_<L|R> ? 1 : 0, Clamp(IA_Hand_IndexCurl_<L|R>)). Un solo escritor (el mismo de hoy); no toca ningun contexto.
#   - Las llamadas a funciones propias van con KEYWORDS (gotchas 179/459: el read las imprime posicionales).
#   - Verificacion: los tipos de nodo del padre (sin los del curl) estan todos en la hija; nodos nuevos = solo Max/select/IA_Shoot/Clamp/curl;
#     compila con 0 errores. Si no, NO guarda.
# FASE 'sondear'   (Test_QuestCtrl, lectura): grafo vivo de la funcion del padre, ids escribibles de IA_Shoot/IndexCurl en la hija.
# FASE 'override'  (Test_QuestCtrl): HIJA/PADRE/FN (una por llamada): SeqRigV7 + QCtrlHand · UserToolV7 + ToolTrigger · (Harp si aplica).
# FASE 'leer_harp' (Test_QuestCtrl, lectura): de que accion toma BP_Harp_SC (y BP_HarpV7_SC si existe) la pose del gatillo.
import json, re, time
FASE = 'sondear'
CASO = 'seqrig'          # 'seqrig' | 'usertool' | 'harp'
CASOS = {'seqrig': ('/Game/SoulCharger/ObraV7/Blueprints/BP_SeqRigV7_SC.BP_SeqRigV7_SC', '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC', 'QCtrlHand'),
         'usertool': ('/Game/SoulCharger/ObraV7/Blueprints/BP_UserToolV7_SC.BP_UserToolV7_SC', '/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC', 'ToolTrigger'),
         'harp': ('/Game/SoulCharger/ObraV7/Blueprints/BP_HarpV7_SC.BP_HarpV7_SC', '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC.BP_Harp_SC', '')}
HARP_FN = ''             # sale de 'leer_harp' si el hang lee el curl
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
NUEVOS = ('Max(Float)', 'IA_Shoot', 'Clamp(Float)', 'IndexCurl', 'Select')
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
def infos(gref):
    ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': gref}, 'title': ''})
    ok, inf = T(BT + 'get_node_infos', {'nodes': ns or []}); return inf if isinstance(inf, list) else []
# ---- DSL: argumentos balanceados de una llamada
def args_de(s, i):
    # s[i] apunta justo despues del nombre del nodo; devuelve (lista de argumentos como texto, indice del ')' que cierra)
    out = []; depth = 0; cur = ''; j = i; inq = False
    while j < len(s):
        ch = s[j]
        if ch == '"' and (j == 0 or s[j - 1] != '\\'): inq = not inq
        if not inq and ch == '(':
            depth += 1
        if not inq and ch == ')':
            if depth == 0:
                if cur.strip(): out.append(cur.strip())
                return out, j
            depth -= 1
        if not inq and depth == 0 and ch in ' \n':
            if cur.strip(): out.append(cur.strip())
            cur = ''
        else:
            cur += ch
        j += 1
    return out, j
def firma_fn(bp, fn):
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': bp + ':' + fn}})
    m = re.match(r'\s*\(fn\s+\S+\s+\(([^)]*)\)', str(d))
    return m.group(1).split() if m else None
def a_keywords(texto, bp):
    # (CallFunction|X a b) -> (CallFunction|X :p1 a :p2 b), con los parametros reales de X en el padre
    res = ''; i = 0; cache = {}
    for m in re.finditer(r'\(CallFunction\|(\w+)', texto):
        if m.start() < i: continue
        fn = m.group(1); a, fin = args_de(texto, m.end())
        if fn not in cache: cache[fn] = firma_fn(bp, fn)
        ps = cache[fn]
        if a and not any(x.startswith(':') for x in a) and ps is not None:
            if len(a) == len(ps) + 1: a = a[1:]          # el read a veces pone self primero
            if len(a) != len(ps): raise Exception('CallFunction|' + fn + ': ' + str(len(a)) + ' args vs ' + str(len(ps)) + ' params')
            nuevo = '(CallFunction|' + fn + ' ' + ' '.join(':' + p + ' ' + x for p, x in zip(ps, a)) + ')'
            res += texto[i:m.start()] + nuevo; i = fin + 1
    return res + texto[i:]
def ids_input(gref):
    r = {}
    for f in ('IA_Shoot_Right', 'IA_Shoot_Left', 'IA_Hand_IndexCurl_Right', 'IA_Hand_IndexCurl_Left'):
        ok, c = T(BT + 'find_node_types', {'graph': {'refPath': gref}, 'type_id_filter': f, 'context_pins': []})
        ids = [tid(x) for x in (c if isinstance(c, list) else []) if tid(x).startswith('Input|EnhancedActionValues|')]
        r[f] = ids[0] if ids else None
    return r
def transformar(texto, fn, nuevo, ids):
    t = texto.replace('(fn ' + fn + ' ', '(fn ' + nuevo + ' ', 1)
    n = 0
    for lado in ('Right', 'Left'):
        pat = re.compile(r'\(Input\|EnhancedActionValues\|(?:Get)?IA_Hand_IndexCurl_' + lado + r'\)')
        rep = ('(Math|Float|Max(Float) (select (' + ids['IA_Shoot_' + lado] + ') 1.0 0.0) (Math|Float|Clamp(Float) (' + ids['IA_Hand_IndexCurl_' + lado] + ')))')
        t, k = pat.subn(lambda _m: rep, t); n += k
    return t, n
def sondear():
    hija, padre, fn = CASOS[CASO]; fn = fn or HARP_FN
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': padre + ':' + fn}})
    ok, ex = T(AS + 'exists', {'path': hija.split('.')[0]})
    ids = ids_input((hija if ex else padre) + ':EventGraph')
    return {'caso': CASO, 'fn': fn, 'grafo_padre': str(d)[:1500], 'curl_en_el_grafo': len(re.findall('IndexCurl', str(d))), 'ids': ids, 'hija_existe': ex}
def override():
    hija, padre, fn = CASOS[CASO]; fn = fn or HARP_FN
    if not fn: return {'err': 'sin funcion (harp: correr leer_harp)'}
    out = {'caso': CASO, 'fn': fn}
    ok, ex = T(AS + 'exists', {'path': hija.split('.')[0]})
    if not ex: return {'err': 'no existe la hija ' + hija}
    ids = ids_input(hija + ':EventGraph'); out['ids'] = ids
    if not all(ids.values()): out['err'] = 'faltan ids de input'; return out
    ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': padre + ':' + fn}})
    nuevo = 'V7' + fn
    code, n = transformar(a_keywords(str(d), padre), fn, nuevo, ids)
    out['curl_cambiados'] = n
    if n == 0: out['err'] = 'el grafo no lee IA_Hand_IndexCurl: nada que cambiar'; return out
    params = firma_fn(padre, fn) or []
    inf_p = infos(padre + ':' + fn)
    entry = [i for i in inf_p if i['type_id'].endswith('|' + fn) and not i['input_pins']]
    tipos = {}
    for p in (entry[0]['output_pins'] if entry else []):
        t = p['type_id'].lower()
        tipos[p['name']] = 'bool' if 'bool' in t else 'int' if 'int' in t and 'point' not in t else 'float'
    B = {'refPath': hija}
    ok, gl = T(BT + 'list_graphs', {'blueprint': B})
    if (':' + nuevo + '"') not in json.dumps(gl):
        T(BT + 'add_function_graph', {'blueprint': B, 'graph_name': nuevo})
        for p in params: T(BT + 'add_function_param', {'graph': {'refPath': hija + ':' + nuevo}, 'param_name': p, 'param_type': tipos.get(p, 'float'), 'input_param': True})
        T(BT + 'compile_blueprint', {'blueprint': B})
    ok, dd = T(BT + 'read_graph_dsl', {'graph': {'refPath': hija + ':' + nuevo}})
    if str(dd).count('(') <= 3:
        out['write'] = T(BT + 'write_graph_dsl', {'graph': {'refPath': hija + ':' + nuevo}, 'code': code})[0]
        if not out['write']: out['code'] = code[:800]; return out
    T(BT + 'compile_blueprint', {'blueprint': B})
    ok, eg = T(BT + 'read_graph_dsl', {'graph': {'refPath': hija + ':EventGraph'}})
    if ('Event' + fn) not in str(eg): T(BT + 'add_event', {'blueprint': B, 'event_name': fn})
    inf = infos(hija + ':EventGraph')
    if any(i['type_id'] in ('|' + nuevo, 'CallFunction|' + nuevo) for i in inf): out['wire'] = 'ya'
    else:
        ev = [i for i in inf if i['type_id'] == 'AddEvent|Event' + fn]
        if not ev: return dict(out, err='no aparece Event' + fn)
        ev = ev[0]
        ok, cn = T(BT + 'create_node', {'graph': {'refPath': hija + ':EventGraph'}, 'type_id': 'CallFunction|' + nuevo, 'pos': {'x': ev['position']['x'] + 400, 'y': ev['position']['y']}})
        ok, ci = T(BT + 'get_node_infos', {'nodes': [cn]}); ci = ci[0]
        w = [T(BT + 'connect_pins', {'output_pin': [q for q in ev['output_pins'] if q['type_id'] == 'Exec'][0]['pin_id'], 'input_pin': [q for q in ci['input_pins'] if q['type_id'] == 'Exec'][0]['pin_id']})[0]]
        for p in params:
            so = [q for q in ev['output_pins'] if q['name'] == p]; ti = [q for q in ci['input_pins'] if q['name'] == p]
            w.append(T(BT + 'connect_pins', {'output_pin': so[0]['pin_id'], 'input_pin': ti[0]['pin_id']})[0] if so and ti else 'sin pin ' + p)
        out['wire'] = w
    n0 = len(LOG); T(BT + 'compile_blueprint', {'blueprint': B}); out['compile_0'] = len(LOG) == n0
    tp = [i['type_id'].replace('|' + fn, '|FN') for i in inf_p]; th = [i['type_id'].replace('|' + nuevo, '|FN') for i in infos(hija + ':' + nuevo)]
    faltan = [t for t in tp if t not in th and not any(k in t for k in NUEVOS)]
    sobran = [t for t in th if t not in tp and not any(k in t for k in NUEVOS)]
    out['verif'] = {'nodos_padre': len(tp), 'nodos_hija': len(th), 'faltan_del_padre': faltan[:6], 'nuevos_no_esperados': sobran[:6]}
    cableado = out['wire'] == 'ya' or (isinstance(out['wire'], list) and all(x is True for x in out['wire']))
    if out['compile_0'] and cableado and not faltan and not sobran:
        out['saved'] = T(AS + 'save_assets', {'asset_paths': [hija.split('.')[0]]})[0]
    else: out['no_guardado'] = 'verificacion, cableado o compilado'
    return out
def leer_harp():
    out = {}
    for bp in (CASOS['harp'][1], CASOS['harp'][0]):
        ok, ex = T(AS + 'exists', {'path': bp.split('.')[0]})
        if not ex: out[bp.split('.')[-1]] = 'no existe'; continue
        ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': bp}})
        h = {}
        for g in (gl if isinstance(gl, list) else []):
            if time.time() - T0[0] > 40: h['_corte'] = True; break
            for t in ('IndexCurl', 'IA_Shoot', 'SetTarget', 'SetTrigger', 'ApplyTrigger'):
                ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': rp(g)}, 'title': t})
                if ns: h.setdefault(rp(g).split(':')[-1], []).append(t + ' x' + str(len(ns)))
        out[bp.split('.')[-1]] = h
        out[bp.split('.')[-1] + '_curl_en'] = [g for g, v in h.items() if g != '_corte' and any('IndexCurl' in x for x in v)]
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
    if not neutro(): return {'err': 'no neutro o PIE'}
    r = {'sondear': sondear, 'override': override, 'leer_harp': leer_harp}.get(FASE, lambda: {'err': 'FASE'})()
    r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:8]
    return r
  except BaseException as ex:
    return {'fatal': str(ex)[:300], 'log': LOG[:5]}
