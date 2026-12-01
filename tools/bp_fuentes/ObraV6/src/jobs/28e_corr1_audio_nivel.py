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

# ======== job 28e_corr1_audio_nivel (armado por src/corr1/b/make_jobs_corr1.py: no editar a mano)
CFG = {'nivel': '/Game/SoulCharger/ObraV6/L_SoulCharger_V6', 'delta': 0, 'pasos': [{'do': 'amb_comun', 'que': 'las camas y los efectos en la instancia del director', 'cls': 'BP_ObraV6_SC_C', 'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC.BP_ObraV6_SC', 'file': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/20_corr1_lect_comun.json', 'values': {'AmbNow': -1, 'SfxFaseP': -1, 'AmbFadeIn': 3.0, 'AmbFadeOut': 3.0, 'AmbVol': [0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.6, 0.8], 'SfxVeilClose': {'refPath': '/Game/SoulCharger/ObraV6/Audio/SFX/SFX_V6_VeilClose.SFX_V6_VeilClose'}, 'SfxVeilOpen': {'refPath': '/Game/SoulCharger/ObraV6/Audio/SFX/SFX_V6_VeilOpen.SFX_V6_VeilOpen'}, 'SfxTitleS': {'refPath': '/Game/SoulCharger/ObraV6/Audio/SFX/SFX_V6_Title.SFX_V6_Title'}, 'SfxComet': {'refPath': '/Game/SoulCharger/ObraV6/Audio/SFX/SFX_V6_Comet.SFX_V6_Comet'}, 'SfxArrive': {'refPath': '/Game/SoulCharger/ObraV6/Audio/SFX/SFX_V6_Arrive.SFX_V6_Arrive'}, 'SfxCometVol': 0.4, 'SfxCometOut': 1.0}}], 'guardar_bp': ['/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC'], 'job': '28e_corr1_audio_nivel', 'out': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV6/out/28e_corr1_audio_nivel.json'}
# tpl_nivel.py - cuerpo de los jobs de NIVEL de la tanda (valores de INSTANCIA y actores colocados). CFG['nivel'] = el nivel que
# tiene que estar abierto (canario: si es otro, no toca nada). Cuenta los actores antes y despues y compara con CFG['delta'].
# Pasos (CFG['pasos']):
#   set        cls, values              cada propiedad por separado en el (unico) actor de la clase; relee
#   set_file   cls, file, key, skip     copia las propiedades leidas por el job 20 en otro nivel (BioHub de L_Demo_Heart)
#   place      asset|klass, name, cls, loc, rot, tags   coloca un actor si todavia no hay uno de esa clase / con ese tag
#   melody_tp  tag, from_tag, fwd, dz, aw_cls          TargetPoint frente a v6_start, a la altura de EyePos del mundo - dz
#   merge_gap  cell_cls, lf_cls, add                    MergeGap = radio de la ameba cargada + add (bounds x MainScaleHi x (1+FocusScale))
#   hang_span  aw_cls, guion_cls                        HangLeaveSpan = max(0,6 + 9 PadStagger + PadFlyTime, BodyFrom + BodySinkTime) - 0,6
#   amb_comun  cls, file                                AmbClips del BP_Obra_SC (lectura comun) al CDO y a la instancia del director
import math
import re


def num(x, d=0.0):
    try:
        return float(x)
    except BaseException:
        return d


def vec(x):
    """(x, y, z) de lo que devuelvan las tools: dict con x/X, lista, o '(X=..,Y=..,Z=..)'"""
    if isinstance(x, (list, tuple)) and len(x) >= 3:
        return [num(x[0]), num(x[1]), num(x[2])]
    try:
        ks = {str(k).lower(): x[k] for k in x}
        if 'x' in ks:
            return [num(ks['x']), num(ks['y']), num(ks['z'])]
    except BaseException:
        pass
    m = re.findall(r'[XYZ]=(-?[\d.eE+-]+)', str(x))
    return [num(v) for v in m[:3]] if len(m) >= 3 else None


def sub(x, *names):
    """el primer campo de x cuyo nombre contiene alguno de names (sin mayusculas)"""
    try:
        for k in x:
            for n in names:
                if n in str(k).lower():
                    return x[k]
    except BaseException:
        pass
    return None


def xform_of(ref):
    ok, t = T(AT + 'get_actor_transform', {'actor': {'refPath': ref}})
    t = jl(t)
    loc = vec(sub(t, 'loc', 'trans') or t)
    r = sub(t, 'rot')
    yaw = num(sub(r, 'yaw'), 0.0) if r is not None else 0.0
    return loc, yaw, t


def one(acts, cls, res, step):
    c = of_class(acts, cls)
    if len(c) != 1:
        step['err'] = '%d actores de %s (tiene que haber 1)' % (len(c), cls)
        return None
    return c[0]


def do_set(ref, values, step):
    step['ok'], step['fallan'] = [], []
    for k, v in values.items():
        (step['ok'] if set_one(ref, k, v) else step['fallan']).append(k)
    step['relectura'] = props(ref, list(values.keys()))


def place(p, acts, step):
    if p.get('cls') and of_class(acts, p['cls']):
        step['ya'] = 'ya hay un %s: no se coloca otro' % p['cls']; return
    if p.get('tags') and tagged(p['tags'][0]):
        step['ya'] = 'ya hay un actor con tag %s' % p['tags'][0]; return
    xf = {'location': {'x': p['loc'][0], 'y': p['loc'][1], 'z': p['loc'][2]}, 'rotation': {'pitch': 0.0, 'yaw': p.get('yaw', 0.0), 'roll': 0.0},
          'scale': {'x': 1.0, 'y': 1.0, 'z': 1.0}}
    if p.get('asset'):
        ok, a = T(ST + 'add_to_scene_from_asset', {'asset_path': p['asset'], 'name': p['name'], 'xform': xf})
    else:
        ok, a = T(ST + 'add_to_scene_from_class', {'actor_type': {'refPath': p['klass']}, 'name': p['name'], 'xform': xf})
    if not ok:
        step['err'] = 'no se pudo colocar ' + p['name']; return
    ref = rp(a)
    step['colocado'] = ref
    for t in p.get('tags', []):
        T(AT + 'add_tag', {'actor': {'refPath': ref}, 'tag': t})
    return ref


def run():
    res = {'job': CFG['job'], 'pasos': []}
    try:
        if pie_on():
            res['err'] = 'PIE corriendo: no se toca nada'
            return res
        lv = level_now()
        res['nivel'] = lv
        if lv != CFG['nivel']:
            res['err'] = 'canario: abrir %s (abierto: %s). No se toco nada' % (CFG['nivel'], lv)
            return res
        a0 = actors()
        res['actores_antes'] = len(a0)
        for p in CFG['pasos']:
            step = {'do': p['do'], 'que': p.get('que', '')}
            res['pasos'].append(step)
            acts = actors()
            if p['do'] == 'set':
                ref = one(acts, p['cls'], res, step)
                if ref:
                    do_set(ref, p['values'], step)
            elif p['do'] == 'set_file':
                d = read_json(p['file'])
                vals = gk(gk(gk(d or {}, 'datos', {}), 'actores', {}), p['key'], {}) if d else {}
                # fuera: lo que no se pudo leer, los campos _ del job 20, lo pedido en skip y las referencias a actores del otro nivel
                vals = {k: v for k, v in (vals or {}).items() if not k.startswith('_') and k not in p.get('skip', [])
                        and v != '<no se pudo leer>' and 'PersistentLevel' not in str(v)}
                step['copiadas'] = sorted(vals.keys())
                if not vals:
                    step['err'] = 'sin valores en %s (correr antes el job 20 en %s)' % (p['file'], p.get('desde', '?'))
                else:
                    ref = one(acts, p['cls'], res, step)
                    if ref:
                        do_set(ref, vals, step)
            elif p['do'] == 'place':
                place(p, acts, step)
            elif p['do'] == 'melody_tp':
                st = tagged(p['from_tag'])
                aw = one(acts, p['aw_cls'], res, step)
                if not st or not aw:
                    step['err'] = step.get('err') or 'sin TP %s' % p['from_tag']
                else:
                    loc, yaw, raw = xform_of(st[0])
                    eye = vec(gk(props(aw, ['EyePos']), 'EyePos'))
                    if loc is None:
                        step['err'] = 'no se pudo leer la posicion de %s: %s' % (p['from_tag'], str(raw)[:200])
                    else:
                        z = (eye[2] if eye else loc[2] + 120.0) + p['dz']
                        pt = [loc[0] + p['fwd'] * math.cos(math.radians(yaw)), loc[1] + p['fwd'] * math.sin(math.radians(yaw)), z]
                        step['calculo'] = {'v6_start': loc, 'yaw': yaw, 'EyePos': eye, 'tp': pt}
                        place({'klass': '/Script/Engine.TargetPoint', 'name': p['name'], 'loc': pt, 'yaw': yaw + 180.0, 'tags': [p['tag']]}, acts, step)
            elif p['do'] == 'merge_gap':
                cell, lf = one(acts, p['cell_cls'], res, step), one(acts, p['lf_cls'], res, step)
                if cell and lf:
                    ok, b = T(AT + 'get_actor_bounds', {'actor': {'refPath': cell}})
                    b = jl(b)
                    ext = vec(sub(b, 'ext') if sub(b, 'ext') is not None else (b[1] if isinstance(b, (list, tuple)) and len(b) > 1 else None))
                    pv = props(lf, ['MainScaleHi', 'FocusScale'])
                    hi, fs = num(gk(pv, 'MainScaleHi'), 1.0), num(gk(pv, 'FocusScale'), 0.08)
                    if ext:
                        r1 = max(ext) * hi * (1.0 + fs)
                        mg = round(r1 + p['add'], 1)
                    else:
                        r1, mg = None, p['fallback']
                    step['calculo'] = {'bounds': str(b)[:200], 'extent': ext, 'MainScaleHi': hi, 'FocusScale': fs, 'radio_cargada': r1, 'MergeGap': mg}
                    do_set(lf, {'MergeGap': mg}, step)
            elif p['do'] == 'hang_span':
                aw, gs = one(acts, p['aw_cls'], res, step), one(acts, p['guion_cls'], res, step)
                if aw and gs:
                    pv = props(aw, ['bDismantle', 'PadStagger', 'PadFlyTime', 'BodyFrom', 'BodySinkTime', 'EyePos', 'HangDrop', 'EndHold', 'LoopLen'])
                    ps, pf, bf, bs = [num(gk(pv, k), d) for k, d in (('PadStagger', 0.3), ('PadFlyTime', 2.0), ('BodyFrom', 2.0), ('BodySinkTime', 3.0))]
                    span = round(max(0.6 + 9.0 * ps + pf, bf + bs) - 0.6, 3)
                    step['calculo'] = {'mundo': pv, 'HangLeaveSpan': span}
                    if str(gk(pv, 'bDismantle')).lower() == 'true':
                        step['aviso'] = 'bDismantle true en el mundo: desarmaria el hang dos veces (spec 7.3): ponerlo en false en la instancia'
                    do_set(gs, {'HangLeaveSpan': span}, step)
            elif p['do'] == 'amb_comun':
                d = read_json(p['file']) or {}
                clips = gk(gk(gk(d, 'comun', {}), 'cdo_obra', {}), 'AmbClips')
                ref = one(acts, p['cls'], res, step)
                if ref:
                    vals = dict(p.get('values', {}))
                    if isinstance(clips, list) and len(clips) == 9:
                        vals['AmbClips'] = [c if isinstance(c, dict) else {'refPath': str(c)} for c in clips]
                        step['clips'] = 'los de BP_Obra_SC (lectura del job 20)'
                    else:
                        step['clips'] = 'los de respaldo (Ambient_Clip_1..9 de Core/Audio/AmbientClips): la lectura no trajo 9'
                    do_set(ref, vals, step)
                    cdo = cdo_of(p['bp'])
                    if cdo and 'AmbClips' in vals:
                        step['cdo_AmbClips'] = set_one(cdo, 'AmbClips', vals['AmbClips'])
        a1 = actors()
        res['actores_despues'] = len(a1)
        res['delta'] = len(a1) - len(a0)
        res['delta_esperado'] = CFG['delta']
        if res['delta'] != CFG['delta']:
            res['err'] = 'conteo de actores: %+d (esperado %+d). NO GUARDAR: revisar' % (res['delta'], CFG['delta'])
        res['guardar'] = [CFG['nivel']] + CFG.get('guardar_bp', [])
        res['canario_nivel_igual'] = level_now() == lv
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['log'] = LOG[:60]
    write_json(CFG['out'], res)
    return {'job': CFG['job'], 'err': gk(res, 'err'), 'delta': gk(res, 'delta'),
            'pasos': [(s['do'], s.get('err') or s.get('ya') or ('fallan %s' % s['fallan'] if s.get('fallan') else 'ok')) for s in res['pasos']]}
