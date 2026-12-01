import json, math
# goma_seq.py (QA 20:52) - variante de goma.py: recorre una LISTA de zonas en una llamada y, si MITAD, congela el lab con el orb a
# medio cerrar (customTimeDilation del lab 0,02 al entrar al ERASER y 0,0001 cuando la escala del orb pasa ORB_MITAD).
SEQ = ['brush2', 'fuera']
LAB_DIL = 1.0
MITAD = False
ORB_MITAD = 0.5
ZONAS = {'erase': [0.0, -12.2, 5.4], 'brush2': [3.291, 7.991, 3.35], 'color1': [-2.788, -0.422, 4.25], 'fuera': [0.0, -12.2, 20.0]}
W = '/Game/SoulCharger/ObraV7/Maps/UEDPIE_0_Test_V7Objetos.Test_V7Objetos:PersistentLevel.'
LAB = W + 'BP_ObjetosLab_SC_C_0'
ART = W + 'BP_DrawPaletteV7_SC_C_0'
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
def V(d):
    return [float(g(d, 'x', 0)), float(g(d, 'y', 0)), float(g(d, 'z', 0))] if isinstance(d, dict) else [0.0, 0.0, 0.0]
def RV(d):
    return [float(g(d, 'pitch', 0)), float(g(d, 'yaw', 0)), float(g(d, 'roll', 0))] if isinstance(d, dict) else [0.0, 0.0, 0.0]
def ejes(rot):
    p, y, r = [math.radians(a) for a in rot]
    cp, s_p, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    return ([cp * cy, cp * sy, s_p], [sr * s_p * cy - cr * sy, sr * s_p * sy + cr * cy, -sr * cp], [-(cr * s_p * cy + sr * sy), cy * sr - cr * s_p * sy, cr * cp])
def aplica(loc, R, esc, v):
    w = [v[0] * esc[0], v[1] * esc[1], v[2] * esc[2]]
    return [loc[i] + R[0][i] * w[0] + R[1][i] * w[1] + R[2][i] * w[2] for i in range(3)]
def inversa(loc, R, esc, p):
    d = [p[i] - loc[i] for i in range(3)]
    return [sum(R[k][i] * d[i] for i in range(3)) / (esc[k] or 1.0) for k in range(3)]
def comp_mundo(c, depth=0):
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
def pausa(s):
    import time
    t = time.time()
    while time.time() - t < s:
        pass
def ir(z):
    obj = ZONAS[z]
    err = 99
    for k in range(5):
        pw, _, _ = comp_mundo(LAB + '.Punta')
        pl, pR, ps = comp_mundo(ART + '.PiezasRaiz')
        loc = inversa(pl, pR, ps, pw)
        err = math.sqrt(sum((loc[i] - obj[i]) ** 2 for i in range(3)))
        if err <= 0.3:
            break
        tw = aplica(pl, pR, ps, obj)
        d = [pw[i] - tw[i] for i in range(3)]
        tr = js(T(AC + 'get_actor_transform', {'actor': {'refPath': ART}}))
        L0 = V(g(tr, 'location', {}))
        T(AC + 'set_actor_transform', {'actor': {'refPath': ART}, 'xform': {'location': {'x': L0[0] + d[0], 'y': L0[1] + d[1], 'z': L0[2] + d[2]}, 'rotation': g(tr, 'rotation', {}), 'scale': g(tr, 'scale', {})}, 'worldspace': True})
        pausa(0.25)
    return round(err, 2)
def estado():
    lab = gp(LAB, ['bModoGoma', 'BrushAntes'])
    art = gp(ART, ['SelectedColor', 'SelectedBrush', 'HoverColor', 'HoverBrush', 'HoverUndo'])
    orb = gp(LAB + '.OrbR', ['bVisible', 'bHiddenInGame', 'RelativeScale3D'])
    return [g(lab, 'bModoGoma', None), g(lab, 'BrushAntes', None), g(art, 'SelectedBrush', None), g(art, 'SelectedColor', None),
            g(art, 'HoverUndo', None), g(art, 'HoverBrush', None), g(art, 'HoverColor', None),
            bool(g(orb, 'bVisible', False)) and not bool(g(orb, 'bHiddenInGame', True)), round(float(g(g(orb, 'RelativeScale3D', {}), 'x', 0) or 0), 3)]
def _run():
    import time
    out = {'claves_estado': 'bModoGoma, BrushAntes, SelectedBrush, SelectedColor, HoverUndo, HoverBrush, HoverColor, OrbR visible, OrbR escala'}
    t0 = time.time()
    out['utc_ini'] = time.strftime('%H.%M.%S', time.gmtime(t0))
    try:
        T(OT + 'set_properties', {'instance': {'refPath': LAB}, 'values': json.dumps({'customTimeDilation': LAB_DIL})})
        pasos = []
        for z in SEQ:
            if MITAD and z == 'erase':
                T(OT + 'set_properties', {'instance': {'refPath': LAB}, 'values': json.dumps({'customTimeDilation': 0.02})})
            e = ir(z)
            if MITAD and z == 'erase':
                for n in range(2000):
                    if time.time() - t0 > 25:
                        break
                    s = float(g(g(gp(LAB + '.OrbR', ['RelativeScale3D']), 'RelativeScale3D', {}), 'x', 0) or 0)
                    if s >= ORB_MITAD:
                        break
                T(OT + 'set_properties', {'instance': {'refPath': LAB}, 'values': json.dumps({'customTimeDilation': 0.0001})})
            else:
                pausa(0.7)
            pasos.append([z, e, time.strftime('%H.%M.%S', time.gmtime())] + estado())
        out['pasos'] = pasos
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:6]
    return out
def run():
    r = _run()
    return {str(k): (v if (v is None or isinstance(v, (str, bool, int, float))) else json.dumps(v)[:1500]) for k, v in r.items()}
