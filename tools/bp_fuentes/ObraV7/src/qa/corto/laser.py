import json, math
# laser.py (corto, < 15 s) - con el PIE ya en la mecanica de Attracting (fase 6, etapa 3). Cuelga Grip y Aim derechos del TP
# sc4_title, lo pone frente a la camara (30 adelante, 20 a la derecha, 25 abajo) apuntando a una BP_SoundOrb_SC visible
# (MODO 'objetivo') o 60 grados arriba (MODO 'cielo'), y lee BeamHitActor del rig ~5 s. Lee tambien las mallas de los mandos.
MODO = 'objetivo'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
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


def rp(x):
    return x['refPath'] if isinstance(x, dict) else str(x)


def xf(r):
    tr = T(AC + 'get_actor_transform', {'actor': {'refPath': r}}) or {}
    if isinstance(tr, str):
        try:
            tr = json.loads(tr)
        except BaseException:
            tr = {}
    l = g(tr, 'location', None) or {}; o = g(tr, 'rotation', None) or {}
    return [float(g(l, 'x', 0)), float(g(l, 'y', 0)), float(g(l, 'z', 0))], [float(g(o, 'pitch', 0)), float(g(o, 'yaw', 0)), float(g(o, 'roll', 0))]


def _run():
    out = {'modo': MODO}
    try:
        R = {'orbs': [], 'mandos': []}
        for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
            r = rp(x)
            if 'UEDPIE' not in r:
                continue
            n = r.split('.')[-1]
            if n.startswith('BP_SeqRig'):
                R['rig'] = r
            elif n.startswith('BP_VRPawn'):
                R['pawn'] = r
            elif n.startswith('PlayerCameraManager'):
                R['pcm'] = r
            elif n.startswith('BP_SoundOrb'):
                R['orbs'].append(r)
            elif n.startswith('BP_QuestCtrl'):
                R['mandos'].append(r)
            elif n.startswith('BP_ObraV7_SC_C') or n == 'BP_Obra_SC_C_0':
                R['dir'] = r
        for x in T(SC + 'find_actors', {'name': '', 'tag': 'sc4_title', 'collision_channels': []}) or []:
            if 'UEDPIE' in rp(x):
                R['tp'] = rp(x)
        out['rig'] = g(R, 'rig', '').split('.')[-1]
        vis = [o for o in R['orbs'] if g(gp(o, ['bHidden']), 'bHidden', True) is False]
        target = (vis or R['orbs'] or [None])[0]
        out['objetivo'] = target.split('.')[-1] if target else None; out['esferas'] = [len(R['orbs']), len(vis)]
        comps = [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': R['pawn']}}) or [])]
        mano = [c for c in comps if c.split('.')[-1] in ('MotionControllerRightGrip', 'MotionControllerRightAim')]
        out['mano'] = [c.split('.')[-1] for c in mano]
        tproot = rp(T(AC + 'get_root_component', {'actor': {'refPath': R['tp']}}))
        T(OT + 'set_properties', {'instance': {'refPath': tproot}, 'values': json.dumps({'Mobility': 'Movable'})})
        cl, cr = xf(R['pcm'])
        y = math.radians(cr[1]); f = [math.cos(y), math.sin(y)]; ri = [-math.sin(y), math.cos(y)]
        p0 = [cl[0] + 30 * f[0] + 20 * ri[0], cl[1] + 30 * f[1] + 20 * ri[1], cl[2] - 25]
        if MODO == 'objetivo' and target:
            tl, _ = xf(target); dv = [tl[i] - p0[i] for i in range(3)]
            rot = [math.degrees(math.atan2(dv[2], math.hypot(dv[0], dv[1]))), math.degrees(math.atan2(dv[1], dv[0])), 0.0]
        else:
            rot = [60.0, cr[1], 0.0]
        T(AC + 'set_actor_transform', {'actor': {'refPath': R['tp']}, 'xform': {'location': {'x': p0[0], 'y': p0[1], 'z': p0[2]}, 'rotation': {'pitch': rot[0], 'yaw': rot[1], 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
        for c in mano:
            T(AC + 'set_parent_component', {'component': {'refPath': c}, 'parent': {'refPath': tproot}})
        hits = []; t0 = None; last = -9
        for it in range(200000):
            t = g(gp(R['dir'], ['T']), 'T', 0)
            if t0 is None:
                t0 = t
            if t - t0 > 5.0:
                break
            if t - last < 0.1:
                continue
            last = t
            h = g(gp(R['rig'], ['BeamHitActor']), 'BeamHitActor', None)
            hits.append([round(t - t0, 2), (rp(h).split('.')[-1] if h else 'None')])
        out['hits'] = hits[-12:]
        en = [x for x in hits if target and x[1] == target.split('.')[-1]]
        out['en_objetivo'] = [len(en), len(hits)]
        mds = []
        for m in R['mandos']:
            cs = {}
            for c in T(AC + 'get_components', {'actor': {'refPath': m}}) or []:
                cn = rp(c).split('.')[-1]
                if cn in ('Body', 'Trigger'):
                    cs[cn] = str(g(gp(rp(c), ['StaticMesh']), 'StaticMesh', ''))[-40:]
            mds.append([m.split('.')[-1], cs])
        out['mandos'] = mds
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
