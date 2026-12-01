# tk72_llegada_gen.py (MEC) · TK-72: la llegada al Hall en la galeria (Test_V7Objetos), COPIA de la Obra:
#   BP_HallFog_SC (esfera x12 pegada a la camara, M_HallFog_SC, CTop/CHor noche, Amount con FInterpEaseInOut 2)
#   + HallTickWalk (perfil trapecio: acelera Acel, frena Freno con desaceleracion constante) moviendo el PAWN con
#   SetActorLocation (teleport), como HallWalk. Nada de la Obra se toca: todo vive en BP_GaleriaHall4_SC.
# TK-72b (Beltran en VR Preview): parada afuera 2 m mas atras (Umbral 923), la puerta solo al parar, primera caminata
#   mas larga (Desde 2261, Viaje 13 s) y el negro mas lento (Negro 2, Fundido 8). Velo con TranslucencySortPriority 100.
# Recorrido (coordenadas del Hall4; el asiento = el PlayerStart = (0, 539)): desde (0, 2500) -> umbral (0, 1262) en
#   LlegadaViaje 9 s (LEEME Hall4); la puerta empieza a abrirse al 45 % (LlegadaPuerta) y H4Puerta la corre 325 cm en 1,9 s;
#   pausa frente a la puerta (LlegadaPausa 1 s, el paso 6 de la V7); entra hasta el asiento en LlegadaEntrar 7 s (paso 9 de
#   la Obra) y cierra la puerta (paso 11). Las distancias van como offsets desde el asiento sobre el eje +Y del Hall4
#   (= GetActorRightVector del actor): LlegadaDesde 1961, LlegadaUmbral 723.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'out')


def G(n):  # las perillas Llegada* estan en la categoria 'Llegada' (cambia la ruta del getter)
    return '(Variables|%s|Get%s)' % ('Llegada' if (n.startswith('Llegada') or n.startswith('Punto')) else 'Default', n)


def S(n, v):
    return '(Variables|Default|Set%s %s)' % (n, v)


def tramo(k, A, B, dur):
    T = G('LlT')
    s = ('(bind _s{k} (select (< _u{k} _a{k}) (/ (* _v{k} (* _u{k} _u{k})) (* 2.0 _a{k})) '
         '(select (> _u{k} (- 1.0 _b{k})) (- 1.0 (/ (* _v{k} (* _q{k} _q{k})) (* 2.0 _b{k}))) (* _v{k} (- _u{k} (* 0.5 _a{k}))))))').format(k=k)
    mv = ('(Transformation|SetActorLocation :self {p} :NewLocation (Math|Vector|MakeVector '
          '(+ (.x _A{k}) (* (- (.x _B{k}) (.x _A{k})) _s{k})) (+ (.y _A{k}) (* (- (.y _B{k}) (.y _A{k})) _s{k})) '
          '(+ (.z _A{k}) (* (- (.z _B{k}) (.z _A{k})) _s{k}))) :bSweep false :bTeleport true)').format(k=k, p=G('LlPawn'))
    return [
        '(bind _d%s (Math|Float|Max(Float) %s 0.1))' % (k, dur),
        '(bind _u%s (Math|Float|Clamp(Float) (/ %s _d%s) :Min 0.0 :Max 1.0))' % (k, T, k),
        '(bind _a%s (Math|Float|Clamp(Float) (/ %s _d%s) :Min 0.01 :Max 0.45))' % (k, G('LlegadaAcel'), k),
        '(bind _b%s (Math|Float|Clamp(Float) (/ %s _d%s) :Min 0.01 :Max 0.45))' % (k, G('LlegadaFreno'), k),
        '(bind _v%s (/ 1.0 (- 1.0 (* 0.5 (+ _a%s _b%s)))))' % (k, k, k),
        '(bind _q%s (- 1.0 _u%s))' % (k, k),
        s,
        '(bind _A%s %s)' % (k, A), '(bind _B%s %s)' % (k, B),
        mv]


def ind(lines, n):
    return ['  ' * n + l for l in lines]


def off(name):
    return '(Math|Vector|MakeVector (+ (.x _c) (* (.x _r) {d})) (+ (.y _c) (* (.y _r) {d})) (.z _c))'.format(d=G(name))


L = ['(fn H4Llegada (Dt)', '  (if %s' % G('LlegadaAlPlay')]
# fase 0 (TK-72c): negro; espera al pawn y a los 3 puntos del nivel (TargetPoints Llegada_Inicio / _Parada / _Asiento, perillas
#   PuntoInicio / PuntoParada / PuntoAsiento de la instancia): XY de cada punto, Z la del pawn (la altura sale del PlayerStart).
def pt(n):
    return '(Math|Vector|MakeVector (.x (Transformation|GetActorLocation :self {a})) (.y (Transformation|GetActorLocation :self {a})) (.z _p))'.format(a=G(n))
body = [S('LlPawn', '(Game|GetPlayerPawn 0)'),
        '(bind _p (Transformation|GetActorLocation :self %s))' % G('LlPawn'),
        S('LlC', pt('PuntoAsiento')), S('LlA', pt('PuntoInicio')), S('LlB', pt('PuntoParada')),
        '(Transformation|SetActorLocation :self %s :NewLocation %s :bSweep false :bTeleport true)' % (G('LlPawn'), G('LlA')),
        S('LlT', 0.0), S('PuertaMeta', 0.0), S('LlFase', 1)]
inner = body
for v in ['PuntoAsiento', 'PuntoParada', 'PuntoInicio']:
    inner = ['(Utilities|IsValid %s' % G(v), '  (:"Is Valid"'] + ind(inner, 2) + ['  )', '  (:"Is Not Valid"))']
inner = ['(Utilities|IsValid (Game|GetPlayerPawn 0)', '  (:"Is Valid"'] + ind(inner, 2) + ['  )', '  (:"Is Not Valid"))']
VELO_PREP = ['(Components|StaticMesh|SetStaticMesh %s %s)' % (G('Velo'), G('VeloMalla')),
             '(Rendering|Material|SetMaterial %s 0 %s)' % (G('Velo'), G('VeloMat')),
             '(Transformation|SetWorldScale3D %s (Math|Vector|MakeVector 2.5 2.5 2.5))' % G('Velo'),
             '(Rendering|SetTranslucentSortPriority %s 100)' % G('Velo'),
             '(Collision|SetCollisionEnabled %s)' % G('Velo'),
             '(Rendering|Material|SetColorParameterValueOnMaterials %s "CTop" (Utilities|Struct|MakeLinearColor 0.0 0.0 0.0 1.0))' % G('Velo'),
             '(Rendering|Material|SetColorParameterValueOnMaterials %s "CHor" (Utilities|Struct|MakeLinearColor 0.0 0.0 0.0 1.0))' % G('Velo')]
L += ind(['(if (== %s 0)' % G('LlFase'), '  ' + S('VeloA', 1.0)] + ind(VELO_PREP, 1) + ind(inner, 1), 2)
L[-1] = L[-1] + ')'
# fase 1: afuera hasta el umbral; el negro se abre; la puerta al 45 %
L += ind(['(if (== %s 1)' % G('LlFase'),
          '  ' + S('LlT', '(+ %s Dt)' % G('LlT'))] +
         ind(tramo('1', G('LlA'), G('LlB'), G('LlegadaViaje')), 1) +
         ['  ' + S('VeloA', '(- 1.0 (Math|Float|Clamp(Float) (/ (- %s %s) (Math|Float|Max(Float) %s 0.1)) :Min 0.0 :Max 1.0))' % (G('LlT'), G('LlegadaNegro'), G('LlegadaFundido'))),
          '  (if (>= %s %s) %s %s %s (Rendering|SetVisibility %s false)))' % (G('LlT'), G('LlegadaViaje'), S('LlT', 0.0), S('LlFase', 2), S('VeloA', 0.0), G('Velo'))], 2)
# fase 2 (TK-72b): parados afuera; la puerta se abre RECIEN aca, a LlegadaPuerta s de frenar, y a LlegadaPausa s de que
#   empieza a abrirse arranca el avance (la aceleracion de 2,5 s hace que se mueva de verdad con la puerta ya abierta)
L += ind(['(if (== %s 2)' % G('LlFase'),
          '  ' + S('LlT', '(+ %s Dt)' % G('LlT')),
          '  (if (>= %s %s) %s)' % (G('LlT'), G('LlegadaPuerta'), S('PuertaMeta', 1.0)),
          '  (if (>= %s (+ %s %s)) %s %s))' % (G('LlT'), G('LlegadaPuerta'), G('LlegadaPausa'), S('LlT', 0.0), S('LlFase', 3))], 2)
# fase 3: adentro hasta el asiento con frenada fisica; al llegar cierra la puerta
L += ind(['(if (== %s 3)' % G('LlFase'),
          '  ' + S('LlT', '(+ %s Dt)' % G('LlT'))] +
         ind(tramo('3', G('LlB'), G('LlC'), G('LlegadaEntrar')), 1) +
         ['  (if (>= %s %s) %s %s))' % (G('LlT'), G('LlegadaEntrar'), S('LlFase', 4), S('PuertaMeta', 0.0))], 2)
# el negro (TK-72c): el fundido de camara NO se ve en el preview movil (Android Generic XR, sin postproceso) ni en el Quest
#   -> velo = esfera x2,5 (r 1,25 m: tapa el piso, deja ver las manos) pegada a la camara (M_HallFog_SC) pero NEGRO PURO (CTop = CHor = 0), TranslucencySortPriority 100 (tapa
#   todo lo translucido) y OCULTA del todo en cuanto termina el primer tramo (fase >= 2 no la vuelve a tocar). Malla, material y
#   escala se ponen en runtime (perillas VeloMalla/VeloMat): no dependen de lo que tenga el componente en la instancia.
L += ind(['(bind _e (Math|Float|FInterpEaseInOut 0.0 1.0 %s 2.0))' % G('VeloA'),
          '(if (< %s 2)' % G('LlFase'),
          '  (Transformation|SetWorldLocation %s (Camera|GetCameraLocation (Game|GetPlayerCameraManager 0)))' % G('Velo'),
          '  (Rendering|Material|SetScalarParameterValueOnMaterials %s "Amount" _e)' % G('Velo'),
          '  (Rendering|SetVisibility %s (> _e 0.001)))))' % G('Velo')], 2)
LLEGADA = '\n'.join(L)

d = json.load(open(os.path.join(OUT, 'tk64_dsl.json')))
PUERTA = d['funcs']['H4Puerta'].replace('<SETRELLOC>', 'Transformation|SetRelativeLocation')
old = ' 0.0))) 0.0))'
assert PUERTA.count(old) == 1
PUERTA = PUERTA.replace(old, ' 0.0))) %s))' % G('PuertaA'))
PUERTA = PUERTA.replace('  (bind _s', '  %s\n  (bind _s' % S('PuertaA', '(Math|Interpolation|FInterptoConstant %s %s Dt 0.5263)' % (G('PuertaA'), G('PuertaMeta'))), 1)
TICK = '\n'.join(['(fn H4Tick (Dt)', '  (CallFunction|H4Base Dt)', '  (CallFunction|H4Llegada Dt)', '  (CallFunction|H4Puerta Dt)', '  (CallFunction|H4Portal Dt))'])
json.dump({'H4Llegada': LLEGADA, 'H4Puerta': PUERTA, 'H4Tick': TICK}, open(os.path.join(OUT, 'tk72_dsl.json'), 'w'), indent=1)
print(LLEGADA)
print(PUERTA)
for k, v in [('L', LLEGADA), ('P', PUERTA), ('T', TICK)]:
    print(k, v.count('('), v.count(')'))
