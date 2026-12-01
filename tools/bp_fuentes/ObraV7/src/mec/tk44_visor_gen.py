# tk44_visor_gen.py (MEC 02:50) · TK-44: BP_ScanPlatVisor_SC, un visor minimo de la plataforma de escaneo (sin interaccion).
# Un componente 'Plat' (SkeletalMesh SK_ScanPlat_SC). VisorTick(Dt) = UNICO escritor del ciclo: Fase 0 armado (0,9 s) -> 1 quieta (3 s)
# -> 2 desarmado (0,72 s) -> 3 pausa (1 s) -> 0. Al entrar a 0 y a 2 toca PlayAnimation con su toma (sin bucle). ManosDibujadas y
# LuzEncendida (material, LEEME): smoothstep 0,63-0,85 s y 0,66-0,88 s del armado; en el desarmado, el mismo reloj al reves
# (t_eq = 0,9 * (1 - t/0,72)). En la quieta valen 1; en la pausa, 0. Marcador <PLAY> = id de PlayAnimation (lo resuelve el script del turno).
import json
from tk39_gen import V
ARM = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/A_ScanPlat_Armado_SC.A_ScanPlat_Armado_SC'
DES = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/A_ScanPlat_Desarmado_SC.A_ScanPlat_Desarmado_SC'
DUR = [0.9, 3.0, 0.72, 1.0]
# smoothstep sin nodo propio (Math|Float|SmoothStep no existe en BP): x = MapRangeClamped(t, a, b, 0, 1); x*x*(3-2x)
def ss(a, b, t):
    x = '(Math|Float|MapRangeClamped %s %s %s 0.0 1.0)' % (t, a, b)
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (x, x, x)
def visor_tick():
    f, t = V('Fase'), V('TF')
    s = '(fn VisorTick (Dt)\n'
    s += '  (Variables|Default|SetTF (+ %s Dt))\n' % t
    # cambio de fase (una por cuadro): 0 -> 1 -> 2 -> 3 -> 0
    s += '  (if (>= %s (select (== %s 0) %s (select (== %s 1) %s (select (== %s 2) %s %s))))\n' % (t, f, DUR[0], f, DUR[1], f, DUR[2], DUR[3])
    s += '    (Variables|Default|SetTF 0.0)\n'
    s += '    (Variables|Default|SetFase (select (== %s 3) 0 (+ %s 1)))\n' % (f, f)
    s += '    (if (== %s 0) (<PLAY> (Variables|Default|GetPlat) %s false))\n' % (f, V('AnimArmar'))
    s += '    (if (== %s 2) (<PLAY> (Variables|Default|GetPlat) %s false)))\n' % (f, V('AnimDesarmar'))
    # reloj equivalente del armado para los parametros del material
    teq = '(select (== %s 0) %s (select (== %s 1) 0.9 (select (== %s 2) (* 0.9 (- 1.0 (/ %s 0.72))) 0.0)))' % (f, t, f, f, t)
    s += '  (bind _te %s)\n' % teq
    s += '  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetPlat) "ManosDibujadas" %s)\n' % ss(0.63, 0.85, '_te')
    s += '  (Rendering|Material|SetScalarParameterValueonMaterials (Variables|Default|GetPlat) "LuzEncendida" %s))' % ss(0.66, 0.88, '_te')
    return s
def visor_init():
    return ('(fn VisorInit ()\n  (Variables|Default|SetFase 0)\n  (Variables|Default|SetTF 0.0)\n'
            '  (<PLAY> (Variables|Default|GetPlat) %s false))' % V('AnimArmar'))
if __name__ == '__main__':
    F = {'VisorInit': visor_init(), 'VisorTick': visor_tick()}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': [[n, c, [('Dt', 'float')] if n == 'VisorTick' else []] for n, c in F.items()], 'vars': [['Fase', 'int'], ['TF', 'float']], 'objs': [['AnimArmar', '/Script/Engine.AnimSequence'], ['AnimDesarmar', '/Script/Engine.AnimSequence']]},
              open('../../out/tk44_dsl.json', 'w', encoding='utf-8'))
    print('desbalanceadas', bad, {n: len(c) for n, c in F.items()})
    # colocacion (Test_V7Objetos): delante del usuario sentado, a la altura de las manos, la persona en +Y local de la malla.
    # yaw 90 lleva +Y local a -X del mundo (hacia el usuario, que mira a +X); roll +18,5 sube el borde de atras (-Y local).
    print('colocar: loc (40, 0, 80) cm · rot (pitch 0, yaw 90, roll 18,5) · escala 1 (ajustable con su perilla en el nivel)')
