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

# ======== job 22b_corr1_partitura (armado por src/corr1/b/make_jobs_corr1.py: no editar a mano)
CFG = {'job': '22b_corr1_partitura', 'out': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/22b_corr1_partitura.json', 'da': '/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6.DA_Partitura_V6', 'da_pkg': '/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6', 'valores': {'Attr_HangSeVa': 1.5, 'Attr_HangSaleA': 0.5, 'Attr_HangSaleTope': 20.0, 'Attr_CodaCola': 2.5}, 'indices': {'Instr_Tope': (1, 20.0)}}
# tpl_partitura.py - cuerpo del job 22b: los tiempos de la tanda en DA_Partitura_V6 (regla 12: un tiempo no va como numero en un
# grafo). Va DESPUES de 21 (las filas nuevas tienen que existir en BP_PartituraV6_SC y estar compiladas) y de 22 (su CDO).
# Escribe solo el DA; un arreglo (Instr_Tope) se lee entero, se cambia el indice y se escribe entero. Relee todo al final.


def run():
    res = {'job': CFG['job']}
    try:
        if pie_on():
            res['err'] = 'PIE corriendo'
            return res
        da = CFG['da']
        names = list(CFG['valores'].keys()) + list(CFG['indices'].keys())
        antes = props(da, names)
        res['antes'] = antes
        res['ok'], res['fallan'] = [], []
        for k, v in CFG['valores'].items():
            (res['ok'] if set_one(da, k, v) else res['fallan']).append(k)
        for k, (i, v) in CFG['indices'].items():
            arr = gk(antes, k)
            if not isinstance(arr, list) or len(arr) <= i:
                res['fallan'].append('%s (lectura: %s)' % (k, str(arr)[:80]))
                continue
            arr = [float(x) for x in arr]
            arr[i] = v
            (res['ok'] if set_one(da, k, arr) else res['fallan']).append(k)
        res['despues'] = props(da, names)
        res['distintas'] = []
        for k, v in CFG['valores'].items():
            try:
                if abs(float(gk(res['despues'], k)) - v) > 1e-4:
                    res['distintas'].append(k)
            except BaseException:
                res['distintas'].append(k)
        for k, (i, v) in CFG['indices'].items():
            try:
                if abs(float(gk(res['despues'], k)[i]) - v) > 1e-4:
                    res['distintas'].append(k)
            except BaseException:
                res['distintas'].append(k)
        res['guardar'] = [CFG['da_pkg']]
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['log'] = LOG[:30]
    write_json(CFG['out'], res)
    return {'job': CFG['job'], 'err': gk(res, 'err'), 'fallan': gk(res, 'fallan'), 'distintas': gk(res, 'distintas')}
