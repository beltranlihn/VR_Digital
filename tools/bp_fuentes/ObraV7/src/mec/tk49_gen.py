# tk49_gen.py (MEC 00:20) · TK-49d: galeria del Hall3 en Test_V7Objetos. Genera out/tk49_dsl.json (no toca el editor).
# BP_GaleriaHall3_SC (Actor): las 7 piezas del Hall3 + el Portal2 como COMPONENTES, en coordenadas del Hall (origen = centro
# del piso del Hall, como las mallas). Colocacion: el punto sentado del Hall (0, 260, 0), que mira a -Y, cae sobre el
# PlayerStart del lab (0, 0, 2), que mira a +X: actor en (260, 0, 0) con yaw 90 (H(0,-1) -> W(1,0); H(0,260) -> W(0,0)).
# Piso del Hall en Z = 0 = el piso del lab. Nada de lo que ya esta en el nivel se mueve.
# Portal H(0,-440,145) -> W(700, 0, 145) · Base H(0,0,0) -> W(260,0,0) · Puerta H(0,840,210) -> W(-580,0,210).
#
# Un escritor por estado:
#   GalBase(Dt)   = UNICO escritor de BaseFase/BaseT y de la escala y la Z de Base. Ciclo (BaseCiclo, true): aparece 1,4 s
#                   -> quieta BaseQuieta -> se va 1,4 s -> pausa BasePausa. Escala max(back(p;1,25); 0,0001), Z -60(1-back(p;0,55)).
#   GalPuerta(Dt) = UNICO escritor de PuertaFase/PuertaT y de la posicion de Hoja. Ciclo (PuertaCiclo, false = cerrada):
#                   abre 2,4 s (X = 315 smoothstep) -> abierta PuertaQuieta -> cierra 2,4 s -> cerrada PuertaQuieta.
#   GalPortal(Dt) = UNICO escritor de PortalFase/PortalT, de las tomas de Portal y de Brillo. Arma 2,2 s -> quieto
#                   (PortalQuieta; sin PortalCiclo se queda) -> desarma 1,76 s -> pausa 1 s -> arma. Brillo: 0,12 * avance del
#                   cuenco (0,55T..0,95T) al armar, 0,12 quieto, baja con el desarmado, 0 en la pausa.
#   GalInit       = el arranque (Portal: Fase 0 + toma de armado). Nadie mas escribe esas variables.
# Marcadores: <PLAY> (verificado), <SETRELLOC> (SetRelativeLocation), <SETRELSCL> (SetRelativeScale3D).
import json
NL = chr(10)
PLAY = 'Components|Animation|PlayAnimation'
def S(n, x): return '(Variables|Default|Set%s %s)' % (n, x)
def P(n): return '(Variables|Default|Get%s)' % n
def cl(x): return '(Math|Float|Clamp(Float) %s 0.0 1.0)' % x
def back(qv, k): return '(+ 1.0 (+ (* %s (* %s (* %s %s))) (* %s (* %s %s))))' % (k + 1, qv, qv, qv, k, qv, qv)
def vec(x, y, z): return '(Math|Vector|MakeVector %s %s %s)' % (x, y, z)

def ciclo(pref, durs):
    # avance de fase comun: durs = [d0, d1, d2, d3] (expresiones); la fase 1 solo sale con el ciclo prendido
    f, t, c = P(pref + 'Fase'), P(pref + 'T'), P(pref + 'Ciclo')
    dur = '(select (== {f} 0) {a} (select (== {f} 1) {b} (select (== {f} 2) {c2} {d})))'.format(f=f, a=durs[0], b=durs[1], c2=durs[2], d=durs[3])
    return f, t, c, dur

def gal_base():
    f, t, c, dur = ciclo('Base', [1.4, P('BaseQuieta'), 1.4, P('BasePausa')])
    p = '(select {c} (select (== {f} 0) {a} (select (== {f} 1) 1.0 (select (== {f} 2) (- 1.0 {a}) 0.0))) 1.0)'.format(c=c, f=f, a=cl('(/ %s 1.4)' % t))
    return NL.join([
        '(fn GalBase (Dt)',
        '  ' + S('BaseT', '(+ %s Dt)' % t),
        '  (if (and %s (>= %s %s)) %s %s)' % (c, t, dur, S('BaseT', 0.0), S('BaseFase', '(select (== %s 3) 0 (+ %s 1))' % (f, f))),
        '  (bind _q (- %s 1.0))' % p,
        '  (bind _s (Math|Float|Max(Float) %s 0.0001))' % back('_q', 1.25),
        '  (<SETRELSCL> %s %s)' % (P('Base'), vec('_s', '_s', '_s')),
        '  (<SETRELLOC> %s %s))' % (P('Base'), vec(0.0, 0.0, '(* -60.0 (- 1.0 %s))' % back('_q', 0.55)))])

def gal_puerta():
    f, t, c, dur = ciclo('Puerta', [2.4, P('PuertaQuieta'), 2.4, P('PuertaQuieta')])
    s = '(select {c} (select (== {f} 0) {a} (select (== {f} 1) 1.0 (select (== {f} 2) (- 1.0 {a}) 0.0))) 0.0)'.format(c=c, f=f, a=cl('(/ %s 2.4)' % t))
    return NL.join([
        '(fn GalPuerta (Dt)',
        '  ' + S('PuertaT', '(+ %s Dt)' % t),
        '  (if (and %s (>= %s %s)) %s %s)' % (c, t, dur, S('PuertaT', 0.0), S('PuertaFase', '(select (== %s 3) 0 (+ %s 1))' % (f, f))),
        '  (bind _s %s)' % s,
        '  (<SETRELLOC> %s %s))' % (P('Hoja'), vec('(* 315.0 (* (* _s _s) (- 3.0 (* 2.0 _s))))', 810.0, 210.0))])

def gal_portal():
    f, t, c, dur = ciclo('Portal', [2.2, P('PortalQuieta'), 1.77, 1.0])   # ART: la toma de desarmado dura 1,77 s
    brillo = '(select (== {f} 0) (* 0.12 {a}) (select (== {f} 1) 0.12 (select (== {f} 2) (* 0.12 (- 1.0 {b})) 0.0)))'.format(
        f=f, a=cl('(/ (- %s 1.21) 0.88)' % t), b=cl('(/ %s 0.704)' % t))
    return NL.join([
        '(fn GalPortal (Dt)',
        '  ' + S('PortalT', '(+ %s Dt)' % t),
        '  (if (and (>= %s %s) (or %s (!= %s 1)))' % (t, dur, c, f),
        '    ' + S('PortalT', 0.0),
        '    ' + S('PortalFase', '(select (== %s 3) 0 (+ %s 1))' % (f, f)),
        '    (if (== %s 0) (%s %s %s false))' % (f, PLAY, P('Portal'), P('AnimPortalArmar')),
        '    (if (== %s 2) (%s %s %s false)))' % (f, PLAY, P('Portal'), P('AnimPortalDesarmar')),
        '  (Rendering|Material|SetScalarParameterValueonMaterials %s "Brillo" %s))' % (P('Portal'), brillo)])

def gal_init():
    return NL.join([
        '(fn GalInit ()',
        '  ' + S('PortalFase', 0), '  ' + S('PortalT', 0.0),
        '  (%s %s %s false)' % (PLAY, P('Portal'), P('AnimPortalArmar')),
        # TK-54c: los 4 BP_QuestCtrl_SC viejos de exhibicion quedan ocultos (bHidden en la instancia) y SIN colision. La colision
        # de una instancia no se puede escribir por MCP (gotchas 218/616/1888): va en runtime, aca, con SetActorEnableCollision.
        '  (for _a (Actor|GetAllActorsOfClass "/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C")',
        '    (Collision|SetActorEnableCollision _a false)))'])

TICK = NL.join(['(fn GalTick (Dt)', '  (CallFunction|GalBase :Dt Dt)', '  (CallFunction|GalPuerta :Dt Dt)', '  (CallFunction|GalPortal :Dt Dt))'])
VARS = [['BaseFase', 'int'], ['BaseT', 'float'], ['BaseCiclo', 'bool'], ['BaseQuieta', 'float'], ['BasePausa', 'float'],
        ['PuertaFase', 'int'], ['PuertaT', 'float'], ['PuertaCiclo', 'bool'], ['PuertaQuieta', 'float'],
        ['PortalFase', 'int'], ['PortalT', 'float'], ['PortalCiclo', 'bool'], ['PortalQuieta', 'float']]
OBJS = [['AnimPortalArmar', '/Script/Engine.AnimSequence'], ['AnimPortalDesarmar', '/Script/Engine.AnimSequence']]
EDITABLES = ['BaseCiclo', 'BaseQuieta', 'BasePausa', 'PuertaCiclo', 'PuertaQuieta', 'PortalCiclo', 'PortalQuieta', 'AnimPortalArmar', 'AnimPortalDesarmar']
DEFAULTS = {'BaseCiclo': True, 'BaseQuieta': 2.0, 'BasePausa': 1.0, 'PuertaCiclo': False, 'PuertaQuieta': 2.0, 'PortalCiclo': True, 'PortalQuieta': 4.0}
# componentes: (nombre, clase, malla, ubicacion relativa en cm del Hall). Las mallas traen el material que les asigno MAT.
COMPS = [['Sala', 'StaticMesh', 'SM_Hall3_Sala_SC', [0, 0, 0]], ['Exterior', 'StaticMesh', 'SM_Hall3_Exterior_SC', [0, 0, 0]],
         ['Base', 'StaticMesh', 'SM_Hall3_Base_SC', [0, 0, 0]], ['Entrada', 'StaticMesh', 'SM_Hall3_Entrada_SC', [0, 0, 0]],
         ['SueloLuz', 'StaticMesh', 'SM_Hall3_SueloLuz_SC', [0, 0, 0]], ['Hoja', 'StaticMesh', 'SM_Hall3_Hoja_SC', [0, 810, 210]],
         ['Haz', 'StaticMesh', 'SM_Hall3_Haz_SC', [0, 0, 0]], ['Portal', 'SkeletalMesh', 'SK_Portal2_SC', [0, -440, 145]]]
COLOCAR = {'location': [260.0, 0.0, 0.0], 'yaw': 90.0}

if __name__ == '__main__':
    F = {'GalBase': gal_base(), 'GalPuerta': gal_puerta(), 'GalPortal': gal_portal(), 'GalInit': gal_init(), 'GalTick': TICK}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': F, 'params': {'GalBase': 'Dt', 'GalPuerta': 'Dt', 'GalPortal': 'Dt', 'GalTick': 'Dt'}, 'vars': VARS, 'objs': OBJS,
               'editables': EDITABLES, 'defaults': DEFAULTS, 'comps': COMPS, 'colocar': COLOCAR},
              open('../../out/tk49_dsl.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('desbalanceadas', bad, {n: len(c) for n, c in F.items()})
