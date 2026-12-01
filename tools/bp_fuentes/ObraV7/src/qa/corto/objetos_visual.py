import json, math
# objetos_visual.py (QA V7, 2026-11-23 17:55) - VERIFICACION VISUAL del lab de objetos (Test_V7Objetos) antes de llamar a Beltran.
# Pedido del director: el lab fallo dos veces en el visor con los logs de PIE en OK. Ahora se MIRA la vista de juego.
# Corto: ninguna llamada arranca PIE ni pasa de ~30 s. StartPIE va aparte. La captura NO la hace Unreal: la hace Windows
# (tools/obra_v7/grab_ventana.py, PrintWindow de la ventana del editor con el PIE en el viewport), con el mundo del PIE CONGELADO
# (TimeDilation 0,0001) en el instante pedido. Asi la captura y el estado leido son el mismo cuadro, sin sincronizar relojes.
#   MODO 'preparar' : grips de las dos manos delante de la camara (la izquierda para la paleta, la derecha para el mando), mirando
#                     hacia adelante; los devuelve en mundo. TimeDilation 1.
#   MODO 'tomar'    : OBJ 'paleta' | 'mando'. TimeDilation LENTO (0,05), lleva Base<ranura> del lab a su grip (el toque) y corre
#                     hasta T_OBJ; ahi CONGELA. Devuelve Fase, U, el tiempo del armado y lo visible del objeto.
#   MODO 'hasta'    : sigue (LENTO) hasta T_OBJ y congela. T_OBJ <= ArmarDur se mide con U, que ya esta en SEGUNDOS del armado (correccion de ANI 11-23; antes congelaba en t*2/3). Despues del armado,
#                     con el reloj del GameState desde el primer cuadro en Fase 2.
#   MODO 'punta'    : con el mando R armado en la mano: la punta del lab (componente Punta) y todo lo visible a menos de 5 cm de
#                     donde va la PERLA del mando v2 (piezas.json: 28 mm delante de la nariz). Pasa si la punta es la perla
#                     (SM_Mando2Perla_SC), visible, a <= 1 cm de su lugar, y no hay ningun SM_Tip (el punto del control viejo) visible.
#   MODO 'normal'   : TimeDilation 1.
# Controles: positivo = en 'preparar' el grip releido esta donde se puso (si el PIE lo pisa, no hay prueba); la perla esperada
# se calcula tambien del lado L para ver que el signo de Y no decide el veredicto; 'punta' informa SM_Tip si existe (negativo).
MODO = 'preparar'
OBJ = 'paleta'
T_OBJ = 0.3
LENTO = 0.05
CONGELA = 0.0001
RANURA = {'paleta': 4, 'mando': 0}
GRIP = {'paleta': 'MotionControllerLeftGrip', 'mando': 'MotionControllerRightGrip'}
# donde se ponen los grips, en el marco de la camara (cm): adelante, derecha, arriba
POS = {'paleta': [38.0, -10.0, -14.0], 'mando': [32.0, 9.0, -10.0]}
ROT_EXTRA = {'paleta': [-35.0, 0.0, 0.0], 'mando': [-10.0, 0.0, 0.0]}   # pitch, yaw, roll sumados a la orientacion de la camara
CLASES = {'paleta': ['BP_ObjPaletaV7', 'BP_DrawPaletteV7', 'BP_TBPaletteV7'], 'mando': ['BP_ObjMandoRV7']}
PERLA_LOCAL = [0.77, 5.996, 1.065]   # TK-40: ejes del import FBX (x = X_b, y = -Y_b): la nariz es +Y de la malla; el signo de x se prueba en los dos
NIVEL = 'Test_V7Objetos'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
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
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:160]); return None


def js(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except BaseException:
            return {}
    return v if v is not None else {}


def gp(r, props):
    return js(T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props}))


def sp(r, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': r}, 'values': json.dumps(vals)})


def rp(x):
    return x['refPath'] if isinstance(x, dict) else str(x)


def V(d):
    return [float(g(d, 'x', 0)), float(g(d, 'y', 0)), float(g(d, 'z', 0))] if isinstance(d, dict) else [0.0, 0.0, 0.0]


def RV(d):
    return [float(g(d, 'pitch', 0)), float(g(d, 'yaw', 0)), float(g(d, 'roll', 0))] if isinstance(d, dict) else [0.0, 0.0, 0.0]


def ejes(rot):
    p, y, r = [math.radians(a) for a in rot]
    cp, s_p, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    return ([cp * cy, cp * sy, s_p], [sr * s_p * cy - cr * sy, sr * s_p * sy + cr * cy, -sr * cp],
            [-(cr * s_p * cy + sr * sy), cy * sr - cr * s_p * sy, cr * cp])


def aplica(loc, R, esc, v):
    w = [v[0] * esc[0], v[1] * esc[1], v[2] * esc[2]]
    return [loc[i] + R[0][i] * w[0] + R[1][i] * w[1] + R[2][i] * w[2] for i in range(3)]


def inversa(loc, R, esc, p):
    d = [p[i] - loc[i] for i in range(3)]
    return [sum(R[k][i] * d[i] for i in range(3)) / (esc[k] or 1.0) for k in range(3)]


def a_rot(R):
    X, Y, Z = R
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, X[2]))))
    yaw = math.degrees(math.atan2(X[1], X[0]))
    roll = math.degrees(math.atan2(-Y[2], Z[2]))
    return [pitch, yaw, roll]


def comp_mundo(c, depth=0):
    """(loc, R, esc) de mundo de un componente, subiendo por los padres (aunque sean de otro actor)."""
    d = gp(c, ['RelativeLocation', 'RelativeRotation', 'RelativeScale3D'])
    l, r, s = V(g(d, 'RelativeLocation', {})), RV(g(d, 'RelativeRotation', {})), V(g(d, 'RelativeScale3D', {'x': 1, 'y': 1, 'z': 1}))
    par = js(T(AC + 'get_parent_component', {'component': {'refPath': c}}))
    par = g(par, 'refPath', None) if isinstance(par, dict) else (par or None)
    if not par or depth > 10:
        return l, ejes(r), s            # la raiz: su relativa es la de mundo
    pl, pR, ps = comp_mundo(par, depth + 1)
    Rc = ejes(r)
    wR = tuple([pR[0][i] * cc[0] + pR[1][i] * cc[1] + pR[2][i] * cc[2] for i in range(3)] for cc in Rc)
    return aplica(pl, pR, ps, l), wR, [ps[0] * s[0], ps[1] * s[1], ps[2] * s[2]]


def xf(r):
    tr = js(T(AC + 'get_actor_transform', {'actor': {'refPath': r}}))
    return V(g(tr, 'location', None) or {}), RV(g(tr, 'rotation', None) or {}), V(g(tr, 'scale', {'x': 1, 'y': 1, 'z': 1}) or {'x': 1, 'y': 1, 'z': 1})


def mundo():
    R = {'todos': []}
    for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
        r = rp(x)
        if 'UEDPIE' not in r:
            continue
        n = r.split('.')[-1]
        R['todos'].append(r)
        for k, pre in (('pawn', 'BP_VRPawn_SC'), ('lab', 'BP_ObjetosLab_SC'), ('pcm', 'PlayerCameraManager'), ('ws', 'WorldSettings'),
                       ('gs', 'GameState'), ('gs', 'BP_XRGameState'), ('gs', 'GameStateBase')):
            if n.startswith(pre) and k not in R:
                R[k] = r
    if 'ws' not in R and R['todos']:
        R['ws'] = R['todos'][0].split('PersistentLevel.')[0] + 'PersistentLevel.WorldSettings'
    return R


# 18:00: TimeDilation del WorldSettings NO se escribe por MCP ("could not be set"); se usa customTimeDilation del ACTOR del
# objeto (su Armado y su SK tickean con ese dt). El resto del mundo sigue a velocidad normal.
DIL = []


def dilata(R, v):
    res = None
    for a in DIL:
        sp(a, {'customTimeDilation': v})
        res = g(gp(a, ['customTimeDilation']), 'customTimeDilation', None)
    return res


def objeto(R, obj):
    """(actor, componente Armado) del objeto pedido: el primer actor de sus clases que tenga un BPC_ArmadoV7_SC."""
    for pre in CLASES[obj]:
        for a in R['todos']:
            if not a.split('.')[-1].startswith(pre):
                continue
            for c in [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': a}}) or [])]:
                if 'ArmadoV7' in str(T(OT + 'get_class', {'instance': {'refPath': c}}) or ''):
                    return a, c
    return None, None


def estado(arm):
    d = gp(arm, ['Fase', 'U', 'ArmarDur', 'bArmado'])
    return g(d, 'Fase', None), float(g(d, 'U', 0) or 0), float(g(d, 'ArmarDur', 1.5) or 1.5)


def reloj(R):
    if 'gs' not in R:
        return None
    d = gp(R['gs'], ['ReplicatedWorldTimeSecondsDouble', 'ReplicatedWorldTimeSeconds'])
    v = g(d, 'ReplicatedWorldTimeSecondsDouble', None)
    if v is None:
        v = g(d, 'ReplicatedWorldTimeSeconds', None)
    return float(v) if v is not None else None


def visibles(actor):
    res = []
    for c in [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': actor}}) or [])]:
        cls = str(T(OT + 'get_class', {'instance': {'refPath': c}}) or '')
        if 'MeshComponent' not in cls:
            continue
        pr = ['bVisible', 'bHiddenInGame'] + (['StaticMesh'] if 'StaticMesh' in cls else ['SkeletalMeshAsset'])
        d = gp(c, pr)
        m = g(d, 'StaticMesh', None) or g(d, 'SkeletalMeshAsset', None)
        res.append([c.split('.')[-1], (rp(m).split('.')[-1] if m else None),
                    bool(g(d, 'bVisible', True)) and not bool(g(d, 'bHiddenInGame', False))])
    return res


def ahora():
    try:
        import time
        return time.time()
    except BaseException:
        return None


def hasta(R, arm, t_obj, t2=None):
    """Corre a LENTO hasta t_obj (s del armado) y congela. Devuelve la lectura del cuadro congelado."""
    dilata(R, LENTO)
    t0 = ahora()
    n = 0
    for n in range(4000):
        if t0 is not None and ahora() - t0 > 28:
            LOG.append('hasta: corte por tiempo (28 s) sin llegar a %s' % t_obj)
            break
        fase, u, dur = estado(arm)
        if t_obj <= dur:
            if fase in (1, 2) and u >= t_obj:   # U ya esta en SEGUNDOS del armado (ANI, 11-23): antes u*dur congelaba en t*2/3
                break
        else:
            if fase == 2:
                break
    dl = dilata(R, CONGELA)
    fase, u, dur = estado(arm)
    return {'fase': fase, 'U': round(u, 4), 't_armado': round(u, 3) if fase == 1 else ('>=%.2f' % dur if fase == 2 else None),
            'pedido': t_obj, 'lecturas': n, 'dilatacion': dl, 't2': t2}


def _run():
    out = {'modo': MODO, 'obj': OBJ}
    try:
        R = mundo()
        if 'pawn' not in R or 'lab' not in R or 'pcm' not in R:
            out['err'] = 'falta pawn/lab/camara en el PIE (nivel %s?)' % NIVEL
            return out
        if MODO in ('normal', 'preparar'):
            for o in ('paleta', 'mando'):
                a_, _ = objeto(R, o)
                if a_:
                    DIL.append(a_)
            out['dilatacion'] = dilata(R, 1.0)
        if MODO == 'normal':
            return out
        if MODO == 'preparar':
            cl, cr, _ = xf(R['pcm'])
            CR = ejes([0.0, cr[1], 0.0])                # la camara sin cabeceo: adelante horizontal
            for obj in ('paleta', 'mando'):
                gc = R['pawn'] + '.' + GRIP[obj]
                par = js(T(AC + 'get_parent_component', {'component': {'refPath': gc}}))
                par = g(par, 'refPath', None) if isinstance(par, dict) else par
                if par:
                    pl, pR, ps = comp_mundo(par)
                else:
                    al_, ar_, as_ = xf(R['pawn'])
                    pl, pR, ps = al_, ejes(ar_), as_
                q = POS[obj]
                pw = [cl[i] + CR[0][i] * q[0] + CR[1][i] * q[1] + CR[2][i] * q[2] for i in range(3)]
                rel = inversa(pl, pR, ps, pw)
                prr = a_rot(pR)
                rr = [ROT_EXTRA[obj][0], cr[1] - prr[1] + ROT_EXTRA[obj][1], ROT_EXTRA[obj][2]]
                sp(gc, {'relativeLocation': '(X=%f,Y=%f,Z=%f)' % tuple(rel), 'relativeRotation': '(Pitch=%f,Yaw=%f,Roll=%f)' % tuple(rr)})
                wl, _, _ = comp_mundo(gc)
                out['grip_' + obj] = {'pedido': [round(v, 1) for v in pw], 'releido': [round(v, 1) for v in wl],
                                      'error_cm': round(math.sqrt(sum((wl[i] - pw[i]) ** 2 for i in range(3))), 2),
                                      'padre_rot': [round(v, 1) for v in prr]}
            out['camara'] = [round(v, 1) for v in cl]
            out['control_grips'] = all(out['grip_' + o]['error_cm'] < 1.0 for o in ('paleta', 'mando'))
            return out
        act, arm = objeto(R, OBJ)
        if act:
            DIL.append(act)
        out['objeto'] = act.split('.')[-1] if act else None
        if not arm:
            out['err'] = 'sin objeto armable de %s' % CLASES[OBJ]
            return out
        if MODO == 'tomar':
            dilata(R, LENTO)
            gw, _, _ = comp_mundo(R['pawn'] + '.' + GRIP[OBJ])
            ll, lr, ls = xf(R['lab'])
            loc = inversa(ll, ejes(lr), ls, gw)       # Base<k> en el marco del lab (si el lab esta en el origen, es el de mundo)
            k = RANURA[OBJ]
            bk = g(gp(R['lab'], ['Base%d' % k]), 'Base%d' % k, None) or {}
            bk = dict(bk) if isinstance(bk, dict) else {}
            bk['location'] = {'x': loc[0], 'y': loc[1], 'z': loc[2]}
            bk.setdefault('rotation', {'pitch': 0, 'yaw': 0, 'roll': 0})
            bk.setdefault('scale', {'x': 1, 'y': 1, 'z': 1})
            sp(R['lab'], {'Base%d' % k: bk})
            out['base'] = [round(v, 1) for v in loc]
            out['lectura'] = hasta(R, arm, T_OBJ)
        elif MODO == 'hasta':
            out['lectura'] = hasta(R, arm, T_OBJ)
        elif MODO == 'punta':
            ml, mr, ms = xf(act)
            M = ejes(mr)
            esperadas = {s: aplica(ml, M, ms, [s * PERLA_LOCAL[0], PERLA_LOCAL[1], PERLA_LOCAL[2]]) for s in (1, -1)}
            pc = R['lab'] + '.Punta'
            dp = gp(pc, ['StaticMesh', 'bVisible', 'bHiddenInGame'])
            pm = g(dp, 'StaticMesh', None)
            pw, _, pesc = comp_mundo(pc)
            dist = {('x+' if s > 0 else 'x-'): round(math.sqrt(sum((pw[i] - e[i]) ** 2 for i in range(3))), 2) for s, e in esperadas.items()}
            out['punta'] = {'malla': rp(pm).split('.')[-1] if pm else None,
                            'visible': bool(g(dp, 'bVisible', True)) and not bool(g(dp, 'bHiddenInGame', False)),
                            'mundo': [round(v, 2) for v in pw], 'escala': [round(v, 3) for v in pesc], 'dist_a_perla_cm': dist,
                            'en_marco_del_mando': [round(v, 2) for v in inversa(ml, M, ms, pw)]}
            cerca, tips = [], []
            for a in R['todos']:
                al, _, _ = xf(a)
                if math.sqrt(sum((al[i] - ml[i]) ** 2 for i in range(3))) > 120:
                    continue
                for c in [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': a}}) or [])]:
                    cls = str(T(OT + 'get_class', {'instance': {'refPath': c}}) or '')
                    if 'StaticMeshComponent' not in cls:
                        continue
                    d = gp(c, ['StaticMesh', 'bVisible', 'bHiddenInGame'])
                    m = g(d, 'StaticMesh', None)
                    mn = rp(m).split('.')[-1] if m else ''
                    vis = bool(g(d, 'bVisible', True)) and not bool(g(d, 'bHiddenInGame', False)) and g(gp(a, ['bHidden']), 'bHidden', False) is not True
                    if not vis:
                        continue
                    cw, _, _ = comp_mundo(c)
                    dd = min(math.sqrt(sum((cw[i] - e[i]) ** 2 for i in range(3))) for e in esperadas.values())
                    if 'SM_Tip' in mn or mn == 'Tip':
                        tips.append([a.split('.')[-1], c.split('.')[-1], mn, round(dd, 1)])
                    if dd <= 5.0:
                        cerca.append([a.split('.')[-1], c.split('.')[-1], mn, round(dd, 2)])
            out['visibles_cerca_de_la_perla'] = cerca
            out['sm_tip_visibles'] = tips
            pt = out['punta']
            out['veredicto_punta'] = 'PASA' if (pt['malla'] and 'Perla' in pt['malla'] and pt['visible'] and min(dist.values()) <= 1.0
                                                and not tips) else 'FALLA'
        fase, u, dur = estado(arm)
        out['visibles'] = visibles(act)
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:6]
    return out


def _plano(r):
    """Regla 4: el return lleva solo claves de texto y valores simples."""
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
