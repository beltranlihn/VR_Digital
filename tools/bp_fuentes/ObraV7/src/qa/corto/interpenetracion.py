import json, math
# interpenetracion.py (QA V7, 11-23, pedido de Beltran por el director) - lista los pares de mallas que se CORTAN en un momento
# del PIE. Corto (< 40 s), con el PIE ya arrancado desde afuera en el momento a revisar (reglas post-crash).
# Sin fisica: MEC saco la colision a las mallas V7. Cada componente de malla (StaticMesh o SkeletalMesh) se modela como una CAJA
# ORIENTADA = caja local del asset de malla (ExtendedBounds) x transform de mundo del componente (cadena de relativos del actor).
# Para cada componente de un OBJETO (los nuevos de la V7: patrones en OBJETOS) se prueba contra todos los demas componentes de malla
# visibles del mundo (excepto los de su mismo actor y los que cuelgan de el) con el teorema del eje separador (SAT, 15 ejes).
# Resultado por par: 'CORTA' (penetracion minima > TOL_CM) o 'roza' (0 < pen <= TOL_CM).
# 🔴 Limite: una malla HUECA (la boveda de Hall2, un valle) es una caja llena para este instrumento: todo lo que esta adentro
#    "la corta". Esas mallas van en HUECAS: para ellas solo se informa si el objeto CRUZA el borde de su caja (sale por un lado),
#    no si toca la pared interior. Para la pared interior hace falta la malla real (trazas) o mirar.
# CONTROL: CONTROL_A y CONTROL_B (nombres exactos de dos actores de malla quietos, p. ej. dos estrellas de creditos) se ponen uno
#    encima del otro (positivo: tiene que salir CORTA) y despues a 3 m (negativo: no tiene que salir). Se restauran.
SALIDA = 'interpenetracion_v7'
OBJETOS = ['BP_AlmaV7', 'BP_SoulHUD3DV7', 'BP_ChargeFxV7', 'BP_UserToolV7', 'BP_QuestCtrl', 'BP_InstrPanel', 'BP_PortalV7',
           'BP_ProtoSoul', 'BP_SeqRigV7', 'BP_DrawPaletteV7', 'BP_Hall2']
HUECAS = ['Boveda', 'Capsula', 'Exterior', 'Cielo', 'Valley', 'Valle', 'Sky', 'Dome', 'Shell']
IGNORAR = ['BP_VRPawn', 'PlayerCameraManager', 'Veil', 'BP_HallFog', 'Ghost', 'BP_BreathAir']   # el velo y la niebla envuelven al ojo
TOL_CM = 1.0
TRAZAS = True           # fase 2 (director 13:50): trazas por Visibility contra lo que TIENE colision (Hall2, portal); 26 direcciones
TRAZA_EXCLUIR = ['BP_Hall2', 'BP_PortalV7']   # conservan su colision: sus rayos nacen adentro de si mismos (se juzgan por cajas)
CONTROL_TRAZA = ''      # nombre exacto de un actor de malla para meterlo a proposito en una pared (control positivo de las trazas)
CONTROL_A = ''          # p. ej. 'StaticMeshActor_28'
CONTROL_B = ''          # p. ej. 'StaticMeshActor_29'
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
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


def js(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except BaseException:
            return {}
    return v if v is not None else {}


def gp(r, props):
    return js(T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': props}))


def rp(x):
    return x['refPath'] if isinstance(x, dict) else str(x)


def V(d):
    return [float(g(d, 'x', 0)), float(g(d, 'y', 0)), float(g(d, 'z', 0))] if isinstance(d, dict) else [0.0, 0.0, 0.0]


def ejes(rot):
    p, y, r = [math.radians(a) for a in rot]
    cp, sp, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    return ([cp * cy, cp * sy, sp], [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp],
            [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp])


def xf(r):
    tr = js(T(AC + 'get_actor_transform', {'actor': {'refPath': r}}))
    o = g(tr, 'rotation', None) or {}
    return V(g(tr, 'location', None) or {}), [float(g(o, 'pitch', 0)), float(g(o, 'yaw', 0)), float(g(o, 'roll', 0))], V(g(tr, 'scale', {'x': 1, 'y': 1, 'z': 1}) or {'x': 1, 'y': 1, 'z': 1})


CAJAS_MALLA = {}
ESCENA = ['SceneComponent', 'MeshComponent', 'Arrow', 'Billboard', 'Audio', 'Camera', 'Light', 'SphereComponent', 'BoxComponent',
          'CapsuleComponent', 'TextRender', 'Widget', 'Niagara', 'Particle', 'ChildActor', 'Spline', 'Decal', 'MotionController']
TAMANOS = [('SM_Sensor4', [5.8, 4.65, 2.2]), ('SM_Mando2', [3.35, 5.35, 4.1]), ('SM_PaletteTerr4', [17.55, 15.6, 2.75]),
           ('SM_HUD2', [12.8, 3.4, 1.55]), ('SM_Contenedor', [3.415, 3.415, 1.61], [0.0, 0.0, -1.125]), ('SM_Panel', [66.3, 8.3, 37.5]),
           ('SM_Portal', [112.5, 13.4, 112.1]), ('SM_AlmaLab', [50.0, 50.0, 50.0]), ('Sphere', [50.0, 50.0, 50.0]),
           ('Cube', [50.0, 50.0, 50.0]), ('SM_Star', [15.0, 15.0, 15.0])]   # medidas de ParaImportar/*/LEEME.md; contenedor medido por MEC en el import (11-23 14:35):
#   6,83 x 6,83 x 3,22 cm, z de -2,73 a 0,48 (origen de la caja en z -1,125). El grande: Ring x6,25, pitch -90, actor x1,9 = Ø 81 x 38;
#   en reposo su Pivot esta en 0,001 (no se ve): la escala de la cadena ya lo toma. El chico del HUD (Ø 3 cm) va en la cuna derecha
#   del HUD por diseno: que las trazas lo vean al costado del HUD no es un defecto.


def caja_malla(mesh):
    """(origen local, semiextension local) del asset de malla, o None."""
    if mesh in CAJAS_MALLA:
        return CAJAS_MALLA[mesh]
    res = None
    if res is None:
        # 11-23 14:10: el MCP NO lee ExtendedBounds/Bounds de un StaticMesh ("could not be read"); get_actor_bounds de un BP da un
        # cubo fijo de 256 cm (gotcha 222). Se usan las medidas de los LEEME de cada paquete (semiextension local, origen 0).
        for t in TAMANOS:
            if t[0] in mesh:
                res = (t[2] if len(t) > 2 else [0.0, 0.0, 0.0], t[1])   # (origen local, semiextension local)
                break
    CAJAS_MALLA[mesh] = res
    return res


def componentes(actor):
    """[(nombre, mundo_centro, ejes_mundo(3), semiext(3), hueca, visible)] de cada componente de malla visible."""
    al, ar, asc = xf(actor)
    comps = [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': actor}}) or [])]
    rel = {}
    for c in comps:
        # una propiedad que no existe en la clase da error y el error se agrega a la salida del script: se pregunta la clase antes
        cls = str(T(OT + 'get_class', {'instance': {'refPath': c}}) or '')
        if not any(k in cls for k in ESCENA):
            continue
        props = ['RelativeLocation', 'RelativeRotation', 'RelativeScale3D', 'bAbsoluteLocation', 'bAbsoluteRotation', 'bVisible', 'bHiddenInGame']
        if 'StaticMeshComponent' in cls:
            props.append('StaticMesh')
        elif 'SkeletalMeshComponent' in cls or 'PoseableMeshComponent' in cls:
            props.append('SkeletalMeshAsset')
        d = gp(c, props)
        if not isinstance(g(d, 'RelativeLocation', None), dict):
            continue
        par = js(T(AC + 'get_parent_component', {'component': {'refPath': c}}))
        par = g(par, 'refPath', None) if isinstance(par, dict) else (par or None)
        rr = g(d, 'RelativeRotation', {}) or {}
        mesh = None
        for k in ('StaticMesh', 'SkeletalMeshAsset'):
            m = g(d, k, None)
            if m:
                mesh = rp(m) if isinstance(m, dict) else str(m)
                break
        rel[c] = {'l': V(g(d, 'RelativeLocation', {})), 'r': [float(g(rr, 'pitch', 0)), float(g(rr, 'yaw', 0)), float(g(rr, 'roll', 0))],
                  's': V(g(d, 'RelativeScale3D', {'x': 1, 'y': 1, 'z': 1})), 'absl': bool(g(d, 'bAbsoluteLocation', False)),
                  'absr': bool(g(d, 'bAbsoluteRotation', False)), 'par': par, 'mesh': mesh,
                  'vis': bool(g(d, 'bVisible', True)) and not bool(g(d, 'bHiddenInGame', False))}
    mundo = {}

    def w(c, depth):
        if c in mundo:
            return mundo[c]
        x = rel[c]
        if x['par'] is None:
            mundo[c] = (al, ejes(ar), asc)        # la raiz: la pose y la escala del actor
            return mundo[c]
        if x['par'] not in rel or depth > 12:
            pl, pR, ps = al, ejes(ar), asc
        else:
            pl, pR, ps = w(x['par'], depth + 1)
        Rc = ejes(x['r'])
        v = [x['l'][0] * ps[0], x['l'][1] * ps[1], x['l'][2] * ps[2]]
        wl = x['l'] if x['absl'] else [pl[i] + pR[0][i] * v[0] + pR[1][i] * v[1] + pR[2][i] * v[2] for i in range(3)]
        wR = Rc if x['absr'] else tuple([pR[0][i] * cc[0] + pR[1][i] * cc[1] + pR[2][i] * cc[2] for i in range(3)] for cc in Rc)
        mundo[c] = (wl, wR, [ps[0] * x['s'][0], ps[1] * x['s'][1], ps[2] * x['s'][2]])
        return mundo[c]
    out = []
    for c, x in rel.items():
        if not x['mesh'] or not x['vis']:
            continue
        cb = caja_malla(x['mesh'])
        if not cb:
            # un StaticMeshActor si da bounds reales (min/max de mundo): caja alineada a los ejes
            if actor.split('.')[-1].startswith('StaticMeshActor'):
                b = js(T(AC + 'get_actor_bounds', {'actor': {'refPath': actor}}))
                mn, mx = g(b, 'min', None), g(b, 'max', None)
                if isinstance(mn, dict) and isinstance(mx, dict):
                    mn, mx = V(mn), V(mx)
                    out.append((c.split('PersistentLevel.')[-1], [(mn[i] + mx[i]) / 2 for i in range(3)], ([1, 0, 0], [0, 1, 0], [0, 0, 1]),
                                [(mx[i] - mn[i]) / 2 for i in range(3)], False, x['mesh'].split('.')[-1][:40]))
            continue
        wl, wR, ws = w(c, 0)
        o, e = cb
        ctr = [wl[i] + wR[0][i] * o[0] * ws[0] + wR[1][i] * o[1] * ws[1] + wR[2][i] * o[2] * ws[2] for i in range(3)]
        semi = [abs(e[0] * ws[0]), abs(e[1] * ws[1]), abs(e[2] * ws[2])]
        nom = c.split('PersistentLevel.')[-1]
        out.append((nom, ctr, wR, semi, any(h in nom or h in x['mesh'] for h in HUECAS), x['mesh'].split('.')[-1][:40]))
    return out


def penetracion(A, B):
    """SAT entre dos cajas orientadas: penetracion minima (cm) > 0 si se cortan, <= 0 si estan separadas."""
    ca, Ra, ea = A[1], A[2], A[3]
    cb, Rb, eb = B[1], B[2], B[3]
    d = [cb[i] - ca[i] for i in range(3)]
    axes = list(Ra) + list(Rb)
    for i in range(3):
        for j in range(3):
            u, v = Ra[i], Rb[j]
            c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
            n = math.sqrt(sum(x * x for x in c))
            if n > 1e-6:
                axes.append([x / n for x in c])
    pen = 1e9
    for ax in axes:
        ra = sum(ea[k] * abs(sum(Ra[k][i] * ax[i] for i in range(3))) for k in range(3))
        rb = sum(eb[k] * abs(sum(Rb[k][i] * ax[i] for i in range(3))) for k in range(3))
        dist = abs(sum(d[i] * ax[i] for i in range(3)))
        pen = min(pen, ra + rb - dist)
    return pen


def cruza_borde(A, H):
    """objeto A contra caja hueca H: True si alguna esquina de A esta adentro y otra afuera de H (sale por el borde)."""
    dentro = fuera = False
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                p = [A[1][i] + A[2][0][i] * sx * A[3][0] + A[2][1][i] * sy * A[3][1] + A[2][2][i] * sz * A[3][2] for i in range(3)]
                q = [p[i] - H[1][i] for i in range(3)]
                ins = all(abs(sum(q[i] * H[2][k][i] for i in range(3))) <= H[3][k] for k in range(3))
                dentro = dentro or ins; fuera = fuera or (not ins)
    return dentro and fuera


DIRS = []
for _x in (-1, 0, 1):
    for _y in (-1, 0, 1):
        for _z in (-1, 0, 1):
            if (_x, _y, _z) != (0, 0, 0):
                _n = math.sqrt(_x * _x + _y * _y + _z * _z)
                DIRS.append([_x / _n, _y / _n, _z / _n])


def traza(a, b):
    """distancia al primer impacto de a hacia b por SceneTools.trace_world (None = no pego)."""
    v = T(SC + 'trace_world', {'start': {'x': a[0], 'y': a[1], 'z': a[2]}, 'end': {'x': b[0], 'y': b[1], 'z': b[2]}})
    v = js(v) if isinstance(v, str) else v
    if isinstance(v, dict):
        v = g(v, 'distance', g(v, 'Distance', None))
    try:
        return float(v) if v is not None and float(v) >= 0 else None
    except BaseException:
        return None


def soporte(C, d):
    # semiextension de la caja orientada C en la direccion d (el radio real del objeto en esa direccion)
    return sum(C[3][k] * abs(sum(C[2][k][i] * d[i] for i in range(3))) for k in range(3))


def trazas_de(C):
    """[(dir, radio, distancia)] de las 26 direcciones que pegan antes del radio: una superficie con colision corta la caja.
    Las de distancia < 0,5 cm se descartan (el rayo nace adentro de una colision: no dice nada)."""
    malas = []; pegan = 0
    for d in DIRS:
        r = soporte(C, d)
        if r < 0.5:
            continue
        dist = traza(C[1], [C[1][i] + d[i] * (r + 5.0) for i in range(3)])
        if dist is not None:
            pegan += 1
            if 0.5 < dist < r - TOL_CM:
                malas.append([[round(x, 2) for x in d], round(r, 1), round(dist, 1)])
    return malas, pegan


def _run():
    out = {'salida': SALIDA, 'pares': [], 'control': None}
    try:
        acts = [rp(x) for x in (T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in rp(x)]
        acts = [a for a in acts if not any(i in a.split('.')[-1] for i in IGNORAR) and not g(gp(a, ['bHidden']), 'bHidden', False)]
        # control positivo / negativo con dos actores de malla quietos (se restauran)
        ctl = None
        if CONTROL_A and CONTROL_B:
            ca = [a for a in acts if a.split('.')[-1] == CONTROL_A]; cb = [a for a in acts if a.split('.')[-1] == CONTROL_B]
            if ca and cb:
                la, ra, _ = xf(ca[0]); lb, rb, _ = xf(cb[0])
                def mover(a, l, r):
                    T(OT + 'set_properties', {'instance': {'refPath': rp(T(AC + 'get_root_component', {'actor': {'refPath': a}}))}, 'values': json.dumps({'Mobility': 'Movable'})})
                    T(AC + 'set_actor_transform', {'actor': {'refPath': a}, 'xform': {'location': {'x': l[0], 'y': l[1], 'z': l[2]}, 'rotation': {'pitch': r[0], 'yaw': r[1], 'roll': r[2]}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                mover(cb[0], la, rb)
                pa = componentes(ca[0]); pb = componentes(cb[0])
                pos = max([penetracion(x, y) for x in pa for y in pb] or [-1e9])
                mover(cb[0], [la[0] + 300, la[1], la[2]], rb)
                pb = componentes(cb[0])
                neg = max([penetracion(x, y) for x in pa for y in pb] or [-1e9])
                mover(cb[0], lb, rb)
                ctl = {'positivo_pen_cm': round(pos, 1), 'negativo_pen_cm': round(neg, 1), 'valido': pos > TOL_CM and neg <= 0,
                       'cajas_a': len(pa), 'cajas_b': len(pb)}
            else:
                ctl = {'valido': False, 'motivo': 'no estan los actores de control'}
        out['control'] = ctl
        objs = {}; resto = {}
        for a in acts:
            n = a.split('.')[-1]
            # solo los objetos y las mallas sueltas (StaticMeshActor, con bounds reales): el resto no tiene medida legible por MCP
            # y leerlo entero pasa de los 40 s de las reglas post-crash. Las paredes con colision las cubren las trazas.
            if not (any(n.startswith(p) for p in OBJETOS) or n.startswith('StaticMeshActor')):
                continue
            cs = componentes(a)
            if not cs:
                continue
            if any(n.startswith(p) for p in OBJETOS):
                objs[n] = cs
            resto[n] = cs
        out['n'] = {'objetos': len(objs), 'actores_con_malla': len(resto), 'mallas_sin_caja': len([m for m, v in CAJAS_MALLA.items() if v is None])}
        vistos = set()
        for on, ocs in objs.items():
            for rn, rcs in resto.items():
                if rn == on or (rn, on) in vistos:
                    continue
                vistos.add((on, rn))
                for A in ocs:
                    for B in rcs:
                        if A[4] and B[4]:
                            continue
                        if B[4] or A[4]:
                            o_, h_ = (A, B) if B[4] else (B, A)
                            if cruza_borde(o_, h_):
                                out['pares'].append(['CRUZA EL BORDE (malla hueca)', o_[0], h_[0], o_[5], h_[5]])
                            continue
                        p = penetracion(A, B)
                        if p > 0:
                            out['pares'].append(['CORTA' if p > TOL_CM else 'roza', A[0], B[0], round(p, 1), A[5], B[5]])
        if TRAZAS:
            # calibracion: algo sin colision tiene que dar null (gotcha 354); se usa un rayo de 1 cm hacia arriba desde el ojo
            pcm = [a for a in acts if a.split('.')[-1].startswith('PlayerCameraManager')]
            out['trazas'] = {'objetos': {}, 'control': None}
            for on, ocs in objs.items():
                if any(on.startswith(x) for x in TRAZA_EXCLUIR):
                    continue
                for A in ocs:
                    if A[4]:
                        continue
                    malas, pegan = trazas_de(A)
                    if malas:
                        out['trazas']['objetos'][A[0]] = {'direcciones_que_cortan': malas[:6], 'n': len(malas)}
                        out['pares'].append(['CORTA (traza)', A[0], 'superficie con colision', round(max(m[1] - m[2] for m in malas), 1), A[5], ''])
            # control: el actor de CONTROL_TRAZA se pone con el centro a medio radio de la primera pared que encuentra un rayo
            # horizontal desde el ojo; tiene que salir CORTA (traza). Despues a 3 radios: no tiene que salir. Se restaura.
            if CONTROL_TRAZA:
                ct = [a for a in acts if a.split('.')[-1] == CONTROL_TRAZA]
                cam = [x for x in (T(SC + 'find_actors', {'name': 'PlayerCameraManager', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in rp(x)]
                if ct and cam:
                    cl, cr, _ = xf(rp(cam[0]))
                    y = math.radians(cr[1]); fwd = [math.cos(y), math.sin(y), 0.0]
                    dpared = traza(cl, [cl[i] + fwd[i] * 3000 for i in range(3)])
                    l0, r0, _ = xf(ct[0])
                    T(OT + 'set_properties', {'instance': {'refPath': rp(T(AC + 'get_root_component', {'actor': {'refPath': ct[0]}}))}, 'values': json.dumps({'Mobility': 'Movable'})})
                    def poner(dist_centro):
                        p_ = [cl[i] + fwd[i] * dist_centro for i in range(3)]
                        T(AC + 'set_actor_transform', {'actor': {'refPath': ct[0]}, 'xform': {'location': {'x': p_[0], 'y': p_[1], 'z': p_[2]}, 'rotation': {'pitch': 0, 'yaw': cr[1], 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                    res = {'pared_cm': dpared}
                    if dpared:
                        C0 = componentes(ct[0])
                        rad = soporte(C0[0], fwd) if C0 else 0
                        poner(dpared - rad * 0.5)
                        Cp = componentes(ct[0]); pos = trazas_de(Cp[0])[0] if Cp else []
                        poner(dpared - rad * 3.0)
                        Cn = componentes(ct[0]); neg = trazas_de(Cn[0])[0] if Cn else []
                        res.update({'radio_cm': round(rad, 1), 'positivo_dirs': len(pos), 'negativo_dirs': len(neg), 'valido': len(pos) > 0 and len(neg) == 0})
                    T(AC + 'set_actor_transform', {'actor': {'refPath': ct[0]}, 'xform': {'location': {'x': l0[0], 'y': l0[1], 'z': l0[2]}, 'rotation': {'pitch': r0[0], 'yaw': r0[1], 'roll': r0[2]}, 'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})
                    out['trazas']['control'] = res
                else:
                    out['trazas']['control'] = {'valido': False, 'motivo': 'falta el actor de control o la camara'}
            # lo que no tiene colision: el instrumento de trazas no lo ve (queda solo por cajas)
            sin = []
            for rn, rcs in resto.items():
                if rn in objs:
                    continue
                for B in rcs:
                    if B[4] and traza(B[1], [B[1][0], B[1][1], B[1][2] + B[3][2] * 2 + 50]) is None and traza(B[1], [B[1][0], B[1][1], B[1][2] - B[3][2] * 2 - 50]) is None:
                        sin.append(B[0])
            out['trazas']['huecas_sin_colision_sin_cubrir'] = sin[:30]
        out['pares'].sort(key=lambda x: -(x[3] if isinstance(x[3], (int, float)) else 1e6))
        out['sin_caja'] = [m.split('.')[-1] for m, v in CAJAS_MALLA.items() if v is None][:20]
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:8]
    T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out)})
    return {'control': out['control'], 'control_trazas': g(g(out, 'trazas', {}), 'control', None),
            'huecas_sin_cubrir': g(g(out, 'trazas', {}), 'huecas_sin_colision_sin_cubrir', None), 'n': g(out, 'n', None), 'pares': out['pares'][:25], 'sin_caja': g(out, 'sin_caja', None), 'err': g(out, 'err', None), 'log0': LOG[:3]}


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
