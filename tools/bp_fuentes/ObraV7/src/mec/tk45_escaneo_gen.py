# tk45_escaneo_gen.py (MEC 21:55) · TK-45: el ciclo de ESCANEO de BP_ScanPlatVisor_SC (LEEME de ParaImportar/PlataformaEscaneo,
# "El ciclo en la obra"). SOLO genera out/tk45_dsl.json; no toca el editor. Lo aplica tk45_escaneo_aplicar.py (cuando Beltran lo pida).
#
# UN ESCRITOR POR PARAMETRO:
#   VisorTick (ya escrito, TK-44): Fase, TF, ManosDibujadas, LuzEncendida. Cambio: en la Fase 1 (quieta) el reloj TF no avanza
#     mientras Visible > 0 (no se desarma con las manos puestas ni durante el apagado de 1,2 s).
#   ScanManos: NManos (cuantas manos V7 tocan el plano).
#   ScanTick(Dt): TODAS las variables del escaneo y TODOS los parametros de material del escaneo, una vez por cuadro:
#     Plat: Despierto, Hundido, Cinta, Linea, Barra, BarraY, Hecho, Destello (nombres de M_ScanPlat_SC de MAT)
#     Aros: Hundido, Edad0..3, Fuerza0..3 (+ SetVisibility: oculto si no hay aros)
#
# Manos (pedido: "overlap de las mallas de las manos V7"): las manos V7 son los SkeletalMeshComponent HandRight/HandLeft del pawn
# (BP_ManosV7_SC les pone SKM_ICMano8). No dependo de su colision (no se sabe si generan overlaps): tomo el CENTRO DE LOS BOUNDS de
# cada malla (<BOUNDS>, = el centro de la palma aprox.), lo paso al espacio local de Plat y pruebo una caja sobre el plano
# (perillas ZonaX/ZonaYMin/ZonaYMax/ZonaZMin/ZonaZMax, en cm locales; +Z = arriba del plano, el origen esta en la cara blanca).
# Manos puestas = NManos >= ManosMin (perilla, 2 por defecto) y Fase == 1.
#
# Tiempos (LEEME): Despierto 0 -> 1 en 0,45 s; al soltar baja en 1,2 s. Hundido: resorte 2,2 Hz, amortiguacion 0,6, hacia 0,26 cm
# o 0. El escaneo arranca con Despierto >= 0,7 (= 0,7 * 0,45 s) y dura 3,6 s: 2 pasadas de la barra (BarraY: de la persona al fondo
# y de vuelta, zw = 14,59 cm). Un aro cada 0,9 s mientras escanea (el primero al arrancar). Al terminar: Destello = 1 (baja en 0,6 s),
# Hecho sube en 0,5 s, aro de fuerza 1,4 y otro de 1 a los 0,18 s. Linea: 0,25 reposo; 0,35 mientras Despierto sube; hasta 1 cuando
# la barra paso por encima (primera pasada); se apaga con Visible. Cinta = lerp(0,12; 0,9; Despierto). Visible: 1 con manos, baja
# en 1,2 s al soltar. Al quedar Visible en 0 sin manos: se rearma para el proximo escaneo.
# Marcadores que resuelve la fase 'sondear' del aplicador: <BOUNDS> (GetComponentBounds), <WXF> (GetWorldTransform).
import json
from tk39_gen import V
W = 2 * 3.141592653589793 * 2.2          # omega del resorte
K2, K1 = round(W * W, 3), round(2 * 0.6 * W, 3)
ZW = 14.59
def S(n, x): return '(Variables|Default|Set%s %s)' % (n, x)
def clamp(x, a, b): return '(Math|Float|Clamp(Float) %s %s %s)' % (x, a, b)
def mx(a, b): return '(Math|Float|Max(Float) %s %s)' % (a, b)
def mn(a, b): return '(Math|Float|Min(Float) %s %s)' % (a, b)
def mat(comp, p, x): return '  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|Get%s) "%s" %s)\n' % (comp, p, x)

def scan_manos():
    # UNICO escritor de NManos, DentroR, DentroL. Margen de salida (ZonaMargen) contra el temblor del borde: una mano que ya
    # estaba adentro (PrevR/PrevL, que escribe ScanHap*) sale recien a ZonaMargen cm fuera de la caja.
    # PruebaManos (perilla de PRUEBA, Simulate sin visor): NManos arranca en 2 = manos puestas. Se restaura a false al terminar.
    NL = chr(10)
    p = '_p'
    m = '_m'
    caja = ('(and (and (and (< (.x {p}) (+ {zx} {m})) (> (.x {p}) (neg (+ {zx} {m})))) (and (> (.y {p}) (- {y0} {m})) (< (.y {p}) (+ {y1} {m})))) '
            '(and (> (.z {p}) (- {z0} {m})) (< (.z {p}) (+ {z1} {m}))))').format(p=p, m=m, zx=V('ZonaX'), y0=V('ZonaYMin'), y1=V('ZonaYMax'), z0=V('ZonaZMin'), z1=V('ZonaZMax'))
    return NL.join([
        '(fn ScanManos ()',
        '  ' + S('NManos', '(select %s 2 0)' % V('PruebaManos')),
        '  ' + S('DentroR', 'false'),
        '  ' + S('DentroL', 'false'),
        '  (Utilities|IsValid (Game|GetPlayerPawn 0)',
        '    (:"Is Valid"',
        '      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.SkeletalMeshComponent")',
        '        (if (Utilities|String|Contains (Utilities|GetObjectName _c) "Hand")',
        '          (bind (_o _e _r) (<BOUNDS> _c))',
        '          (bind _p (Math|Transform|InverseTransformLocation (<WXF> (Variables|Default|GetPlat)) _o))',
        '          (bind _der (Utilities|String|Contains (Utilities|GetObjectName _c) "HandRight"))',
        '          (bind _m (select (select _der %s %s) %s 0.0))' % (V('PrevR'), V('PrevL'), V('ZonaMargen')),
        '          (if ' + caja,
        '            ' + S('NManos', '(+ %s 1)' % V('NManos')),
        '            (if _der ' + S('DentroR', 'true') + ' (else ' + S('DentroL', 'true') + '))))))))'])

def scan_hap(lado):
    # UNICO escritor del estado haptico de UNA mano (PrevX, HoldX, HapTX). Patrones de la Obra, sin API nueva:
    #   pulso de entrada y de salida = BP_SeqRig_SC.Pulse: Game|Feedback|PlayHapticEffect(PC, GrabHapticEffect, mano);
    #   sostenido = BP_HapticHub.HapticHold: Game|Feedback|SetHapticsbyValue amp 0.35, freq 0.25 (bOn) / 0 (off).
    # SetHapticsbyValue pisa los pulsos: el sostenido arranca 0,15 s despues del pulso de entrada; al salir se corta el
    # sostenido y DESPUES va el pulso de salida. Solo con la plataforma armada (Fase 1).
    NL = chr(10)
    X = lado
    hand = '"Right"' if X == 'R' else '"Left"'
    pc = '(Game|GetPlayerController 0)'
    pulso = '(Game|Feedback|PlayHapticEffect %s %s %s)' % (pc, V('HapticEfecto'), hand)
    hold_on = '(Game|Feedback|SetHapticsbyValue %s :Frequency 0.25 :Amplitude 0.35 :Hand %s)' % (pc, hand)
    hold_off = '(Game|Feedback|SetHapticsbyValue %s :Frequency 0.0 :Amplitude 0.0 :Hand %s)' % (pc, hand)
    return NL.join([
        '(fn ScanHap%s (Dt)' % X,
        '  (bind _in (and %s (== %s 1)))' % (V('Dentro' + X), V('Fase')),
        '  (if (and _in (not %s))' % V('Prev' + X),
        '    ' + pulso,
        '    ' + S('HapT' + X, 0.0),
        '    ' + S('Hold' + X, 'false') + ')',
        '  (if (and _in %s)' % V('Prev' + X),
        '    ' + S('HapT' + X, '(+ %s Dt)' % V('HapT' + X)),
        '    (if (and (>= %s 0.15) (not %s))' % (V('HapT' + X), V('Hold' + X)),
        '      ' + hold_on,
        '      ' + S('Hold' + X, 'true') + '))',
        '  (if (and (not _in) %s)' % V('Prev' + X),
        '    (if %s %s %s)' % (V('Hold' + X), hold_off, S('Hold' + X, 'false')),
        '    ' + pulso + ')',
        '  ' + S('Prev' + X, '_in') + ')'])

def scan_tick():
    on = '(and (>= %s %s) (== %s 1))' % (V('NManos'), V('ManosMin'), V('Fase'))
    s = '(fn ScanTick (Dt)\n'
    s += '  (bind _dt %s)\n' % mn('Dt', 0.05)
    s += '  (CallFunction|ScanManos)\n'
    s += '  ' + S('On', on) + '\n'                       # bool var (sin b): se fija una vez por cuadro
    o = V('On')
    s += '  ' + S('AroReq', 0.0) + '\n'
    # Despierto / Visible
    s += '  ' + S('Despierto', clamp('(+ %s (select %s (/ _dt 0.45) (neg (/ _dt 1.2))))' % (V('Despierto'), o), 0.0, 1.0)) + '\n'
    s += '  ' + S('Visible', '(select %s 1.0 %s)' % (o, mx(0.0, '(- %s (/ _dt 1.2))' % V('Visible')))) + '\n'
    # Hundido: resorte 2,2 Hz, zeta 0,6 (Euler semi-implicito; _dt <= 0,05)
    s += '  ' + S('HundV', '(+ %s (* _dt (- (* (neg %s) (- %s (select %s %s 0.0))) (* %s %s))))' % (V('HundV'), K2, V('Hundido'), o, V('HundidoMax'), K1, V('HundV'))) + '\n'
    s += '  ' + S('Hundido', '(+ %s (* _dt %s))' % (V('Hundido'), V('HundV'))) + '\n'
    # Destello baja en 0,6 s (antes del bloque que lo enciende)
    s += '  ' + S('Destello', mx(0.0, '(- %s (/ _dt 0.6))' % V('Destello'))) + '\n'
    # escaneo: arranca con Despierto >= 0,7; 3,6 s; aro cada 0,9 s
    s += '  (if (and %s (and (>= %s 0.7) (== %s 0)))\n' % (o, V('Despierto'), V('Done'))
    s += '    ' + S('ScanT', '(+ %s _dt)' % V('ScanT')) + '\n'
    s += '    ' + S('AroT', '(+ %s _dt)' % V('AroT')) + '\n'
    s += '    (if (>= %s 0.9) %s %s)\n' % (V('AroT'), S('AroT', '(- %s 0.9)' % V('AroT')), S('AroReq', 1.0))
    s += '    (if (>= %s 3.6) %s %s %s %s))\n' % (V('ScanT'), S('Done', 1), S('Destello', 1.0), S('AroReq', 1.4), S('AroPendT', 0.18))
    # segundo aro del final, 0,18 s despues
    s += '  (if (> %s 0.0)\n    %s\n    (if (<= %s 0.0) %s))\n' % (V('AroPendT'), S('AroPendT', '(- %s _dt)' % V('AroPendT')), V('AroPendT'), S('AroReq', mx(V('AroReq'), 1.0)))
    # Hecho: sube en 0,5 s con el escaneo completo y las manos puestas; baja en 1,2 s
    s += '  ' + S('Hecho', clamp('(+ %s (select (and %s (== %s 1)) (/ _dt 0.5) (neg (/ _dt 1.2))))' % (V('Hecho'), o, V('Done')), 0.0, 1.0)) + '\n'
    # progreso y barra (2 pasadas)
    prog = clamp('(/ %s 3.6)' % V('ScanT'), 0.0, 1.0)
    s += '  (bind _q (* 2.0 %s))\n' % prog
    s += '  (bind _by (select (< _q 1.0) (- %s (* %s _q)) (+ (neg %s) (* %s (- _q 1.0)))))\n' % (ZW, 2 * ZW, ZW, 2 * ZW)
    # Linea: maximo alcanzado en este contacto; se apaga con Visible
    s += '  (if %s %s)\n' % (o, S('LineaMax', mx(V('LineaMax'), '(select (> %s 0.0) (+ 0.35 (* 0.65 %s)) 0.35)' % (V('ScanT'), clamp('_q', 0.0, 1.0)))))
    s += '@@AROS@@'
    # aros: 4 ranuras; una emision por cuadro como mucho (AroReq = fuerza pedida)
    for k in range(4):
        hit = '(and (> %s 0.0) (== %s %d))' % (V('AroReq'), V('AroSig'), k)
        s += '  ' + S('Edad%d' % k, '(select %s 0.0 (+ %s _dt))' % (hit, V('Edad%d' % k))) + '\n'
        s += '  ' + S('Fuerza%d' % k, '(select %s %s (select (> %s 3.0) 0.0 %s))' % (hit, V('AroReq'), V('Edad%d' % k), V('Fuerza%d' % k))) + '\n'
    s += '  ' + S('AroSig', '(select (> %s 0.0) (select (>= %s 3) 0 (+ %s 1)) %s)' % (V('AroReq'), V('AroSig'), V('AroSig'), V('AroSig')))   # sin %: Modulo no existe para int en el DSL + '\n'
    s += '@@REARME@@'
    # rearme: sin manos y apagado del todo
    s += '  (if (and (not %s) (<= %s 0.0)) %s %s %s %s)\n' % (o, V('Visible'), S('ScanT', 0.0), S('Done', 0), S('LineaMax', 0.35), S('AroT', 0.9))
    s += '@@MAT@@'
    # parametros de material: UNA escritura de cada uno por cuadro
    s += mat('Plat', 'Despierto', V('Despierto'))
    s += mat('Plat', 'Hundido', V('Hundido'))
    s += mat('Plat', 'Cinta', '(+ 0.12 (* 0.78 %s))' % V('Despierto'))
    s += mat('Plat', 'Linea', '(+ 0.25 (* (- %s 0.25) %s))' % (V('LineaMax'), V('Visible')))
    # M_ScanPlat_SC (MAT 21:38) expone Barra (escalar: el BP la calcula) y BarraY; no tiene Progreso ni Visible.
    # Barra = (Progreso > 0) * (1 - Hecho) * Visible = la compuerta del LEEME. La gaussiana en Y (exp(-((Y - BarraY)/1,4)^2))
    # tiene que ir en el material con P.y: pedido a MAT por el director (si no, la barra ilumina el plano entero, sin recorrerlo).
    s += mat('Plat', 'Barra', '(* (select (> %s 0.0) 1.0 0.0) (* (- 1.0 %s) %s))' % (V('ScanT'), V('Hecho'), V('Visible')))
    s += mat('Plat', 'BarraY', '_by')
    s += mat('Plat', 'Hecho', V('Hecho'))
    s += mat('Plat', 'Destello', V('Destello'))
    s += mat('Aros', 'Hundido', V('Hundido'))
    for k in range(4):
        s += mat('Aros', 'Edad%d' % k, V('Edad%d' % k))
        s += mat('Aros', 'Fuerza%d' % k, '(* %s %s)' % (V('Fuerza%d' % k), V('ArosBrillo')))   # TK-46: ArosBrillo (perilla)
    s += '  (Rendering|SetVisibility (Variables|Default|GetAros) (or (or (> %s 0.0) (> %s 0.0)) (or (> %s 0.0) (> %s 0.0)))))' % tuple(V('Fuerza%d' % k) for k in range(4))
    return s

def partes():
    # ScanTick(Dt) = orquestador; ScanEstado(Dt), ScanAros(Dt), ScanMat() = cuerpos. Cada variable y cada parametro tiene UN escritor.
    # (escribir ~7000 caracteres de una vez es el riesgo del OrbAnim de 188 s: se parte en grafos chicos)
    NL = chr(10)
    body = scan_tick()
    head, rest = body.split('  (CallFunction|ScanManos)' + NL, 1)
    est, rest = rest.split('@@AROS@@', 1)
    aros, rest = rest.split('@@REARME@@', 1)
    rearme, matp = rest.split('@@MAT@@', 1)
    dt = '  (bind _dt %s)' % mn('Dt', 0.05) + NL
    q = ('  (bind _q (* 2.0 %s))' % clamp('(/ %s 3.6)' % V('ScanT'), 0.0, 1.0) + NL +
         '  (bind _by (select (< _q 1.0) (- %s (* %s _q)) (+ (neg %s) (* %s (- _q 1.0)))))' % (ZW, 2 * ZW, ZW, 2 * ZW) + NL)
    f_est = '(fn ScanEstado (Dt)' + NL + dt + est + rearme.rstrip(NL) + ')'
    f_aros = '(fn ScanAros (Dt)' + NL + dt + aros.rstrip(NL) + ')'
    f_mat = '(fn ScanMat ()' + NL + q + matp
    f_tick = NL.join(['(fn ScanTick (Dt)', '  (CallFunction|ScanManos)', '  (CallFunction|ScanHapR :Dt Dt)', '  (CallFunction|ScanHapL :Dt Dt)', '  (CallFunction|ScanEstado :Dt Dt)',
                      '  (CallFunction|ScanAros :Dt Dt)', '  (CallFunction|ScanMat))'])
    return {'ScanHapR': (scan_hap('R'), [('Dt', 'float')]), 'ScanHapL': (scan_hap('L'), [('Dt', 'float')]), 'ScanEstado': (f_est, [('Dt', 'float')]), 'ScanAros': (f_aros, [('Dt', 'float')]), 'ScanMat': (f_mat, []), 'ScanTick': (f_tick, [('Dt', 'float')])}

def visor_tick():
    # = TK-44 + la retencion de la Fase 1 mientras Visible > 0 (ScanTick es el unico escritor de Visible)
    from tk44_visor_gen import visor_tick as v44
    s = v44()
    head = '(fn VisorTick (Dt)\n'
    return head + '  (if (and (== %s 1) (> %s 0.0)) %s)\n' % (V('Fase'), V('Visible'), S('TF', 0.0)) + s[len(head):]

VARS = ([['NManos', 'int'], ['ManosMin', 'int'], ['On', 'bool'], ['Done', 'int'], ['AroSig', 'int']] +
        [[n, 'bool'] for n in ['DentroR', 'DentroL', 'PrevR', 'PrevL', 'HoldR', 'HoldL', 'PruebaManos']] +
        [['HapTR', 'float'], ['HapTL', 'float'], ['ZonaMargen', 'float'], ['HundidoMax', 'float'], ['ArosBrillo', 'float']] +
        [[n, 'float'] for n in ['Despierto', 'Visible', 'Hundido', 'HundV', 'Destello', 'Hecho', 'ScanT', 'AroT', 'AroReq', 'AroPendT',
                                'LineaMax', 'ZonaX', 'ZonaYMin', 'ZonaYMax', 'ZonaZMin', 'ZonaZMax']] +
        [['Edad%d' % k, 'float'] for k in range(4)] + [['Fuerza%d' % k, 'float'] for k in range(4)])
# objeto: el efecto de pulso de la Obra (BP_SeqRig_SC.HapticEffect)
OBJS = [['HapticEfecto', '/Script/Engine.HapticFeedbackEffect_Base', '/Game/XRFramework/Haptics/GrabHapticEffect.GrabHapticEffect']]
# perillas (instance-editable) y sus valores por defecto en el CDO; AroT y LineaMax arrancan armados
DEFAULTS = {'ManosMin': 2, 'ZonaX': 24.0, 'ZonaYMin': -17.0, 'ZonaYMax': 15.0, 'ZonaZMin': -3.0, 'ZonaZMax': 8.0, 'AroT': 0.9, 'LineaMax': 0.35, 'ZonaMargen': 2.0, 'HundidoMax': 1.2, 'ArosBrillo': 2.5}
EDITABLES = ['HundidoMax', 'ArosBrillo', 'PruebaManos', 'ZonaMargen', 'ManosMin', 'ZonaX', 'ZonaYMin', 'ZonaYMax', 'ZonaZMin', 'ZonaZMax']

if __name__ == '__main__':
    F = {'ScanManos': (scan_manos(), [])}
    F.update(partes())
    F['VisorTick'] = (visor_tick(), [('Dt', 'float')])
    bad = {n: (c.count('('), c.count(')')) for n, (c, _) in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': [[n, c, ps] for n, (c, ps) in F.items()], 'vars': VARS, 'objs': OBJS, 'defaults': DEFAULTS, 'editables': EDITABLES},
              open('../../out/tk45_dsl.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('desbalanceadas', bad, {n: len(c) for n, (c, _) in F.items()})
