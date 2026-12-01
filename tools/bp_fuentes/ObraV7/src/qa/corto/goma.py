import json, math
# goma.py (QA V7, 2026-11-23 20:25) - prueba del modo goma del lab (TK-42 de MEC) moviendo la PALETA, no el grip.
# Corto: ninguna llamada pasa de ~30 s y ninguna arranca PIE (StartPIE va aparte, en Test_V7Objetos). Return plano (regla 4).
#   MODO 'preparar' : grips delante de la camara (izquierda con pitch 72, la pose de las hojas de TK-40; derecha a su lado), Base0
#                     (mando R) y Base4 (paleta) a sus grips -> el lab los toma; espera que los dos esten armados (Fase 2).
#   MODO 'ir'       : ZONA = 'erase' | 'brush2' | 'color1' | 'fuera'. Lazo cerrado de hasta 5 pasos: lee la perla (Punta del lab) en el
#                     marco de PiezasRaiz del arte (el mismo marco de las zonas de TK-18b, con la escala y el espejo dentro), y traslada
#                     el ACTOR de la paleta (set_actor_transform de mundo, sin girar) hasta que la perla quede a <= 0,3 cm del centro de la
#                     zona. Despues espera ~0,6 s y lee el estado: bModoGoma, BrushAntes, SelectedBrush, SelectedColor, HoverUndo,
#                     OrbR visible. Los clics se cuentan aparte en el log ("LAB CLIC", "LAB GOMA").
# Secuencia: preparar -> ir fuera -> ir erase -> ir fuera -> ir brush2 -> ir fuera -> ir erase -> ir fuera -> ir color1.
#   erase : bModoGoma true, SelectedBrush -1, OrbR visible.
#   brush2: bModoGoma false, OrbR oculto, SelectedBrush = 2.
#   color1 (desde la goma): bModoGoma false, SelectedBrush = BrushAntes (el pincel de antes de la goma, 2).
# Control: 'fuera' tiene que dar todos los Hover en -1/false (el negativo); la perla en el marco se informa en cada paso (si el lazo no
# converge, la prueba no vale y lo dice).
MODO = 'preparar'
ZONA = 'fuera'
ZONAS = {'erase': [0.0, -12.2, 5.4], 'brush2': [3.291, 7.991, 3.35], 'color1': [-2.788, -0.422, 4.25], 'fuera': [0.0, -12.2, 20.0]}
W = '/Game/SoulCharger/ObraV7/Maps/UEDPIE_0_Test_V7Objetos.Test_V7Objetos:PersistentLevel.'
PAWN = W + 'BP_VRPawn_SC_C_0'
LAB = W + 'BP_ObjetosLab_SC_C_0'
ART = W + 'BP_DrawPaletteV7_SC_C_0'
MANDO = W + 'BP_ObjMandoRV7_SC_C_0'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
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


def comp_mundo(c, depth=0):
    """(loc, ejes, escala) de mundo de un componente: la raiz de un actor da su transformada de mundo."""
    d = gp(c, ['RelativeLocation', 'RelativeRotation', 'RelativeScale3D'])
    l, r, s = V(g(d, 'RelativeLocation', {})), RV(g(d, 'RelativeRotation', {})), V(g(d, 'RelativeScale3D', {'x': 1, 'y': 1, 'z': 1}))
    par = js(T(AC + 'get_parent_component', {'component': {'refPath': c}}))
    par = g(par, 'refPath', None) if isinstance(par, dict) else (par or None)
    if not par or depth > 12:
        return l, ejes(r), s
    pl, pR, ps = comp_mundo(par, depth + 1)
    Rc = ejes(r)
    wR = tuple([pR[0][i] * cc[0] + pR[1][i] * cc[1] + pR[2][i] * cc[2] for i in range(3)] for cc in Rc)
    return aplica(pl, pR, ps, l), wR, [ps[0] * s[0], ps[1] * s[1], ps[2] * s[2]]


def xf(r):
    tr = js(T(AC + 'get_actor_transform', {'actor': {'refPath': r}}))
    return tr


def espera(seg):
    import time
    t = time.time()
    while time.time() - t < seg:
        gp(LAB + '.Armado' if False else MANDO + '.Armado', ['Fase'])


def perla_local():
    pw, _, _ = comp_mundo(LAB + '.Punta')
    pl, pR, ps = comp_mundo(ART + '.PiezasRaiz')
    return inversa(pl, pR, ps, pw), pw, (pl, pR, ps)


def estado():
    lab = gp(LAB, ['bModoGoma', 'BrushAntes', 'PalPrevU'])
    art = gp(ART, ['SelectedColor', 'SelectedBrush', 'HoverColor', 'HoverBrush', 'HoverUndo', 'UndoPulse'])
    orb = gp(LAB + '.OrbR', ['bVisible', 'bHiddenInGame', 'RelativeScale3D'])
    cara = gp(LAB + '.OrbRCara', ['bVisible', 'bHiddenInGame', 'RelativeScale3D'])   # orb A de MEC (20:50): cuerpo + cara
    return {'bModoGoma': g(lab, 'bModoGoma', None), 'BrushAntes': g(lab, 'BrushAntes', None), 'PalPrevU': g(lab, 'PalPrevU', None),
            'SelectedBrush': g(art, 'SelectedBrush', None), 'SelectedColor': g(art, 'SelectedColor', None),
            'HoverColor': g(art, 'HoverColor', None), 'HoverBrush': g(art, 'HoverBrush', None), 'HoverUndo': g(art, 'HoverUndo', None),
            'OrbR_visible': bool(g(orb, 'bVisible', False)) and not bool(g(orb, 'bHiddenInGame', True)),
            'OrbRCara_visible': bool(g(cara, 'bVisible', False)) and not bool(g(cara, 'bHiddenInGame', True)),
            'OrbR_escala': g(orb, 'RelativeScale3D', None), 'OrbRCara_escala': g(cara, 'RelativeScale3D', None)}


def _run():
    import time
    out = {'modo': MODO, 'zona': ZONA}
    t0 = time.time()
    try:
        if MODO == 'preparar':
            sp(PAWN + '.MotionControllerLeftGrip', {'RelativeRotation': {'pitch': 72.0, 'yaw': 0.0, 'roll': 0.0}})
            sp(PAWN + '.MotionControllerLeftGrip', {'relativeLocation': '(X=30.000000,Y=-2.000000,Z=-12.000000)'})
            sp(PAWN + '.MotionControllerRightGrip', {'relativeLocation': '(X=36.000000,Y=12.000000,Z=-6.000000)'})
            for base, l in (('Base4', [30.0, -2.0, -10.0]), ('Base0', [36.0, 12.0, -4.0])):
                b = g(gp(LAB, [base]), base, None) or {}
                b = dict(b) if isinstance(b, dict) else {}
                b['location'] = {'x': l[0], 'y': l[1], 'z': l[2]}
                sp(LAB, {base: b})
            while time.time() - t0 < 20:
                fa = g(gp(ART + '.Armado', ['Fase']), 'Fase', None)
                fm = g(gp(MANDO + '.Armado', ['Fase']), 'Fase', None)
                if fa == 2 and fm == 2:
                    break
            out['fases'] = [fa, fm]
            out['lab'] = gp(LAB, ['Est0', 'Est4'])
            out['punta'] = gp(LAB + '.Punta', ['StaticMesh', 'bVisible', 'bHiddenInGame'])
            out['estado'] = estado()
            return out
        if MODO == 'ir':
            obj = ZONAS[ZONA]
            pasos = []
            for k in range(5):
                loc, pw, (pl, pR, ps) = perla_local()
                err = math.sqrt(sum((loc[i] - obj[i]) ** 2 for i in range(3)))
                pasos.append([round(v, 2) for v in loc] + [round(err, 2)])
                if err <= 0.3:
                    break
                tw = aplica(pl, pR, ps, obj)                      # donde esta HOY, en mundo, el centro de la zona
                d = [pw[i] - tw[i] for i in range(3)]             # mover la paleta para que la zona quede en la perla
                tr = xf(ART)
                L0 = V(g(tr, 'location', {}))
                T(AC + 'set_actor_transform', {'actor': {'refPath': ART}, 'xform': {'location': {'x': L0[0] + d[0], 'y': L0[1] + d[1], 'z': L0[2] + d[2]},
                                                                                    'rotation': g(tr, 'rotation', {}), 'scale': g(tr, 'scale', {})},
                                                 'worldspace': True})
                espera(0.25)
            out['lazo'] = pasos
            out['convergio'] = pasos[-1][3] <= 0.3
            espera(0.6)
            loc, _, _ = perla_local()
            out['perla_final'] = [round(v, 2) for v in loc]
            out['estado'] = estado()
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['seg'] = round(time.time() - t0, 1)
    out['log'] = LOG[:6]
    return out


def _plano(r):
    """Regla 4: solo claves de texto y valores simples."""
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
