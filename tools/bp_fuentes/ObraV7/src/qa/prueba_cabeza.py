import json, math
# prueba_cabeza.py (QA V7, 2026-11-23) - PRUEBA DE CABEZA en un PIE que YA esta corriendo, en el momento que se quiere probar.
# Para execute_tool_script (ProgrammaticToolset). NO arranca ni para PIE. Despues de correrla: StopPIE (la camara queda colgada
# del rig y la sesion no sirve para seguir midiendo).
#
# Que hace (metodo de la V6, pie_attr_coda.py, hecho general y con controles):
#  1. Rig: un actor del mundo PIE (por tag RIG_TAG; por defecto un TargetPoint de una etapa que NO es la actual), puesto en
#     Movable. Se lo cuelga un instante de la camara para leer la pose de la camara (relativo 0 = la pose de la camara), se
#     descuelga y se cuelga la CAMARA de el (relativo 0). Desde ahi, mover el rig = mover la cabeza. No se tocan
#     propiedades del pawn (gotcha V6: set_properties sobre componentes del pawn en PIE deja la camara en TRASH).
#  2. Fotos del mundo: de cada actor del PIE, pose (loc, rot) y origen de sus bounds (los bounds delatan un COMPONENTE que se
#     mueve, p. ej. un velo pegado a la camara dentro de un actor quieto). B0 base, B1 base otra vez (el mundo se mueve solo:
#     eso es la deriva), una foto por pose de cabeza, B2 base al final.
#  3. Cada elemento se mide por separado contra las poses de GIRO (solo yaw) y las de TRASLACION. Elemento = un actor (pose +
#     origen de bounds) o, para los actores de COMPONENTES_DE, cada componente de escena (pose de mundo armada con la cadena de
#     relativos; ahi viven el velo y el titulo del director). "Sigue" = cambia mas que TOL + 2 x su deriva.
#  4. Reglas (decision del director sobre D19, 11-23): solo el HUD (PERMITIDOS) sigue la cabeza; el velo (SOLO_TRASLACION)
#     puede seguir la POSICION del ojo pero no el giro; todo lo demas (titulo, Alma, particulas, protoameba, objetos) ni una
#     ni otra. Veredicto FALLA si alguien rompe su regla. INSTRUMENTO INVALIDO si la camara no se movio, si el HUD (cuando
#     existe) no sale siguiendo, o si CONTROL_PEGAR (colgado de la camara a proposito) no sale siguiendo. Aviso aparte: si el
#     velo no sale siguiendo la traslacion (en la Obra lo hace: o cambio o el instrumento no ve sus componentes).
#  Validacion sin editor: src/qa/mock_cabeza.py (python mock_cabeza.py prueba_cabeza.py) (titulo pegado, velo en el ojo, velo que gira, actor que se mueve solo).
# Salida: VR_Test/Saved/ClaudeScripts/ObraV7/out/<SALIDA>.json  (+ capturas base64 en ../caps/raw/ si CAPTURAS)

# ---------------- configuracion de la corrida (editar antes de cada uso) ----------------
SALIDA = 'cabeza_prueba'
RIG_TAG = 'sc4_title'          # tag de un actor que nadie lee durante la prueba (un TP de OTRA etapa); se restaura al final
POSES = [  # (adelante cm, derecha cm, arriba cm, yaw grados) en el marco de la camara
    (0, 0, 0, 40), (0, 0, 0, -40), (0, 20, 0, 0), (0, -20, 0, 0), (20, 0, 0, 0), (0, 0, 20, 0)]
ESPERA_S = 0.6                 # segundos de mundo despues de cada pose antes de la foto
TOL_CM = 1.0
TOL_DEG = 0.5
PERMITIDOS = ['BP_VRPawn', 'PlayerCameraManager', 'BP_SoulHUD', 'BP_HUDRingSoul', 'BP_HUDSister', 'BP_HUDPill', 'BP_HUD2', 'BP_HUDArt', 'BP_FaceAnchor', 'RingSoul_GEN_VARIABLE']
SOLO_TRASLACION = ['.Veil', 'BP_HallFog']    # componentes que pueden seguir la POSICION del ojo pero no su giro (velo de la Obra, D19)
COMPONENTES_DE = ['BP_Obra', 'BP_Alma', 'BP_ProtoSoul', 'BP_HallDirector', 'BP_Credits', 'BP_ChargeFx', 'BP_StageRunner', 'BP_HallRunner']
SOLO_POSICION = ['BP_Alma', 'BP_AlmaV7', 'BP_AlmaLab', 'BP_AlmaAura']   # A3 (director 11-23): Alma puede ORIENTAR la cara al usuario; se juzga solo su posicion
CONOCIDOS_OBRA = ['BP_BreathAir_SC']            # p. ej. ['BP_ChargeFx_SC'] en las fases 10-11 (FinalRing de la Obra): se informan aparte, no fallan
CONTROL_PEGAR = ''             # nombre EXACTO de un actor del PIE para colgarlo de la camara a proposito (control positivo)
RELOJ = ('BP_Obra_SC_C_0', 'TourT')   # (nombre EXACTO del actor, variable float; V7: BP_ObraV7_SC_C_0) para medir el tiempo de mundo; si no esta, GameState
CAPTURAS = False
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/'
# -----------------------------------------------------------------------------------------

OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AT = 'editor_toolset.toolsets.actor.ActorTools.'
EA = 'EditorToolset.EditorAppToolset.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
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


def V(d):
    return [float(g(d, 'x', 0)), float(g(d, 'y', 0)), float(g(d, 'z', 0))] if isinstance(d, dict) else [0.0, 0.0, 0.0]


def vecs(o, acc):
    # todos los dicts {x,y,z} de una respuesta, en orden (los bounds vienen como origen + extension)
    if isinstance(o, dict):
        if 'x' in o and 'y' in o and 'z' in o:
            acc.append(V(o))
        else:
            for k in o:
                vecs(o[k], acc)
    elif isinstance(o, list):
        for x in o:
            vecs(x, acc)
    return acc


def xf(r):
    tr = js(T(AT + 'get_actor_transform', {'actor': {'refPath': r}}))
    rot = g(tr, 'rotation', None) or {}
    return V(g(tr, 'location', None) or {}), [float(g(rot, 'pitch', 0)), float(g(rot, 'yaw', 0)), float(g(rot, 'roll', 0))]


def bounds_o(r):
    b = vecs(js(T(AT + 'get_actor_bounds', {'actor': {'refPath': r}})), [])
    return b[0] if b else None


def setxf(r, loc, rot):
    T(AT + 'set_actor_transform', {'actor': {'refPath': r}, 'xform': {
        'location': {'x': loc[0], 'y': loc[1], 'z': loc[2]},
        'rotation': {'pitch': rot[0], 'yaw': rot[1], 'roll': rot[2]},
        'scale': {'x': 1, 'y': 1, 'z': 1}}, 'worldspace': True})


def ejes(rot):
    # adelante, derecha, arriba de un rotador UE (grados)
    p, y, r = [math.radians(a) for a in rot]
    cp, sp, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    f = [cp * cy, cp * sy, sp]
    ri = [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp]
    u = [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]
    return f, ri, u


def rel_cam(p, cam_loc, cam_rot):
    f, ri, u = ejes(cam_rot)
    d = [p[i] - cam_loc[i] for i in range(3)]
    return [sum(d[i] * f[i] for i in range(3)), sum(d[i] * ri[i] for i in range(3)), sum(d[i] * u[i] for i in range(3))]


def dist(a, b):
    return math.sqrt(sum((a[i] - b[i]) ** 2 for i in range(3))) if (a and b) else 0.0


def dang(a, b):
    return max(abs(((a[i] - b[i]) + 180.0) % 360.0 - 180.0) for i in range(3))


def closelog():
    w = T(SL + 'Windows', {'action': 'list'})
    try:
        for x in js(w):
            if x['title'] == 'Message Log':
                T(SL + 'Windows', {'action': 'close', 'index': x['index']})
    except BaseException:
        pass


def cap(nm):
    if not CAPTURAS:
        return
    closelog()
    img = T(EA + 'CaptureEditorImage', {})
    try:
        T(AS + 'write_file', {'file_path': R0 + 'caps/raw/' + SALIDA + '_' + nm + '.txt', 'content': img['data']})
    except BaseException:
        LOG.append('captura ' + nm + ' sin datos')


def _run():
    out = {'salida': SALIDA, 'cfg': {'rig': RIG_TAG, 'poses': POSES, 'espera_s': ESPERA_S, 'tol_cm': TOL_CM, 'tol_deg': TOL_DEG,
                                       'permitidos': PERMITIDOS, 'conocidos': CONOCIDOS_OBRA, 'control_pegar': CONTROL_PEGAR}}
    try:
        if not T(EA + 'IsPIERunning', {}):
            out['err'] = 'PIE no esta corriendo'
            return {'err': out['err']}
        acts = [x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []) if 'UEDPIE' in x['refPath']]
        out['n_actores'] = len(acts)
        pawn = [a for a in acts if 'BP_VRPawn' in a]
        pawn = pawn[0] if pawn else None
        reloj = [a for a in acts if a.split('.')[-1] == RELOJ[0]]
        reloj = reloj[0] if reloj else None
        gs = [a for a in acts if 'GameState' in a.split('.')[-1]]
        gs = gs[0] if gs else None
        cam = None
        for c in (T(AT + 'get_components', {'actor': {'refPath': pawn}}) or []) if pawn else []:
            n = c['refPath'].split('.')[-1]
            if 'Camera' in n and 'Manager' not in n and 'Proxy' not in n:
                cam = c['refPath']
                break
        rig = None
        for x in T(ST + 'find_actors', {'name': '', 'tag': RIG_TAG, 'collision_channels': []}) or []:
            if 'UEDPIE' in x['refPath']:
                rig = x['refPath']
        out['refs'] = {'pawn': pawn, 'camara': cam, 'rig': rig, 'reloj': reloj, 'gamestate': gs}
        if not (pawn and cam and rig):
            out['err'] = 'falta pawn, camara o rig'
            T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out)})
            return {'err': out['err'], 'refs': out['refs']}

        def ahora():
            if reloj:
                v = g(gp(reloj, [RELOJ[1]]), RELOJ[1], None)
                if v is not None:
                    return float(v)
            if gs:
                for k in ('ReplicatedWorldTimeSecondsDouble', 'ReplicatedWorldTimeSeconds'):
                    v = g(gp(gs, [k]), k, None)
                    if v is not None:
                        return float(v)
            return None

        def esperar(s):
            t0 = ahora()
            if t0 is None:
                for k in range(40):
                    T(EA + 'IsPIERunning', {})
                return -1.0
            for k in range(200000):
                t = ahora()
                if t is not None and t - t0 >= s:
                    return round(t - t0, 3)
            return -2.0

        rig_loc0, rig_rot0 = xf(rig)
        rroot = js(T(AT + 'get_root_component', {'actor': {'refPath': rig}}))
        rroot = g(rroot, 'refPath', None) if isinstance(rroot, dict) else rroot
        T(OT + 'set_properties', {'instance': {'refPath': rroot}, 'values': json.dumps({'Mobility': 'Movable'})})
        out['rig_mobility'] = g(gp(rroot, ['Mobility']), 'Mobility', None)
        cam_parent0 = js(T(AT + 'get_parent_component', {'component': {'refPath': cam}}))
        out['camara_padre_antes'] = g(cam_parent0, 'refPath', None) if isinstance(cam_parent0, dict) else cam_parent0
        # pose de la camara = la del PlayerCameraManager (la vista). 11-23: set_parent_component CONSERVA la pose de mundo
        # (no deja relativo 0): por eso el rig se pone primero EN la camara y recien ahi se cuelga la camara de el.
        pcm = [x for x in acts if x.split('.')[-1].startswith('PlayerCameraManager')]
        pcm = pcm[0] if pcm else None
        out['refs']['pcm'] = pcm
        cam_loc, cam_rot = xf(pcm)
        setxf(rig, cam_loc, cam_rot)
        T(AT + 'set_parent_component', {'component': {'refPath': cam}, 'parent': {'refPath': rroot}})
        esperar(0.2)
        vl, vr = xf(pcm)
        out['camara_offset_al_colgar'] = [round(dist(vl, cam_loc), 2), round(dang(vr, cam_rot), 2)]
        # si la camara se movia al colgarla (una caminata), queda corrida del rig: se mide ese corrimiento en el marco del rig
        # y cada pose del rig lo descuenta, para que la VISTA quede exactamente en la pose pedida (11-23, Hall caminando: 4 cm)
        ef, er, eu = ejes(cam_rot)
        ow = [vl[i] - cam_loc[i] for i in range(3)]
        OFF = [sum(ow[i] * ef[i] for i in range(3)), sum(ow[i] * er[i] for i in range(3)), sum(ow[i] * eu[i] for i in range(3))]
        rig_base = cam_loc
        cam_loc = vl

        def rig_para(pl, pr):
            f2, r2, u2 = ejes(pr)
            return [pl[i] - (OFF[0] * f2[i] + OFF[1] * r2[i] + OFF[2] * u2[i]) for i in range(3)]
        out['camara_base'] = {'loc': [round(v, 2) for v in cam_loc], 'rot': [round(v, 2) for v in cam_rot]}
        if CONTROL_PEGAR:
            ctl = [a for a in acts if a.split('.')[-1] == CONTROL_PEGAR]
            if ctl:
                croot = js(T(AT + 'get_root_component', {'actor': {'refPath': ctl[0]}}))
                croot = g(croot, 'refPath', None) if isinstance(croot, dict) else croot
                T(OT + 'set_properties', {'instance': {'refPath': croot}, 'values': json.dumps({'Mobility': 'Movable'})})
                T(AT + 'set_parent_component', {'component': {'refPath': croot}, 'parent': {'refPath': cam}})
                out['control_pegado'] = ctl[0]
            else:
                out['control_pegado'] = 'NO ENCONTRADO: ' + CONTROL_PEGAR
        mirar = [a for a in acts if a != rig]
        # actores que se miran por COMPONENTE (el velo y el titulo son componentes del director: los bounds del actor no los separan)
        porcomp = {}
        for a in mirar:
            if any(p in a.split('.')[-1] for p in COMPONENTES_DE):
                cs = []
                for c in T(AT + 'get_components', {'actor': {'refPath': a}}) or []:
                    cr = c['refPath']
                    par = js(T(AT + 'get_parent_component', {'component': {'refPath': cr}}))
                    par = g(par, 'refPath', None) if isinstance(par, dict) else par
                    cs.append([cr, par])
                porcomp[a] = cs
        out['por_componente'] = {k.split('.')[-1]: len(v) for k, v in porcomp.items()}
        out['espera_base'] = esperar(ESPERA_S)

        def comp_world(a, cs):
            # pose de mundo de cada componente de escena: actor + cadena de relativos (respeta bAbsolute*)
            al, ar = xf(a)
            res = {}
            rel = {}
            for cr, par in cs:
                d = gp(cr, ['RelativeLocation', 'RelativeRotation', 'RelativeScale3D', 'bAbsoluteLocation', 'bAbsoluteRotation', 'bAbsoluteScale'])
                if not isinstance(g(d, 'RelativeLocation', None), dict):
                    continue  # no es un componente de escena
                rr = g(d, 'RelativeRotation', {}) or {}
                rel[cr] = (V(g(d, 'RelativeLocation', {})), [float(g(rr, 'pitch', 0)), float(g(rr, 'yaw', 0)), float(g(rr, 'roll', 0))],
                           V(g(d, 'RelativeScale3D', {'x': 1, 'y': 1, 'z': 1})), bool(g(d, 'bAbsoluteLocation', False)),
                           bool(g(d, 'bAbsoluteRotation', False)), par)

            def w(cr, depth):
                if cr in res:
                    return res[cr]
                l, r, sc, absl, absr, par = rel[cr]
                if par is None:
                    res[cr] = (al, ejes(ar))  # la raiz: la pose del actor
                    return res[cr]
                if depth > 12 or par not in rel:
                    pl, pR, ps = al, ejes(ar), [1.0, 1.0, 1.0]
                else:
                    pl, pR = w(par, depth + 1)
                    ps = rel[par][2]
                Rc = ejes(r)
                if absl:
                    wl = l
                else:
                    v = [l[0] * ps[0], l[1] * ps[1], l[2] * ps[2]]
                    wl = [pl[i] + pR[0][i] * v[0] + pR[1][i] * v[1] + pR[2][i] * v[2] for i in range(3)]
                if absr:
                    wR = Rc
                else:
                    wR = tuple([pR[0][i] * c[0] + pR[1][i] * c[1] + pR[2][i] * c[2] for i in range(3)] for c in Rc)
                res[cr] = (wl, wR)
                return res[cr]
            for cr in rel:
                w(cr, 0)
            return res

        def foto(cl, cr):
            f = {}
            for a in mirar:
                cw = comp_world(a, porcomp[a]) if a in porcomp else {}
                if cw:
                    for c, (wl, wR) in cw.items():
                        f[c] = {'l': wl, 'R': wR, 'b': None}
                else:
                    # sin componentes de escena legibles: se mira el actor (si no, el actor quedaria fuera de la prueba)
                    l, r = xf(a)
                    f[a] = {'l': l, 'R': ejes(r), 'b': bounds_o(a)}
            return f

        def ang(R1, R2):
            m = 0.0
            for k in (0, 2):  # ejes adelante y arriba
                d = max(-1.0, min(1.0, sum(R1[k][i] * R2[k][i] for i in range(3))))
                m = max(m, math.degrees(math.acos(d)))
            return m

        fotos = {}
        fotos['B0'] = foto(cam_loc, cam_rot)
        cap('B0')
        out['espera_b1'] = esperar(ESPERA_S)
        fotos['B1'] = foto(cam_loc, cam_rot)
        poses_cam = {}
        movida = []
        for i, (fw, rt, up, dy) in enumerate(POSES):
            f, ri, u = ejes(cam_rot)
            pl = [cam_loc[j] + fw * f[j] + rt * ri[j] + up * u[j] for j in range(3)]
            pr = [cam_rot[0], cam_rot[1] + dy, cam_rot[2]]
            setxf(rig, rig_para(pl, pr), pr)
            esperar(ESPERA_S)
            vl, vr = xf(pcm)
            movida.append([round(dist(vl, pl), 2), round(dang(vr, pr), 2), round(dist(vl, cam_loc), 2)])
            k = 'P%d' % i
            poses_cam[k] = ('giro' if (dy and not (fw or rt or up)) else 'traslacion', pl, dy)
            fotos[k] = foto(pl, pr)
            cap(k)
        setxf(rig, rig_para(cam_loc, cam_rot), cam_rot)
        esperar(ESPERA_S)
        fotos['B2'] = foto(cam_loc, cam_rot)
        out['camara_se_movio'] = movida
        filas = []
        def rotz(v, deg):
            c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            return [v[0] * c - v[1] * sn, v[0] * sn + v[1] * c, v[2]]
        for e in fotos['B0']:
            b0 = fotos['B0'][e]
            if not all(e in fotos[s_] for s_ in fotos):
                continue
            dl = max(max(dist(fotos[s_][e]['l'], b0['l']), dist(fotos[s_][e]['b'], b0['b']) if b0['b'] else 0.0) for s_ in ('B1', 'B2'))
            da = max(ang(fotos[s_][e]['R'], b0['R']) for s_ in ('B1', 'B2'))
            umb_l = TOL_CM + 2 * dl
            umb_a = TOL_DEG + 2 * da
            n_g = n_gs = n_t = n_ts = 0
            solo_pos = any(e.split('PersistentLevel.')[-1].startswith(p_) for p_ in SOLO_POSICION)
            raw = {'giro': [0.0, 0.0], 'traslacion': [0.0, 0.0]}
            for k, (tipo, pl, dy) in poses_cam.items():
                p = fotos[k][e]
                seg = False
                for key in ('l', 'b'):
                    q0 = b0[key]; q = p[key]
                    if not q0 or not q:
                        continue
                    d = [q[i] - q0[i] for i in range(3)]
                    mag = math.sqrt(sum(x * x for x in d))
                    raw[tipo][0] = max(raw[tipo][0], mag)
                    if tipo == 'traslacion':
                        esp = [pl[i] - cam_loc[i] for i in range(3)]
                    else:
                        rel = [q0[i] - cam_loc[i] for i in range(3)]
                        rr_ = rotz(rel, dy)
                        esp = [rr_[i] - rel[i] for i in range(3)]
                    me = math.sqrt(sum(x * x for x in esp))
                    res = math.sqrt(sum((d[i] - esp[i]) ** 2 for i in range(3)))
                    if me > 5.0 and mag > umb_l and res <= 0.5 * me:
                        seg = True
                a_ = ang(p['R'], b0['R'])
                raw[tipo][1] = max(raw[tipo][1], a_)
                if tipo == 'giro' and da < 0.25 * abs(dy) and a_ >= 0.5 * abs(dy) and not solo_pos:
                    seg = True
                if tipo == 'giro':
                    n_g += 1; n_gs += 1 if seg else 0
                else:
                    n_t += 1; n_ts += 1 if seg else 0
            sg = n_g > 0 and n_gs == n_g
            st = n_t > 0 and n_ts >= max(1, n_t - 1)
            se_mueve = (raw['giro'][0] > umb_l or raw['traslacion'][0] > umb_l or
                        (not solo_pos and (raw['giro'][1] > umb_a or raw['traslacion'][1] > umb_a)))
            nom = e.split('PersistentLevel.')[-1]
            perm = any(p_ in nom.split('.')[0] for p_ in PERMITIDOS)
            conoc = any(p_ in nom for p_ in CONOCIDOS_OBRA)
            solo_t = any(nom.endswith(p_) or nom.split('.')[0].startswith(p_) for p_ in SOLO_TRASLACION)
            ctl = bool(CONTROL_PEGAR) and nom.split('.')[0] == CONTROL_PEGAR
            if perm or ctl:
                estado = 'permitido'
            elif conoc:
                estado = 'conocido de la Obra'
            elif solo_t:
                estado = 'FALLA (gira con la cabeza)' if sg else 'ok'
            elif sg or st:
                estado = 'FALLA'
            elif se_mueve:
                estado = 'dudoso (se mueve, no acompana a la cabeza)'
            else:
                estado = 'ok'
            filas.append({'elemento': nom, 'sigue_giro': sg, 'sigue_traslacion': st, 'estado': estado, 'solo_traslacion': solo_t,
                          'giro_poses_que_siguen': [n_gs, n_g], 'tras_poses_que_siguen': [n_ts, n_t],
                          'giro_cm_deg': [round(raw['giro'][0], 2), round(raw['giro'][1], 2)],
                          'tras_cm_deg': [round(raw['traslacion'][0], 2), round(raw['traslacion'][1], 2)],
                          'deriva_cm_deg': [round(dl, 2), round(da, 2)], 'control': ctl})
        malos = [f for f in filas if f['estado'].startswith('FALLA')]
        hud = [f for f in filas if f['elemento'].startswith('BP_SoulHUD') or f['elemento'].startswith('BP_HUD2')]
        ctls = [f for f in filas if f['control']]
        velos = [f for f in filas if f['solo_traslacion']]
        cam_ok = bool(movida) and all(m[0] <= 1.0 and m[1] <= 0.5 for m in movida)
        hud_ok = (not hud) or any(f['sigue_giro'] and f['sigue_traslacion'] for f in hud)
        ctl_ok = (not CONTROL_PEGAR) or (bool(ctls) and all(f['sigue_giro'] and f['sigue_traslacion'] for f in ctls))
        valido = cam_ok and hud_ok and ctl_ok
        out['instrumento'] = {'valido': valido, 'camara_se_movio': cam_ok, 'hud_sigue': hud_ok if hud else 'sin HUD en el nivel',
                              'control_sigue': ctl_ok if CONTROL_PEGAR else 'sin control',
                              # el velo de la Obra sigue la posicion del ojo: si NO sale siguiendo la traslacion, o la Obra no es
                              # como se dijo o el instrumento no ve los componentes (aviso, no invalida)
                              'velo_sigue_traslacion': [[f['elemento'], f['sigue_traslacion']] for f in velos] or 'sin velo'}
        out['veredicto'] = ('INSTRUMENTO INVALIDO' if not valido else ('FALLA' if malos else 'PASA'))
        out['con_la_cabeza_no_permitidos'] = [[f['elemento'], f['estado'], f['giro_cm_deg'], f['tras_cm_deg'], f['deriva_cm_deg']] for f in malos]
        out['con_la_cabeza_permitidos'] = [[f['elemento'], f['estado'], f['sigue_giro'], f['sigue_traslacion']] for f in filas
                                           if (f['sigue_giro'] or f['sigue_traslacion']) and not f['estado'].startswith('FALLA')]
        out['dudosos'] = [[f['elemento'], f['giro_cm_deg'], f['tras_cm_deg'], f['deriva_cm_deg']] for f in filas if f['estado'].startswith('dudoso')][:60]
        out['se_mueven_solos'] = [[f['elemento'], f['deriva_cm_deg']] for f in filas if f['deriva_cm_deg'][0] > TOL_CM or f['deriva_cm_deg'][1] > TOL_DEG][:80]
        out['filas'] = filas
        # la camara queda colgada del rig, en su pose base: despues de esto, StopPIE (no se sigue midiendo en esta sesion)
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:30]
    out['n_log'] = len(LOG)
    T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out)})
    return {'veredicto': g(out, 'veredicto', None), 'instrumento': g(out, 'instrumento', None),
            'no_permitidos': g(out, 'con_la_cabeza_no_permitidos', [])[:15], 'permitidos': g(out, 'con_la_cabeza_permitidos', [])[:10],
            'camara': g(out, 'camara_base', None), 'movida': g(out, 'camara_se_movio', None), 'err': g(out, 'err', None),
            'dudosos': g(out, 'dudosos', [])[:12], 'offset': g(out, 'camara_offset_al_colgar', None), 'n_actores': g(out, 'n_actores', 0), 'n_log': len(LOG), 'log0': [l[:140] for l in LOG[:4]], 'json': R0 + 'out/' + SALIDA + '.json'}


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
