# NO USAR desde el crash de las 12:53 (regla 1: un script no arranca PIE ni espera adentro). Reemplazado por src/qa/corto/.
import json
# hall_oculto.py (QA V7, 2026-11-23) - V7-107b, pedido de REV (C13-1): la cascara vieja del Hall sigue OCULTA en estado estable.
# Para execute_tool_script. Arranca el PIE el mismo (con DebugStart ya puesto en la instancia, p. ej. 1 = Hall inicio), espera el
# paso 4 de la hija del Hall y lee, a +0,5 / +3 / +6 / +10 s de mundo:
#   - cada actor con tag V7Off: bHidden del actor (lo que escribe SetActorHiddenInGame) -> tiene que seguir en true;
#   - cada actor con tag hall_arch (lo que BP_HallAmbience_SC vuelve a mostrar): se informa (se espera solo el haz);
#   - el haz (BP_LightShaft_SC): pose, escala de sus componentes y bounds, para el largo; captura del editor a +3 s.
# Despues: StopPIE y DebugStart a -1 (fuera del script). Solo lee (salvo la captura, que escribe un .txt en caps/raw/).
SALIDA = 'hall_oculto_v7'
HALL = 'BP_HallDirectorV7_SC_C_0'
DIRECTOR = 'BP_ObraV7_SC_C_0'
PASO = 4
TIEMPOS = [0.5, 3.0, 6.0, 10.0]
CAPTURA_EN = 3.0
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


def pie(tag):
    return [x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': tag, 'collision_channels': []}) or []) if 'UEDPIE' in x['refPath']]


def _run():
    out = {'salida': SALIDA, 'lecturas': []}
    try:
        T(EA + 'StartPIE', {'options': {'bSimulate': False, 'playMode': 'PlayMode_InViewPort', 'warmupSeconds': 0}})
        hd = dr = None
        for it in range(20000):
            acts = [x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in x['refPath']]
            hd = ([a for a in acts if a.split('.')[-1] == HALL] or [None])[0]
            dr = ([a for a in acts if a.split('.')[-1] == DIRECTOR] or [None])[0]
            if hd and dr:
                break
        def reloj():
            return float(g(gp(dr, ['TourT']), 'TourT', 0) or 0)
        t4 = None
        for it in range(300000):
            if g(gp(hd, ['Step']), 'Step', -1) >= PASO:
                t4 = reloj()
                break
        out['t_paso'] = t4
        off = pie('V7Off')
        arch = pie('hall_arch')
        haz = [a for a in arch if 'LightShaft' in a] or [x['refPath'] for x in (T(ST + 'find_actors', {'name': 'LightShaft', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in x['refPath']]
        out['v7off'] = [a.split('PersistentLevel.')[-1] for a in off]
        out['hall_arch'] = [a.split('PersistentLevel.')[-1] for a in arch]
        cap_hecha = False
        for dt in TIEMPOS:
            for it in range(300000):
                if t4 is None or reloj() - t4 >= dt:
                    break
            lec = {'dt': dt, 'paso': g(gp(hd, ['Step']), 'Step', None), 'visibles_v7off': [], 'hall_arch': {}}
            for a in off:
                h = g(gp(a, ['bHidden']), 'bHidden', None)
                if h is not True:
                    lec['visibles_v7off'].append([a.split('PersistentLevel.')[-1], h])
            for a in arch:
                lec['hall_arch'][a.split('PersistentLevel.')[-1]] = g(gp(a, ['bHidden']), 'bHidden', None)
            out['lecturas'].append(lec)
            if not cap_hecha and dt >= CAPTURA_EN:
                img = T(EA + 'CaptureEditorImage', {})
                try:
                    T(AS + 'write_file', {'file_path': R0 + 'caps/raw/' + SALIDA + '_haz.txt', 'content': img['data']})
                    out['captura'] = R0 + 'caps/raw/' + SALIDA + '_haz.txt'
                except BaseException:
                    LOG.append('captura sin datos')
                cap_hecha = True
        # el haz: pose, bounds y escala de cada componente (el largo se juzga en la captura y en el visor)
        hz = []
        for a in haz[:2]:
            item = {'actor': a.split('PersistentLevel.')[-1], 'xf': js(T(AT + 'get_actor_transform', {'actor': {'refPath': a}})),
                    'bounds': js(T(AT + 'get_actor_bounds', {'actor': {'refPath': a}})), 'comps': []}
            for c in (T(AT + 'get_components', {'actor': {'refPath': a}}) or [])[:12]:
                item['comps'].append([c['refPath'].split('.')[-1], gp(c['refPath'], ['RelativeLocation', 'RelativeRotation', 'RelativeScale3D', 'bVisible', 'bHiddenInGame'])])
            hz.append(item)
        out['haz'] = hz
        out['veredicto'] = ('PASA' if (t4 is not None and off and all(not l['visibles_v7off'] for l in out['lecturas'] if l['dt'] >= 3.0))
                            else ('SIN DATOS' if (t4 is None or not off) else 'FALLA'))
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out, indent=1)})
    return {'veredicto': g(out, 'veredicto', None), 't_paso': g(out, 't_paso', None), 'n_v7off': len(g(out, 'v7off', [])),
            'hall_arch': g(out, 'hall_arch', None), 'visibles': [[l['dt'], l['visibles_v7off'][:5]] for l in out['lecturas']],
            'err': g(out, 'err', None), 'log0': LOG[:3]}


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
