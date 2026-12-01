import json, math
# medir_caminata.py (QA V7, 2026-11-23) - para execute_tool_script en un PIE que ya corre. Solo LEE.
# Mide la caminata del pawn (velocidad, aceleracion, frenada) y, en el mismo cuadro de muestreo, el velo EFECTIVO
# (los parametros del material del componente Veil del director), para V7-107:
#   - la caminata al portal: tope 1,2 m/s y 0,5 m/s2 en lo visible; la frenada (~1 m/s2 con BrakeTime 1, aceptada por NAR N16)
#     tiene que caer entera bajo el blanco pleno -> se informa en que Amount del velo empieza y termina la frenada;
#   - la ventana A de V7Veil (fase 9, Mode 1, Step >= 28, o bHallDone): el velo no puede salir NEGRO (riesgo T11-a de REV:
#     BlancoV7 en 0 en la instancia). Se lee BlancoV7 en la instancia y el color efectivo del velo.
# Termina por tiempo de mundo (DURACION_S) o cuando el director deja la FASE_FIN. Escribe out/<SALIDA>.json.
SALIDA = 'caminata_v7_portal'
DIRECTOR = 'BP_ObraV7_SC_C_0'
HALL = 'BP_HallDirectorV7_SC_C_0'       # hija del Hall V7 (si no esta, se usa BP_HallDirector_SC_C_0)
VARS_HALL = ['Mode', 'Step', 'bHallDone', 'DoorE', 'DoorW']
VARS_DIR = ['Phase', 'PT', 'T', 'TourT', 'BlancoV7']
DURACION_S = 40.0
FASE_FIN = None                          # p. ej. 9: corta cuando el director sale de la fase 9
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
EA = 'EditorToolset.EditorAppToolset.'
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


def loc(r):
    tr = js(T(AT + 'get_actor_transform', {'actor': {'refPath': r}}))
    l = g(tr, 'location', None) or {}
    return [float(g(l, 'x', 0)), float(g(l, 'y', 0)), float(g(l, 'z', 0))]


def _run():
    out = {'salida': SALIDA, 'muestras': []}
    try:
        if not T(EA + 'IsPIERunning', {}):
            return {'err': 'PIE no esta corriendo'}
        acts = [x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in x['refPath']]
        dr = [a for a in acts if a.split('.')[-1] == DIRECTOR]
        dr = dr[0] if dr else None
        hd = [a for a in acts if a.split('.')[-1] == HALL] or [a for a in acts if a.split('.')[-1] == 'BP_HallDirector_SC_C_0']
        hd = hd[0] if hd else None
        pawn = [a for a in acts if a.split('.')[-1].startswith('BP_VRPawn')]
        pawn = pawn[0] if pawn else None
        pcm = [a for a in acts if a.split('.')[-1].startswith('PlayerCameraManager')]
        pcm = pcm[0] if pcm else None
        veil = None
        for c in T(AT + 'get_components', {'actor': {'refPath': dr}}) or [] if dr else []:
            if c['refPath'].endswith('.Veil'):
                veil = c['refPath']
        mid = None
        if veil:
            om = gp(veil, ['OverrideMaterials'])
            lst = g(om, 'OverrideMaterials', []) or []
            for m in lst:
                rp = g(m, 'refPath', None) if isinstance(m, dict) else m
                if rp:
                    mid = rp
                    break
        out['refs'] = {'director': dr, 'hall': hd, 'pawn': pawn, 'pcm': pcm, 'veil': veil, 'mid': mid}
        if not (dr and pawn):
            out['err'] = 'falta director o pawn'
            T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out)})
            return {'err': out['err'], 'refs': out['refs']}
        t0 = None
        for it in range(100000):
            d = gp(dr, VARS_DIR)
            t = g(d, 'TourT', None)
            if t is None:
                break
            t = float(t)
            if t0 is None:
                t0 = t
            ms = out['muestras']
            if ms and t - ms[-1]['t'] < 0.1:
                continue
            h = gp(hd, VARS_HALL) if hd else {}
            pv = gp(mid, ['VectorParameterValues', 'ScalarParameterValues']) if mid else {}
            ms.append({'t': round(t, 3), 'fase': g(d, 'Phase', None), 'pt': g(d, 'PT', None), 'blanco_v7': g(d, 'BlancoV7', None),
                       'hall': h, 'pawn': loc(pawn), 'vista': loc(pcm) if pcm else None, 'velo': pv})
            if t - t0 >= DURACION_S or (FASE_FIN is not None and g(d, 'Phase', FASE_FIN) != FASE_FIN):
                break
        # velocidades por diferencias (cm -> m)
        ms = out['muestras']
        v = []
        for i in range(1, len(ms)):
            dt = ms[i]['t'] - ms[i - 1]['t']
            if dt <= 0:
                continue
            dd = math.sqrt(sum((ms[i]['pawn'][k] - ms[i - 1]['pawn'][k]) ** 2 for k in range(3))) / 100.0
            v.append([round((ms[i]['t'] + ms[i - 1]['t']) / 2, 3), dd / dt])
        acc = []
        for i in range(1, len(v)):
            dt = v[i][0] - v[i - 1][0]
            if dt > 0:
                acc.append([round((v[i][0] + v[i - 1][0]) / 2, 3), (v[i][1] - v[i - 1][1]) / dt])
        out['v_max_ms'] = round(max([x[1] for x in v] or [0]), 3)
        out['a_max_ms2'] = round(max([x[1] for x in acc] or [0]), 3)
        out['frenada_max_ms2'] = round(-min([x[1] for x in acc] or [0]), 3)
        out['velocidad'] = [[x[0], round(x[1], 3)] for x in v]
        out['aceleracion'] = [[x[0], round(x[1], 3)] for x in acc]
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:30]
    T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out)})
    return {'n': len(out['muestras']), 'v_max': g(out, 'v_max_ms', None), 'a_max': g(out, 'a_max_ms2', None),
            'frenada_max': g(out, 'frenada_max_ms2', None), 'refs': g(out, 'refs', None), 'err': g(out, 'err', None),
            'velo0': out['muestras'][0]['velo'] if out['muestras'] else None, 'log0': LOG[:4]}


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
