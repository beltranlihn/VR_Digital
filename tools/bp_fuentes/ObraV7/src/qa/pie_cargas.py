# NO USAR desde el crash de las 12:53 (regla 1: un script no arranca PIE ni espera adentro). Reemplazado por src/qa/corto/.
import json
# pie_cargas.py (QA V7, V7-204) - valor EFECTIVO de las cargas en las gotas del contenedor grande y del HUD2.
# Antes (fuera del script): DebugStart de la carga (14, 24, 34, 44, 54; 60 = la ultima carga) en la instancia del director; al final -1.
# Arranca el PIE, espera la fase 8 (carga) de la etapa ETAPA y su fin, + ESPERA_S, y lee en cada slot de cada componente de COMPS
# (por defecto 'Ring') de BP_ChargeFx* y BP_SoulHUD3D* el material y sus escalares Charge_* (None = el material no los tiene).
# LEER_FASES: ademas, leer en esas fases del director (+ESPERA_S). Para el final: ETAPA 4, DebugStart 60, LEER_FASES [10, 12].
#   Pedido del director (11-23 12:28): en la V7 el contenedor del final muestra solo Surrounding (FinalLook/NormalLook cambian el
#   material). Se corre igual en la Obra: si la Obra muestra las 5, es un defecto de la V7 (a MEC).
# Pasa si en cada lectura las etapas 0..ETAPA dan ~1 y las siguientes ~0 en todo material que tenga Charge_*.
SALIDA = 'cargas_v7_final'
ETAPA = 4
DIRECTOR = 'BP_ObraV7_SC_C_0'     # en la Obra: 'BP_Obra_SC_C_0'
COMPS = ['Ring']
ESPERA_S = 3.0
LEER_FASES = [10, 12]
NOMBRES = ['Charge_Entering', 'Charge_Recognizing', 'Charge_Loving', 'Charge_Attracting', 'Charge_Surrounding']
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
LOG = []


def g(d, k, df):
    try:
        return d[k] if (d is not None and k in d) else df
    except BaseException:
        return df


def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return None


def js(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except BaseException:
            return {}
    return v if v is not None else {}


def gp(r, props):
    return js(T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props}))


def escalares(mid):
    out = {}
    for p in g(gp(mid, ['ScalarParameterValues']), 'ScalarParameterValues', []) or []:
        info = g(p, 'parameterInfo', None) or g(p, 'ParameterInfo', {}) or {}
        n = g(info, 'name', None) or g(info, 'Name', None)
        if n in NOMBRES:
            out[n] = round(float(g(p, 'parameterValue', g(p, 'ParameterValue', 0)) or 0), 3)
    return out


def leer():
    res = {}
    acts = [x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in x['refPath']]
    for a in acts:
        n = a.split('.')[-1]
        if not (n.startswith('BP_ChargeFx') or n.startswith('BP_SoulHUD3D')):
            continue
        for c in T(AT + 'get_components', {'actor': {'refPath': a}}) or []:
            cn = c['refPath'].split('.')[-1]
            if cn not in COMPS:
                continue
            for i, m in enumerate(g(gp(c['refPath'], ['OverrideMaterials']), 'OverrideMaterials', []) or []):
                rp = g(m, 'refPath', None) if isinstance(m, dict) else m
                if rp:
                    res['%s.%s[%d]' % (n, cn, i)] = {'material': rp.split('/')[-1][-70:], 'cargas': escalares(rp)}
    return res


def _run():
    out = {'salida': SALIDA, 'etapa': ETAPA, 'lecturas': {}}
    try:
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        dr = None
        for i in range(20000):
            dr = ([x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])
                   if 'UEDPIE' in x['refPath'] and x['refPath'].split('.')[-1] == DIRECTOR] or [None])[0]
            if dr:
                break
        vio8 = False; t_fin = None
        for it in range(600000):
            d = gp(dr, ['Phase', 'Stage', 'TourT'])
            F = g(d, 'Phase', -1); K = g(d, 'Stage', -1); t = float(g(d, 'TourT', 0) or 0)
            if F == 8 and K == ETAPA:
                vio8 = True
            if vio8 and t_fin is None and F != 8:
                t_fin = t
            if t_fin is not None and t - t_fin >= ESPERA_S:
                break
        out['fin_carga_tourT'] = t_fin
        out['lecturas']['fin_carga'] = leer()
        for F_ in LEER_FASES:
            tf = None
            for it in range(600000):
                d = gp(dr, ['Phase', 'TourT'])
                t = float(g(d, 'TourT', 0) or 0)
                if g(d, 'Phase', -1) == F_ and tf is None:
                    tf = t
                if tf is not None and t - tf >= ESPERA_S:
                    break
            out['lecturas']['fase_%d' % F_] = leer()
        esperado = {NOMBRES[i]: (1.0 if i <= ETAPA else 0.0) for i in range(5)}
        malos = []
        for momento, lec in out['lecturas'].items():
            for k, v in lec.items():
                if not v['cargas']:
                    continue          # material sin ningun Charge_* (el marco, por ejemplo): no se juzga
                for nm in NOMBRES:
                    # un Charge_* que falta en un MID que tiene otros vale su default del material (0): asi se ve "solo Surrounding"
                    val = g(v['cargas'], nm, 0.0)
                    if abs(val - esperado[nm]) > 0.05:
                        malos.append([momento, k, nm, val, esperado[nm]])
        out['esperado'] = esperado
        out['no_coinciden'] = malos
        con = [k for lec in out['lecturas'].values() for k, v in lec.items() if v['cargas']]
        out['veredicto'] = ('SIN DATOS' if not con else ('PASA' if not malos else 'FALLA'))
    except BaseException as e:
        out['err'] = str(e)[:300]
    T(EA + 'StopPIE', {})
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out)})
    return {'veredicto': g(out, 'veredicto', None), 'lecturas': out['lecturas'], 'no_coinciden': (g(out, 'no_coinciden', None) or [])[:12],
            'fin': g(out, 'fin_carga_tourT', None), 'err': g(out, 'err', None), 'log0': LOG[:3]}


def _plano(r):
    """Regla 4 del director (crash de las 15:57): el return lleva solo claves de texto y valores simples. Lo anidado va como texto
    JSON corto; el detalle completo esta en el .json que escribe el script."""
    if not isinstance(r, dict):
        r = {'resultado': r}
    o = {}
    for k, v in r.items():
        if v is None or isinstance(v, (str, bool, int, float)):
            o[str(k)] = v[:1500] if isinstance(v, str) else v
        else:
            try:
                o[str(k)] = json.dumps(v, ensure_ascii=True)[:1500]
            except BaseException:
                o[str(k)] = str(v)[:1500]
    return o


def run():
    return _plano(_run())
