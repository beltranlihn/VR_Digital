import json, math
# titulo_negro.py (QA V7, 2026-11-23 14:50) - el circulo negro que vio Beltran al final del titulo de cada etapa.
# Corto: ninguna llamada pasa de ~35 s y ninguna arranca el PIE. El PIE va aparte (StartPIE con DebugStart 10/20/30/40/50 en la
# instancia del director, es decir la apertura de cada etapa) y despues, en llamadas separadas:
#   MODO 'lento'    : TimeDilation del WorldSettings del PIE = LENTO (0,1). La ventana de 4,2 a 7,0 s de T pasa a durar ~28 s.
#                     Solo el mundo del PIE: el del editor no se toca y se descarta con el StopPIE.
#   MODO 'censo'    : todo componente visible frente a la camara (cono de CONO grados, hasta DIST_MAX cm) y los SOSPECHOSOS
#                     esten donde esten: clase, malla, materiales, distancia, angulo, escala de mundo.
#   MODO 'ventana'  : desde el T actual hasta T_FIN lee cada cuadro posible a los sospechosos (visible, distancia, angulo, escala;
#                     en la piel de Alma: Scale y Presence; en su Driver: AppearT) y saca CaptureEditorImage en CAPS_T.
#   MODO 'sin_alma' : control causal. Pone Driver = None en cada BP_AlmaV7_SC del PIE (su propia logica la deja oculta).
#                     Se corre la misma etapa otra vez: si el circulo negro desaparece de las capturas, es la piel de Alma V7.
#   MODO 'normal'   : TimeDilation 1.
# Controles: positivo = el plano Title del director tiene que salir VISIBLE y en el cono entre T 2 y 4,5 (y en las capturas se lee
# el texto); negativo = BP_PortalV7_SC (oculto en el CDO) tiene que salir oculto. Dos capturas con el mismo hash = captura vieja
# (no es resultado). Solo lee, salvo TimeDilation / Driver del PIE y los .txt de las capturas.
MODO = 'censo'
ETIQUETA = 'v7'          # 'v7' o 'obra' (la misma prueba en L_SoulCharger_Obra, para comparar)
LENTO = 0.1
T_FIN = 7.0
CAPS_T = [4.2, 4.7, 4.9, 5.2, 5.6, 6.2, 7.0]
CONO = 60.0
DIST_MAX = 8000.0
SOSPECHOSOS = ['BP_AlmaV7', 'BP_Alma_SC', 'BP_AlmaAura', 'BP_ObraV7_SC', 'BP_Obra_SC', 'BP_PortalV7', 'BP_HallTitle',
               'BP_StageTitle', 'BP_SoulHUD3D', 'BP_ChargeFx', 'BP_ChargeRing', 'BP_ProtoSoul', 'BP_BreathBlob', 'BP_Hall2',
               'BP_HallFog', 'BP_Ganzfeld', 'BP_StageShell', 'BP_UserTool', 'BP_InstrPanel', 'BP_ManosV7']
SALTAR = ['TargetPoint', 'Note', 'WorldSettings', 'GameMode', 'GameState', 'PlayerState', 'PlayerController', 'HUD_',
          'AbstractNavData', 'Brush', 'LevelInstance', 'AudioVolume', 'PostProcessVolume', 'LightmassImportance', 'SkyLight',
          'DirectionalLight', 'PointLight', 'SpotLight', 'RectLight', 'GameNetworkManager', 'ParticleEventManager', 'BP_AuthorMark']
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
EA = 'EditorToolset.EditorAppToolset.'
LOG = []
VISUAL = ['StaticMeshComponent', 'SkeletalMeshComponent', 'PoseableMeshComponent', 'InstancedStaticMesh', 'WidgetComponent',
          'NiagaraComponent', 'TextRenderComponent', 'ProceduralMesh', 'SplineMeshComponent', 'ParticleSystemComponent']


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


def ejes(rot):
    p, y, r = [math.radians(a) for a in rot]
    cp, sp_, cy, sy, cr, sr = math.cos(p), math.sin(p), math.cos(y), math.sin(y), math.cos(r), math.sin(r)
    return ([cp * cy, cp * sy, sp_], [sr * sp_ * cy - cr * sy, sr * sp_ * sy + cr * cy, -sr * cp],
            [-(cr * sp_ * cy + sr * sy), cy * sr - cr * sp_ * sy, cr * cp])


def xf(r):
    tr = js(T(AC + 'get_actor_transform', {'actor': {'refPath': r}}))
    o = g(tr, 'rotation', None) or {}
    return (V(g(tr, 'location', None) or {}), [float(g(o, 'pitch', 0)), float(g(o, 'yaw', 0)), float(g(o, 'roll', 0))],
            V(g(tr, 'scale', {'x': 1, 'y': 1, 'z': 1}) or {'x': 1, 'y': 1, 'z': 1}))


def nom(r):
    return r.split('PersistentLevel.')[-1]


def reloj():
    try:
        import time
        return time.time()
    except BaseException:
        return None


def mundo_pie():
    R = {'todos': [], 'pcm': None, 'dir': None, 'ws': None}
    for x in T(SC + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or []:
        r = rp(x)
        if 'UEDPIE' not in r:
            continue
        n = r.split('.')[-1]
        R['todos'].append(r)
        if n.startswith('PlayerCameraManager'):
            R['pcm'] = r
        elif n.startswith('BP_ObraV7_SC_C') or n.startswith('BP_Obra_SC_C'):
            R['dir'] = r
        elif n.startswith('WorldSettings'):
            R['ws'] = r
    if R['ws'] is None and R['todos']:
        R['ws'] = R['todos'][0].split('PersistentLevel.')[0] + 'PersistentLevel.WorldSettings'
    return R


def vista(R):
    cl, cr, _ = xf(R['pcm'])
    f = ejes(cr)[0]
    return cl, f


def cono(cl, f, p):
    d = [p[i] - cl[i] for i in range(3)]
    L = math.sqrt(sum(v * v for v in d))
    if L < 1e-3:
        return 0.0, 0.0
    c = max(-1.0, min(1.0, sum(d[i] * f[i] for i in range(3)) / L))
    return L, math.degrees(math.acos(c))


def comps_visuales(actor):
    """[(componente, clase, malla, materiales, mundo_loc, escala_mundo, visible)]: la cadena de relativos, como interpenetracion."""
    al, ar, asc = xf(actor)
    rel = {}
    for c in [rp(c) for c in (T(AC + 'get_components', {'actor': {'refPath': actor}}) or [])]:
        cls = str(T(OT + 'get_class', {'instance': {'refPath': c}}) or '')
        if 'Component' not in cls:
            continue
        props = ['RelativeLocation', 'RelativeRotation', 'RelativeScale3D', 'bAbsoluteLocation', 'bAbsoluteRotation', 'bAbsoluteScale',
                 'bVisible', 'bHiddenInGame']
        vis_cls = any(k in cls for k in VISUAL)
        if 'StaticMeshComponent' in cls or 'SplineMesh' in cls or 'InstancedStaticMesh' in cls:
            props += ['StaticMesh', 'OverrideMaterials']
        elif 'SkeletalMeshComponent' in cls or 'PoseableMeshComponent' in cls:
            props += ['SkeletalMeshAsset', 'OverrideMaterials']
        d = gp(c, props)
        if not isinstance(g(d, 'RelativeLocation', None), dict):
            continue
        par = js(T(AC + 'get_parent_component', {'component': {'refPath': c}}))
        par = g(par, 'refPath', None) if isinstance(par, dict) else (par or None)
        rr = g(d, 'RelativeRotation', {}) or {}
        malla = g(d, 'StaticMesh', None) or g(d, 'SkeletalMeshAsset', None)
        mats = g(d, 'OverrideMaterials', None) or []
        rel[c] = {'l': V(g(d, 'RelativeLocation', {})), 'r': [float(g(rr, 'pitch', 0)), float(g(rr, 'yaw', 0)), float(g(rr, 'roll', 0))],
                  's': V(g(d, 'RelativeScale3D', {'x': 1, 'y': 1, 'z': 1})), 'absl': bool(g(d, 'bAbsoluteLocation', False)),
                  'absr': bool(g(d, 'bAbsoluteRotation', False)), 'abss': bool(g(d, 'bAbsoluteScale', False)), 'par': par,
                  'cls': cls.split('.')[-1][:40], 'visual': vis_cls,
                  'malla': (rp(malla).split('.')[-1][:40] if malla else None),
                  'mats': [rp(m).split('.')[-1][:40] for m in mats if m][:4] if isinstance(mats, list) else [],
                  'vis': bool(g(d, 'bVisible', True)) and not bool(g(d, 'bHiddenInGame', False))}
    W = {}

    def w(c, depth):
        if c in W:
            return W[c]
        x = rel[c]
        if x['par'] is None or x['par'] not in rel or depth > 12:
            pl, pR, ps = al, ejes(ar), asc
            if x['par'] is None:
                W[c] = (al, ejes(ar), asc, x['vis'])
                return W[c]
            pv = True
        else:
            pl, pR, ps, pv = w(x['par'], depth + 1)
        Rc = ejes(x['r'])
        v = [x['l'][0] * ps[0], x['l'][1] * ps[1], x['l'][2] * ps[2]]
        wl = x['l'] if x['absl'] else [pl[i] + pR[0][i] * v[0] + pR[1][i] * v[1] + pR[2][i] * v[2] for i in range(3)]
        wR = Rc if x['absr'] else tuple([pR[0][i] * cc[0] + pR[1][i] * cc[1] + pR[2][i] * cc[2] for i in range(3)] for cc in Rc)
        ws = x['s'] if x['abss'] else [ps[0] * x['s'][0], ps[1] * x['s'][1], ps[2] * x['s'][2]]
        W[c] = (wl, wR, ws, x['vis'])
        return W[c]
    out = []
    for c, x in rel.items():
        if not x['visual']:
            continue
        wl, _, ws, _ = w(c, 0)
        out.append((c, x['cls'], x['malla'], x['mats'], wl, ws, x['vis']))
    return out


def sospechoso(n):
    return any(n.startswith(s) for s in SOSPECHOSOS)


def estado_dir(R):
    d = gp(R['dir'], ['Phase', 'Stage', 'T', 'PT'])
    return [g(d, 'Phase', None), g(d, 'Stage', None), round(float(g(d, 'T', 0) or 0), 3), round(float(g(d, 'PT', 0) or 0), 3)]


def _run():
    out = {'modo': MODO, 'etiqueta': ETIQUETA}
    t0 = reloj()
    try:
        R = mundo_pie()
        if not R['dir'] or not R['pcm']:
            out['err'] = 'sin PIE o sin director/camara (dir=%s pcm=%s)' % (R['dir'], R['pcm'])
            return out
        out['dir'] = estado_dir(R)
        if MODO in ('lento', 'normal'):
            val = LENTO if MODO == 'lento' else 1.0
            sp(R['ws'], {'TimeDilation': val})
            out['TimeDilation'] = g(gp(R['ws'], ['TimeDilation']), 'TimeDilation', None)
            out['ws'] = nom(R['ws'])
            return out
        if MODO == 'sin_alma':
            pieles = [a for a in R['todos'] if a.split('.')[-1].startswith('BP_AlmaV7')]
            out['pieles'] = []
            for a in pieles:
                sp(a, {'Driver': None})
                out['pieles'].append([nom(a), g(gp(a, ['Driver']), 'Driver', 'sin leer')])
            return out
        cl, f = vista(R)
        out['camara'] = [round(v, 1) for v in cl]
        if MODO == 'censo':
            filas, saltados, lejos = [], 0, 0
            for a in R['todos']:
                n = a.split('.')[-1]
                if any(s in n for s in SALTAR):
                    saltados += 1
                    continue
                if t0 is not None and reloj() - t0 > 33:
                    out['corte_por_tiempo'] = True
                    break
                es_s = sospechoso(n)
                if not es_s:
                    al, _, _ = xf(a)
                    L, ang = cono(cl, f, al)
                    if L > DIST_MAX or ang > CONO + 25:   # el actor lejos o atras; sus componentes podrian estar en otro lado:
                        lejos += 1                          # por eso los sospechosos se miran siempre
                        continue
                ah = g(gp(a, ['bHidden']), 'bHidden', None)
                for c, cls, malla, mats, wl, ws, vis in comps_visuales(a):
                    L, ang = cono(cl, f, wl)
                    en = L <= DIST_MAX and ang <= CONO
                    if not (en or es_s):
                        continue
                    filas.append({'actor': nom(a), 'comp': c.split('.')[-1], 'cls': cls, 'malla': malla, 'mats': mats,
                                  'dist_cm': round(L, 1), 'ang': round(ang, 1), 'escala': [round(v, 4) for v in ws],
                                  'visible': bool(vis) and ah is not True, 'actor_oculto': ah, 'en_cono': en})
            filas.sort(key=lambda r: (not (r['visible'] and r['en_cono']), r['dist_cm']))
            out['visibles_en_cono'] = [r for r in filas if r['visible'] and r['en_cono']]
            out['resto_sospechosos'] = [r for r in filas if not (r['visible'] and r['en_cono'])]
            out['saltados'] = saltados
            out['lejos'] = lejos
            ctl = [r for r in filas if r['comp'] == 'Title' and r['actor'].startswith('BP_Obra')]
            neg = [r for r in filas if r['actor'].startswith('BP_PortalV7')]
            out['control_pos_title'] = [[r['visible'], r['en_cono'], r['dist_cm']] for r in ctl]
            out['control_neg_portal'] = [[r['comp'], r['visible']] for r in neg]
        elif MODO == 'ventana':
            S = [a for a in R['todos'] if sospechoso(a.split('.')[-1]) and not a.split('.')[-1].startswith(('BP_Hall2', 'BP_HallFog'))]
            drivers = {}
            for a in S:
                if a.split('.')[-1].startswith('BP_AlmaV7'):
                    dv = g(gp(a, ['Driver']), 'Driver', None)
                    drivers[a] = rp(dv) if dv else None
            muestras, caps, hashes = [], [], {}
            pend = sorted(CAPS_T)
            for it in range(100000):
                if t0 is not None and reloj() - t0 > 33:
                    out['corte_por_tiempo'] = True
                    break
                ed = estado_dir(R)
                t = ed[2]
                if t > T_FIN or ed[0] not in (0, 4):
                    break
                cl, f = vista(R)
                m = {'t': t, 'fase': ed[0], 'k': ed[1], 'x': []}
                for a in S:
                    n = a.split('.')[-1]
                    al, _, asc = xf(a)
                    L, ang = cono(cl, f, al)
                    if L > DIST_MAX or ang > CONO + 25:
                        continue
                    fila = [nom(a), round(L), round(ang), g(gp(a, ['bHidden']), 'bHidden', None)]
                    if n.startswith('BP_AlmaV7'):
                        d = gp(a, ['Scale', 'Presence'])
                        fila += ['Scale', g(d, 'Scale', None), 'Presence', g(d, 'Presence', None)]
                        if drivers.get(a):
                            fila += ['AppearT', g(gp(drivers[a], ['AppearT']), 'AppearT', None)]
                    m['x'].append(fila)
                muestras.append(m)
                while pend and t >= pend[0]:
                    tc = pend.pop(0)
                    img = T(EA + 'CaptureEditorImage', {})
                    dat = g(img, 'data', None) if isinstance(img, dict) else None
                    if dat:
                        hsh = hash(dat)
                        nomc = 'titulo_%s_k%s_t%s' % (ETIQUETA, ed[1], str(round(t, 2)).replace('.', '_'))
                        T(AS + 'write_file', {'file_path': R0 + 'caps/raw/' + nomc + '.txt', 'content': dat})
                        caps.append([tc, round(t, 3), nomc, 'VIEJA (mismo hash que %s)' % hashes[hsh] if hsh in hashes else 'ok'])
                        hashes[hsh] = nomc
                    else:
                        caps.append([tc, round(t, 3), None, 'sin datos'])
            out['muestras'] = muestras
            out['capturas'] = caps
            out['drivers'] = {nom(k): (nom(v) if v else None) for k, v in drivers.items()}
            out['dir_fin'] = estado_dir(R)
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:8]
    if t0 is not None:
        out['seg'] = round(reloj() - t0, 1)
    sal = 'titulo_negro_%s_%s' % (ETIQUETA, MODO)
    T(AS + 'write_file', {'file_path': R0 + 'out/' + sal + '.json', 'content': json.dumps(out)})
    res = {k: out.get(k) for k in ('modo', 'dir', 'dir_fin', 'TimeDilation', 'pieles', 'control_pos_title', 'control_neg_portal',
                                   'capturas', 'corte_por_tiempo', 'seg', 'err')}
    if MODO == 'censo':
        res['visibles_en_cono'] = [[r['actor'][:34], r['comp'][:20], r['malla'], r['dist_cm'], r['ang']] for r in out.get('visibles_en_cono', [])][:25]
    if MODO == 'ventana':
        res['n_muestras'] = len(out.get('muestras', []))
    res['log'] = LOG[:3]
    return res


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
