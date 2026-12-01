# tk64_gen.py (MEC 10:40) · TK-64c: galeria del Hall4 + Portal3 + base nueva animada. Genera out/tk64_dsl.json (sin editor).
# BP NUEVO BP_GaleriaHall4_SC (no se toca BP_GaleriaHall3_SC: su instancia queda OCULTA y sigue apagando la colision de los
# mandos viejos en su H4Init, que es el unico escritor de eso). Mismo esquema que TK-49 (un escritor por estado):
#   H4Base(Dt)  = UNICO escritor de BaseFase/BaseT y de las tomas de la base (SK_Hall4_Base_SC):
#                  0 Aparece (1,4 s) -> 1 Bucle en loop (BaseQuieta, 24 s = una vuelta completa; sin BaseCiclo se queda en el
#                  bucle para siempre) -> 2 Desaparece (1,4 s) -> 3 pausa (BasePausa) -> 0.
#   H4Puerta(Dt) = UNICO escritor de la hoja: X = 325 * smoothstep en 1,9 s (LEEME Hall4), cerrada en (0, 995, 180).
#   H4Portal(Dt) = UNICO escritor del Portal3: A_Portal3_Armado_SC 2,2 s -> quieto -> A_Portal3_Desarmado_SC 1,76 s -> 1 s;
#                  Brillo 0,12 * avance del cuenco (b = saturate((u - 0,1)/0,74), u = t/2,2), 0,12 quieto, baja al desarmar.
# Nombres H4* (no Gal*): con la variable GaleriaVieja (clase BP_GaleriaHall3_SC) el DSL resolvia CallFunction|GalBase a la
#   funcion homonima de la galeria vieja (colision de nombres, memoria dsl-colision-nombres-funcion).
# Colocacion: el usuario del Hall4 (0, 539, 0), que mira a -Y, cae en el PlayerStart (0, 0, 2) que mira a +X: actor en
#   (539, 0, 0) con yaw 90  =>  W = (539 - y_H, x_H, z_H). Portal (0,-210,180) -> W(749, 0, 180); base -> W(539, 0, 0);
#   plataforma de escaneo (0, 507, 113) -> W(32, 0, 113); Alma (0, 0, 180) -> W(539, 0, 180).
import json
NL = chr(10)
PLAY = 'Components|Animation|PlayAnimation'
def S(n, x): return '(Variables|Default|Set%s %s)' % (n, x)
def P(n): return '(Variables|Default|Get%s)' % n
def cl(x): return '(Math|Float|Clamp(Float) %s 0.0 1.0)' % x
def vec(x, y, z): return '(Math|Vector|MakeVector %s %s %s)' % (x, y, z)

def ciclo(pref, durs):
    f, t, c = P(pref + 'Fase'), P(pref + 'T'), P(pref + 'Ciclo')
    dur = '(select (== {f} 0) {a} (select (== {f} 1) {b} (select (== {f} 2) {c2} {d})))'.format(f=f, a=durs[0], b=durs[1], c2=durs[2], d=durs[3])
    return f, t, c, dur

def gal_base():
    f, t, c, dur = ciclo('Base', [1.4, P('BaseQuieta'), 1.4, P('BasePausa')])
    return NL.join([
        '(fn H4Base (Dt)',
        '  ' + S('BaseT', '(+ %s Dt)' % t),
        '  (if (and (>= %s %s) (or %s (!= %s 1)))' % (t, dur, c, f),
        '    ' + S('BaseT', 0.0),
        '    ' + S('BaseFase', '(select (== %s 3) 0 (+ %s 1))' % (f, f)),
        '    (if (== %s 0) (%s %s %s false))' % (f, PLAY, P('Base'), P('AnimBaseAparece')),
        '    (if (== %s 1) (%s %s %s true))' % (f, PLAY, P('Base'), P('AnimBaseBucle')),       # true = en loop
        '    (if (== %s 2) (%s %s %s false))' % (f, PLAY, P('Base'), P('AnimBaseDesaparece')),
        '    (if (== %s 3) (Rendering|SetVisibility %s false))' % (f, P('Base')),
        '    (if (== %s 0) (Rendering|SetVisibility %s true))))' % (f, P('Base'))])

def gal_puerta():
    f, t, c, dur = ciclo('Puerta', [1.9, P('PuertaQuieta'), 1.9, P('PuertaQuieta')])
    s = '(select {c} (select (== {f} 0) {a} (select (== {f} 1) 1.0 (select (== {f} 2) (- 1.0 {a}) 0.0))) 0.0)'.format(c=c, f=f, a=cl('(/ %s 1.9)' % t))
    return NL.join([
        '(fn H4Puerta (Dt)',
        '  ' + S('PuertaT', '(+ %s Dt)' % t),
        '  (if (and %s (>= %s %s)) %s %s)' % (c, t, dur, S('PuertaT', 0.0), S('PuertaFase', '(select (== %s 3) 0 (+ %s 1))' % (f, f))),
        '  (bind _s %s)' % s,
        '  (<SETRELLOC> %s %s))' % (P('Hoja'), vec('(* 325.0 (* (* _s _s) (- 3.0 (* 2.0 _s))))', 995.0, 180.0))])

def gal_portal():
    f, t, c, dur = ciclo('Portal', [2.2, P('PortalQuieta'), 1.76, 1.0])
    # cuenco del Portal3: b = saturate((t/2,2 - 0,1)/0,74) = saturate((t - 0,22)/1,628); al desarmar 1,25x: al reves en 1,76 s
    brillo = '(select (== {f} 0) (* 0.12 {a}) (select (== {f} 1) 0.12 (select (== {f} 2) (* 0.12 (- 1.0 {b})) 0.0)))'.format(
        f=f, a=cl('(/ (- %s 0.22) 1.628)' % t), b=cl('(/ %s 1.3024)' % t))
    return NL.join([
        '(fn H4Portal (Dt)',
        '  ' + S('PortalT', '(+ %s Dt)' % t),
        '  (if (and (>= %s %s) (or %s (!= %s 1)))' % (t, dur, c, f),
        '    ' + S('PortalT', 0.0),
        '    ' + S('PortalFase', '(select (== %s 3) 0 (+ %s 1))' % (f, f)),
        '    (if (== %s 0) (%s %s %s false))' % (f, PLAY, P('Portal'), P('AnimPortalArmar')),
        '    (if (== %s 2) (%s %s %s false)))' % (f, PLAY, P('Portal'), P('AnimPortalDesarmar')),
        '  (Rendering|Material|SetScalarParameterValueonMaterials %s "Brillo" %s))' % (P('Portal'), brillo)])

def gal_init():
    return NL.join([
        '(fn H4Init ()',
        '  ' + S('PortalFase', 0), '  ' + S('PortalT', 0.0), '  ' + S('BaseFase', 0), '  ' + S('BaseT', 0.0),
        '  (%s %s %s false)' % (PLAY, P('Portal'), P('AnimPortalArmar')),
        '  (%s %s %s false)' % (PLAY, P('Base'), P('AnimBaseAparece')),
        # TK-64d: se borro la galeria Hall3 del nivel (orden de Beltran). Lo que ella hacia y sigue haciendo falta pasa aca:
        # los 4 BP_QuestCtrl_SC viejos de exhibicion (ocultos) sin colision. Unico escritor de eso: H4Init.
        '  (for _a (Actor|GetAllActorsOfClass "/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C")',
        '    (Collision|SetActorEnableCollision _a false)))'])

TICK = NL.join(['(fn H4Tick (Dt)', '  (CallFunction|H4Base :Dt Dt)', '  (CallFunction|H4Puerta :Dt Dt)', '  (CallFunction|H4Portal :Dt Dt))'])
VARS = [['BaseFase', 'int'], ['BaseT', 'float'], ['BaseCiclo', 'bool'], ['BaseQuieta', 'float'], ['BasePausa', 'float'],
        ['PuertaFase', 'int'], ['PuertaT', 'float'], ['PuertaCiclo', 'bool'], ['PuertaQuieta', 'float'],
        ['PortalFase', 'int'], ['PortalT', 'float'], ['PortalCiclo', 'bool'], ['PortalQuieta', 'float']]
M = '/Game/SoulCharger/ObraV7/Modelos/'
OBJS = [['AnimPortalArmar', '/Script/Engine.AnimSequence', M + 'Portal3/A_Portal3_Armado_SC.A_Portal3_Armado_SC'],
        ['AnimPortalDesarmar', '/Script/Engine.AnimSequence', M + 'Portal3/A_Portal3_Desarmado_SC.A_Portal3_Desarmado_SC'],
        ['AnimBaseAparece', '/Script/Engine.AnimSequence', M + 'Hall4/A_Hall4_Base_Aparece_SC.A_Hall4_Base_Aparece_SC'],
        ['AnimBaseBucle', '/Script/Engine.AnimSequence', M + 'Hall4/A_Hall4_Base_Bucle_SC.A_Hall4_Base_Bucle_SC'],
        ['AnimBaseDesaparece', '/Script/Engine.AnimSequence', M + 'Hall4/A_Hall4_Base_Desaparece_SC.A_Hall4_Base_Desaparece_SC']]
EDITABLES = ['BaseCiclo', 'BaseQuieta', 'BasePausa', 'PuertaCiclo', 'PuertaQuieta', 'PortalCiclo', 'PortalQuieta'] + [o[0] for o in OBJS]
DEFAULTS = {'BaseCiclo': True, 'BaseQuieta': 24.0, 'BasePausa': 1.0, 'PuertaCiclo': False, 'PuertaQuieta': 2.0, 'PortalCiclo': True, 'PortalQuieta': 4.0}
# rutas a confirmar en el turno (las importa ART en TK-64a: carpetas Hall4/ y Portal3/ supuestas como Hall3/Portal2)
COMPS = [['Sala', 'StaticMesh', 'Hall4/SM_Hall4_Sala_SC', [0, 0, 0]], ['Exterior', 'StaticMesh', 'Hall4/SM_Hall4_Exterior_SC', [0, 0, 0]],
         ['Base', 'SkeletalMesh', 'Hall4/SK_Hall4_Base_SC', [0, 0, 0]], ['Entrada', 'StaticMesh', 'Hall4/SM_Hall4_Entrada_SC', [0, 0, 0]],
         ['SueloLuz', 'StaticMesh', 'Hall4/SM_Hall4_SueloLuz_SC', [0, 0, 0]], ['Hoja', 'StaticMesh', 'Hall4/SM_Hall4_Hoja_SC', [0, 995, 180]],
         ['Haz', 'StaticMesh', 'Hall4/SM_Hall4_Haz_SC', [0, 0, 0]], ['Portal', 'SkeletalMesh', 'Portal3/SK_Portal3_SC', [0, -210, 180]]]
COLOCAR = {'location': [539.0, 0.0, 0.0], 'yaw': 90.0}
# lo que se mueve en el nivel (ojos de 120 -> 157: +37 en Z; X/Y quedan, el usuario sigue en el PlayerStart)
MOVER = {'PlayerStart_0': {'loc': [0.0, 0.0, 39.0], 'nota': 'cabeza sentada +37 (157): el pawn nace aca; origen de tracking Stage = el piso del pawn'},
         'BP_ScanPlatVisor_SC_C_0': {'loc': [32.0, 0.0, 113.0], 'rot': [0.0, 90.0, 18.5], 'nota': 'posicion del LEEME Hall4 (0,507,113) traducida'},
         'dz_lab': 37.0, 'nota_dz': 'TargetPoints lab_*, Base0..2/BaseLoc0..2 de BP_ObjetosLab_SC, Hang2, BP_BellArt/BioSensorArt/DrawPalette/'
                                    'SaveMelodyArt: +37 en Z; PoseSim de BP_ScanHUDLab_SC: Z 120 -> 157'}

if __name__ == '__main__':
    F = {'H4Base': gal_base(), 'H4Puerta': gal_puerta(), 'H4Portal': gal_portal(), 'H4Init': gal_init(), 'H4Tick': TICK}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': F, 'params': {'H4Base': 'Dt', 'H4Puerta': 'Dt', 'H4Portal': 'Dt', 'H4Tick': 'Dt'}, 'vars': VARS, 'objs': OBJS,
               'editables': EDITABLES, 'defaults': DEFAULTS, 'comps': COMPS, 'colocar': COLOCAR, 'mover': MOVER},
              open('../../out/tk64_dsl.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('desbalanceadas', bad, {n: len(c) for n, c in F.items()})
