import json
# corazon.py (corto; derivado de respira.py) - Recognizing: PASO 'mano' (pecho: GeomHoriz/GeomVDrop del HeartManager a 10/25;
#   'lejos': 60 cm al frente) y PASO 'correr' (lee bHandSeen, bHeartZone, BeatCount ~DUR s). Fase 5-6 de la etapa 1.
# respira.py (corto) - dos llamadas, cada una < 40 s, con el PIE ya arrancado desde afuera (StartPIE) y en la fase 6 de Entering.
#   PASO = 'mano':   cuelga el TP (sc4_title) de la camara y la mano del TP; corrige con GeomHoriz/GeomVDrop a 10 / 45 (o 40 cm
#                    al costado en MODO 'afuera'). Devuelve bx, by, bz (para pegarlos en el paso 'correr').
#   PASO = 'correr': durante DUR s mueve la mano con la guia del pacer (MODO 'respira') o la deja quieta, y devuelve CycleScores,
#                    muestras en zona y el color efectivo del sensor.
PASO = 'mano'
MODO = 'pecho'          # 'pecho' | 'lejos'
NIVEL = 'v7'
BX, BY, BZ = 10.0, 0.0, -25.0
DUR = 30.0
AMP = 1.0
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
DIRN = {'v7': 'BP_ObraV7_SC_C_0', 'obra': 'BP_Obra_SC_C_0'}[NIVEL]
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
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:160]); return None


def gp(r, props):
    v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props})
    try:
        return json.loads(v) if isinstance(v, str) else (v or {})
    except BaseException:
        return {}


def sp(r, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': r}, 'values': json.dumps(vals)})


def rp(x):
    return x['refPath'] if isinstance(x, dict) else str(x)


def rel(tp, x, y, z):
    T(AC + 'set_actor_transform', {'actor': {'refPath': tp}, 'xform': {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': False})


def guia(t):
    p = t % 12.0
    return -1.0 + p / 3.0 if p < 6.0 else 1.0 - (p - 6.0) / 3.0


def refs():
    R = {}
    for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
        r = rp(x)
        if 'UEDPIE' not in r:
            continue
        n = r.split('.')[-1]
        if n == DIRN:
            R['dir'] = r
        for k, pat in (('rig', 'BP_HeartManager_SC_C'), ('pawn', 'BP_VRPawn_SC_C'), ('tool', 'BP_UserTool')):
            if n.startswith(pat.rstrip('_C')) and k not in R:
                R[k] = r
    for x in T(SC + 'find_actors', {'name': '', 'tag': 'sc4_title', 'collision_channels': []}) or []:
        if 'UEDPIE' in rp(x):
            R['tp'] = rp(x)
    return R


def _run():
    out = {'paso': PASO, 'modo': MODO, 'nivel': NIVEL}
    try:
        R = refs(); out['refs'] = {k: v.split('.')[-1] for k, v in R.items()}
        if PASO == 'mano':
            grip = cam = None
            for c in T(AC + 'get_components', {'actor': {'refPath': R['pawn']}}) or []:
                n = rp(c).split('.')[-1]
                if n == 'MotionControllerRightGrip':
                    grip = rp(c)
                if cam is None and 'Camera' in n:
                    cam = rp(c)
            tproot = rp(T(AC + 'get_root_component', {'actor': {'refPath': R['tp']}}))
            sp(tproot, {'Mobility': 'Movable'})
            sp(R['rig'], {'bIgnoreTracking': True})
            T(AC + 'set_parent_component', {'component': {'refPath': tproot}, 'parent': {'refPath': cam}})
            bx, by, bz = BX, BY, BZ
            rel(R['tp'], bx, by, bz)
            T(AC + 'set_parent_component', {'component': {'refPath': grip}, 'parent': {'refPath': tproot}})
            geos = []
            for k in range(3):
                for w in range(8):
                    gp(R['dir'], ['T'])
                geo = gp(R['rig'], ['GeomHoriz', 'GeomVDrop'])
                gh, gv = g(geo, 'GeomHoriz', None), g(geo, 'GeomVDrop', None)
                geos.append([gh, gv])
                if gh is None or gv is None:
                    break
                if not gh and not gv:
                    break
                bx += (10 - gh); bz += (gv - 25.0)
                rel(R['tp'], bx, by, bz)
            if MODO == 'lejos':
                bx += 60.0
                rel(R['tp'], bx, by, bz)
            for w in range(8):
                gp(R['dir'], ['T'])
            out['geos'] = geos
            out['bx_by_bz'] = [round(bx, 2), round(by, 2), round(bz, 2)]
            out['rig'] = gp(R['rig'], ['GeomHoriz', 'GeomVDrop', 'bReady', 'bHandSeen', 'bHeartZone', 'CamRef', 'HandR', 'bIgnoreTracking'])
        else:
            t0 = None; last = -9; s = []
            for it in range(300000):
                d = gp(R['dir'], ['T', 'Phase', 'Stage'])
                t = g(d, 'T', 0)
                if t0 is None:
                    t0 = t
                if t - t0 > DUR:
                    break
                if t - last < 0.2:
                    continue
                last = t
                h = gp(R['rig'], ['bReady', 'bHandSeen', 'bHeartZone', 'GeomHoriz', 'GeomVDrop', 'BeatCount'])
                if len(s) < 200:
                    s.append([round(t - t0, 2), g(d, 'Phase', None), g(h, 'bHandSeen', None), g(h, 'bHeartZone', None),
                              g(h, 'GeomHoriz', None), g(h, 'GeomVDrop', None), g(h, 'BeatCount', None)])
            out['s'] = s[::5]
            out['vio_mano'] = any(x[2] for x in s); out['zona'] = next((x[0] for x in s if x[3]), None)
            # color efectivo del sensor (slot 0 de Body del UserTool)
            for c in T(AC + 'get_components', {'actor': {'refPath': R.get('tool', '')}}) or []:
                if rp(c).endswith('.Body'):
                    mats = g(gp(rp(c), ['OverrideMaterials']), 'OverrideMaterials', []) or []
                    if mats:
                        pv = gp(rp(mats[0]), ['VectorParameterValues', 'Parent'])
                        out['sensor'] = {'mid': rp(mats[0]).split('.')[-1], 'padre': str(g(pv, 'Parent', ''))[-50:],
                                         'vec': [[g(g(p, 'parameterInfo', {}), 'name', '?'), g(p, 'parameterValue', None)] for p in g(pv, 'VectorParameterValues', []) or []]}
                    out['malla'] = str(g(gp(rp(c), ['StaticMesh']), 'StaticMesh', ''))[-40:]
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:6]
    return out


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
