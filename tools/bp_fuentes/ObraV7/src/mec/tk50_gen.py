# tk50_gen.py (MEC 00:55) · TK-50d: Hang2 en la galeria. Genera out/tk50_dsl.json (no toca el editor).
# BP_Hang2Galeria_SC (Actor): Piedra (SK_Hang2_SC) + Boton0..8 (SM_Hang2_Boton_i_SC) colocados con centro_esfera_cm y
# MakeRotFromZX(eje_Z, eje_X) de piezas.json (la rotacion se calcula ACA, con las formulas de Unreal, y va como valor fijo).
#
# SONIDO = el del hang de hoy, sin inventar: BP_Harp_SC (Mechanics/Harp) en modo hang (InstrumentType 1, SoundIndex 3 =
#   sintesis modal Re Kurd, HangSteps [0,7,8,10,12,14,15,17,19] sobre RootNote 50 = las 9 notas de Hang2). Igual que la voz
#   del eco de Attracting (BP_AttractWorld_SC.Voice = BP_Harp_SC_C_1 oculta, HapticScale 0, tocada con Pluck(I, Speed, Right)
#   desde afuera): una instancia OCULTA de BP_Harp_SC en el nivel, referenciada en la perilla Voz. No se modifica BP_Harp_SC.
#   Al brotar el boton i suena Pluck(voz_i, VozSpeed, true); VozSpeed = 0,3 * VelFull (140) = 42 => velocidad 0,3.
#
# Un escritor por estado:
#   H2Tick(Dt) = UNICO escritor de Fase/T/PrevT y de las tomas de la piedra. Fases: 0 entrada (2,93 s; toma de armado al
#     entrar) -> 1 quieta (Quieta s; sin Ciclo se queda) -> 2 salida (los botones al reves, 1,25x mas rapido, 1,304 s;
#     despues la toma de desarmado de la piedra, 1,2 s => 2,504 s) -> 3 pausa (1 s) -> 0.
#   H2B<i>() = UNICO escritor de la escala del Boton i, del CPD i de la piedra (saturate(3p)), de su nota (una vez por
#     entrada, al cruzar el inicio de su ventana: PrevT < s_i <= T) y de Env i (CPD 0 del boton: 1 al sonar, cae con EnvTau).
#   Contrato de MAT (01:05): boton CPD 0 Env · 1 Symp · 2 Press · 3-5 Hit · 6-8 Rip (-1 = apagado); piedra CPD 0..8 = brote.
#   La piedra SK se reexporta (5 UV): la ruta y la toma se leen en el turno, cuando Mesh 3D la entregue.
# Marcadores: <PLAY>, <SETRELSCL>, <CPD> (SetCustomPrimitiveDataFloat), <PLUCK> (Class|BPHarpSC|Pluck).
import json, math
NL = chr(10)
PZ = json.load(open('../../../ParaImportar/Hang2/piezas.json', encoding='utf-8'))
BOT = PZ['botones']
RE_KURD = ['D3', 'A3', 'A#3', 'C4', 'D4', 'E4', 'F4', 'G4', 'A4']   # HangSteps del hang de hoy (Bb3 = A#3)
def S(n, x): return '(Variables|Default|Set%s %s)' % (n, x)
def P(n): return '(Variables|Default|Get%s)' % n
def cl(x): return '(Math|Float|Clamp(Float) %s 0.0 1.0)' % x
def back(qv, k): return '(+ 1.0 (+ (* %s (* %s (* %s %s))) (* %s (* %s %s))))' % (round(k + 1, 4), qv, qv, qv, k, qv, qv)

# ---- MakeRotFromZX con las formulas de Unreal (FRotationMatrix::MakeFromZX + FMatrix::Rotator)
def norm(v):
    l = math.sqrt(sum(c * c for c in v)); return [c / l for c in v]
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def rot_from_zx(z, x):
    Z = norm(z); X0 = norm(x)
    Y = norm(cross(Z, X0)); X = cross(Y, Z)
    pitch = math.degrees(math.atan2(X[2], math.sqrt(X[0] ** 2 + X[1] ** 2))); yaw = math.degrees(math.atan2(X[1], X[0]))
    sy, cy = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    SY = [-sy, cy, 0.0]
    roll = math.degrees(math.atan2(dot(Z, SY), dot(Y, SY)))
    return pitch, yaw, roll, (X, Y, Z)
def check(p, y, r, axes):
    SP, CP = math.sin(math.radians(p)), math.cos(math.radians(p)); SY_, CY = math.sin(math.radians(y)), math.cos(math.radians(y))
    SR, CR = math.sin(math.radians(r)), math.cos(math.radians(r))
    Xm = [CP * CY, CP * SY_, SP]; Zm = [-(CR * SP * CY + SR * SY_), CY * SR - CR * SP * SY_, CR * CP]
    return max(abs(a - b) for a, b in zip(Xm + Zm, axes[0] + axes[2]))

def boton(i):
    b = BOT[i]; s0, s1 = b['brote_s']
    a0, a1 = round((2.93 - s1) / 1.25, 4), round((2.93 - s0) / 1.25, 4)    # salida: al reves, 1,25x
    f, t, pt = P('Fase'), P('T'), P('PrevT')
    p = ('(select (== {f} 0) {e} (select (== {f} 1) 1.0 (select (== {f} 2) (- 1.0 {x}) 0.0)))'
         .format(f=f, e=cl('(/ (- %s %s) %s)' % (t, s0, round(s1 - s0, 4))), x=cl('(/ (- %s %s) %s)' % (t, a0, round(a1 - a0, 4)))))
    voz = RE_KURD.index(b['nota'].replace('Bb', 'A#')) if b['nota'].replace('Bb', 'A#') in RE_KURD else i
    return NL.join([
        '(fn H2B%d ()' % i,
        '  (bind _q (- %s 1.0))' % p,
        '  (bind _s (Math|Float|Max(Float) %s 0.0001))' % back('_q', 1.6),
        '  (<SETRELSCL> %s (Math|Vector|MakeVector _s _s _s))' % P('Boton%d' % i),
        '  (<CPD> %s %d %s)' % (P('Piedra'), i, cl('(* 3.0 (+ _q 1.0))')),
        # Env (CPD 0 del boton, contrato de MAT): 1 al sonar su nota, despues cae como la nota (Env *= 1 - dt/EnvTau)
        '  (bind _d (Math|Float|Clamp(Float) (- %s %s) 0.0 0.1))' % (t, pt),
        '  ' + S('Env%d' % i, '(* %s (Math|Float|Max(Float) 0.0 (- 1.0 (/ _d %s))))' % (P('Env%d' % i), P('EnvTau'))),
        '  (if (and %s (and (== %s 0) (and (< %s %s) (>= %s %s))))' % (P('Sonar'), f, pt, s0, t, s0),
        '    (<PLUCK> :self %s :I %d :Speed %s :Right true)' % (P('Voz'), voz, P('VozSpeed')),
        '    ' + S('Env%d' % i, 1.0) + ')',
        '  (<CPD> %s 0 %s))' % (P('Boton%d' % i), P('Env%d' % i))])

def h2tick():
    f, t = P('Fase'), P('T')
    dur = '(select (== {f} 0) 2.93 (select (== {f} 1) {q} (select (== {f} 2) 2.504 1.0)))'.format(f=f, q=P('Quieta'))
    # TK-54a: la voz (BP_Harp_SC) NO debe tickear: su CtrlTick monta los mandos viejos (BP_QuestCtrl_SC) en los grips y
    # esconde las manos (ConcealHands). Receta de la gotcha 635, copiada de la voz de la ameba de Attracting: prerrequisito
    # (en H2Init) + apagado de su Tick en CADA cuadro, antes de su turno. Pluck se puede llamar igual sin su Tick.
    lines = ['(fn H2Tick (Dt)',
             '  (Actor|Tick|SetActorTickEnabled %s false)' % P('Voz'),
             '  ' + S('PrevT', t),
             '  ' + S('T', '(+ %s Dt)' % t),
             # en la salida, la piedra se desarma cuando ya se fueron los botones (1,304 s)
             '  (if (and (== %s 2) (and (< %s 1.304) (>= %s 1.304))) (<PLAY> %s %s false))' % (f, P('PrevT'), t, P('Piedra'), P('AnimDesarmar')),
             '  (if (and (>= %s %s) (or %s (!= %s 1)))' % (t, dur, P('Ciclo'), f),
             '    ' + S('PrevT', -1.0), '    ' + S('T', 0.0),
             '    ' + S('Fase', '(select (== %s 3) 0 (+ %s 1))' % (f, f)),
             '    (if (== %s 0) (<PLAY> %s %s false)))' % (f, P('Piedra'), P('AnimArmar'))]
    lines += ['  (CallFunction|H2B%d)' % i for i in range(9)]
    lines[-1] += ')'
    return NL.join(lines)

def h2init():
    # contrato de MAT: en cada boton Rip0..2 (CPD 6..8) = -1 (apagados); Press/Hit/Symp quedan en 0. H2Init es su unico escritor.
    rip = ['  (<CPD> %s %d -1.0)' % (P('Boton%d' % i), k) for i in range(9) for k in (6, 7, 8)]
    return NL.join(['(fn H2Init ()', '  (Actor|Tick|AddTickPrerequisiteActor %s self)' % P('Voz'), '  (Actor|Tick|SetActorTickEnabled %s false)' % P('Voz'), '  ' + S('Fase', 0), '  ' + S('T', 0.0), '  ' + S('PrevT', -1.0)] + rip +
                   ['  (<PLAY> %s %s false))' % (P('Piedra'), P('AnimArmar'))])

if __name__ == '__main__':
    comps, peor = [], 0.0
    for i, b in enumerate(BOT):
        pr, yw, rl, axes = rot_from_zx(b['eje_Z'], b['eje_X'])
        peor = max(peor, check(pr, yw, rl, axes))
        comps.append({'n': 'Boton%d' % i, 'malla': b['asset'], 'loc': b['centro_esfera_cm'], 'rot': [round(pr, 4), round(yw, 4), round(rl, 4)],
                      'nota': b['nota'], 'brote_s': b['brote_s']})
    F = {'H2B%d' % i: boton(i) for i in range(9)}
    F['H2Tick'] = h2tick(); F['H2Init'] = h2init()
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    VARS = [['Fase', 'int'], ['T', 'float'], ['PrevT', 'float'], ['Ciclo', 'bool'], ['Quieta', 'float'], ['Sonar', 'bool'], ['VozSpeed', 'float'], ['EnvTau', 'float']] + [['Env%d' % i, 'float'] for i in range(9)]
    OBJS = [['Voz', '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC.BP_Harp_SC_C'],
            ['AnimArmar', '/Script/Engine.AnimSequence'], ['AnimDesarmar', '/Script/Engine.AnimSequence']]
    json.dump({'funcs': F, 'params': {'H2Tick': 'Dt'}, 'vars': VARS, 'objs': OBJS, 'botones': comps,
               'editables': ['Ciclo', 'Quieta', 'Sonar', 'VozSpeed', 'EnvTau', 'Voz', 'AnimArmar', 'AnimDesarmar'],
               'defaults': {'Ciclo': True, 'Quieta': 4.0, 'Sonar': True, 'VozSpeed': 42.0, 'EnvTau': 1.2},
               'colocar': {'loc': [30.0, 70.0, 65.0], 'yaw': 145.0, 'tilt': 15.0,
                           'nota': 'a la derecha del usuario (UE +Y = derecha), al lado de la paleta (45,30,90) sin tocarla; '
                                   '+Y local de la piedra hacia el usuario; inclinado 15 grados hacia el (como HangRot del hang de hoy)'},
               'voz': {'clase': '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC', 'InstrumentType': 1, 'SoundIndex': 3,
                       'HapticScale': 0.0, 'oculta': True, 'loc': [0.0, 0.0, -1000.0],
                       'nota': 'lejos y oculta: sus pads invisibles quedan fuera del alcance de las manos (no hay toques sueltos)'}},
              open('../../out/tk50_dsl.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('desbalanceadas', bad, 'peor error de MakeRotFromZX', round(peor, 6), {n: len(c) for n, c in F.items()})
    for c in comps: print(c['n'], c['nota'], c['loc'], c['rot'])
