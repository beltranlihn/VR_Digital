# tk39_gen_fase2.py (MEC 18:15) · TK-39 fase 2: paleta interactiva en el lab. Importa tk39_gen y cambia/agrega:
#  - ranura 4 = BP_DrawPaletteV7_SC (el ARTE V7: 11 piezas, V7PalTick). Sin BPC_ArmadoV7 (Paso4 sin armado).
#  - Punta (esfera 1,2 cm, MI_TB_Tip, como SM_Tip del TBDirector) colgada del mando R en PuntaPose (perilla; vista previa PrevPunta en PO0).
#  - Paleta(Dt): con paleta (izq) y mando R (der) en la mano, la punta en el marco del arte -> zonas de TK-18b (mismas constantes que
#    V7Zonas) -> el lab es el UNICO escritor de HoverColor/HoverBrush/HoverUndo/SelectedColor/SelectedBrush/Thickness/UndoPulse del arte.
import json, tk39_gen as g
from tk39_gen import V, C, vec
g.CLASES[4] = '/Game/SoulCharger/ObraV7/Blueprints/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC_C'
def AND(*xs): return xs[0] if len(xs) == 1 else '(and ' + xs[0] + ' ' + AND(*xs[1:]) + ')'
absf = lambda e: '(Math|Float|Absolute(Float) ' + e + ')'
COL = [(-8.085, -2.167), (-2.788, -0.422), (2.788, -0.422), (8.085, -2.167)]
BRU = [(-9.663, 6.338), (-3.291, 7.991), (3.291, 7.991), (9.663, 6.338)]
def teclas(lista, hx, hy, z0, z1):
    e = '-1'
    for i in reversed(range(4)):
        cx, cy = lista[i]
        cond = AND('(<= ' + absf('(- _x %s)' % cx) + ' %s)' % hx, '(<= ' + absf('(- _y %s)' % cy) + ' %s)' % hy, '(>= _z %s)' % z0, '(<= _z %s)' % z1)
        e = '(select ' + cond + ' ' + str(i) + ' ' + e + ')'
    return e
def S(var, val): return '(Class|BPDrawPaletteSC|Set%s :self _pal :%s %s)' % (var, var, val)
def dsl_paleta():
    s = '(fn Paleta (Dt)\n  (if (and (== %s 2) (== %s 2))\n' % (V('Est4'), V('Est0'))
    s += '    (bind _p (Math|Transform|InverseTransformLocation (Transformation|GetActorTransform %s) (Transformation|GetWorldLocation %s)))\n' % (V('Obj4'), C('Punta'))
    s += '    (bind _pal (Utilities|Casting|CastToBP_DrawPalette_SC %s))\n' % V('Obj4')
    s += '    (bind _x (.x _p))\n    (bind _y (.y _p))\n    (bind _z (.z _p))\n'
    s += '    (bind _d (Math|Vector|VectorLengthXY (Math|Vector|MakeVector _x (+ _y 17.8) 0.0)))\n'
    s += '    (bind _a (Math|Trig|Atan2(Degrees) _x (+ _y 17.8)))\n'
    s += '    (bind _de (Math|Vector|VectorLengthXY (Math|Vector|MakeVector _x (+ _y 12.2) 0.0)))\n'
    canal = AND('(<= ' + absf('(- _d 11.8)') + ' 1.2)', '(<= ' + absf('_a') + ' 33.976)', '(>= _z 2.5)', '(<= _z 6.5)')
    borr = AND('(<= _de 1.5)', '(>= _z 3.15)', '(<= _z 7.65)')
    s += '    (bind _canal ' + canal + ')\n    (bind _borr ' + AND(borr, '(not _canal)') + ')\n'
    s += '    (bind _antes (or _canal _borr))\n'
    s += '    (bind _c (select _antes -1 ' + teclas(COL, 2.3, 1.9, 2.0, 6.5) + '))\n'
    s += '    (bind _b (select (or _antes (>= _c 0)) -1 ' + teclas(BRU, 2.7, 2.2, 1.1, 5.6) + '))\n'
    s += '    ' + S('HoverColor', '_c') + '\n    ' + S('HoverBrush', '_b') + '\n    ' + S('HoverUndo', '_borr') + '\n'
    s += '    (if (and (>= _c 0) (not (== _c %s))) %s)\n' % (V('PalPrevC'), S('SelectedColor', '_c'))
    s += '    (if (and (>= _b 0) (not (== _b %s))) %s)\n' % (V('PalPrevB'), S('SelectedBrush', '_b'))
    s += '    (if _canal %s)\n' % S('Thickness', '(Math|Float|Clamp(Float) (/ (+ _a 33.976) 67.952) 0.0 1.0)')
    s += '    ' + S('UndoPulse', '(select (and _borr (not %s)) 1.0 (Math|Float|Max(Float) 0.0 (- (Class|BPDrawPaletteSC|GetUndoPulse _pal) (* Dt 3.0))))' % V('PalPrevU')) + '\n'
    s += '    (Variables|Default|SetPalPrevC _c)\n    (Variables|Default|SetPalPrevB _b)\n    (Variables|Default|SetPalPrevU _borr)))'
    return s
def dsl_paso4():
    k = 4
    s = '(fn Paso4 ()\n  (bind _est %s)\n' % V('Est4')
    s += '  (if (== _est 0)\n    (Transformation|SetActorLocation %s (+ %s %s))\n    (else\n' % (V('Obj4'), g.TL(V('Base4'), vec(0.0, 0.0, 0.0)), g.bob(4))
    s += '      (if (and (== _est 1) (not %s))\n' % g.soltando(1)
    s += '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (V('Obj4'), V('GripL'))
    s += '        (CallFunction|PoseDe4)\n        (Transformation|SetActorRelativeTransform %s %s)\n' % (V('Obj4'), V('PoseTmp'))
    s += '        (Variables|Default|SetEst4 2)\n        (else\n'
    s += '          (if (== _est 3)\n'
    s += '            (Transformation|DetachFromActor %s "KeepWorld" "KeepWorld" "KeepWorld")\n' % V('Obj4')
    s += '            (Transformation|SetActorTransform %s %s)\n' % (V('Obj4'), V('Base4'))
    s += '            (Variables|Default|SetEst4 0)))))))'
    return s
_init0 = g.dsl_init
def dsl_init():
    s = _init0()[:-1]   # sin el ultimo ')'
    # la ranura 4 (arte V7) no tiene BPC_ArmadoV7: el cast es un nodo con ejecucion y su rama 'Cast Failed' cortaba LabInit (visto 18:30)
    s = chr(10).join(l for l in s.split(chr(10)) if not ('SetArm4' in l))
    s += '\n  (Transformation|AttachComponentToComponent %s (Actor|GetComponentbyClass %s "/Script/Engine.SceneComponent"))\n' % (C('Punta'), V('Obj0'))
    s += '  (Transformation|SetRelativeTransform %s %s)\n' % (C('Punta'), V('PuntaPose'))
    s += '  (Variables|Default|SetPalPrevC -1)\n  (Variables|Default|SetPalPrevB -1))'
    return s
_prev0 = g.dsl_prev
def dsl_prev():
    return _prev0()[:-1] + '\n  (Transformation|SetRelativeTransform %s %s))' % (C('PrevPunta'), V('PuntaPose'))
_tick0 = g.dsl_tick
def dsl_tick():
    return _tick0().replace('  (CallFunction|Gatillo :Dt _dt)\n', '  (CallFunction|Gatillo :Dt _dt)\n  (CallFunction|Paleta :Dt _dt)\n')
if __name__ == '__main__':
    F = {'Paso4': dsl_paso4(), 'LabInit': dsl_init(), 'LabPrev': dsl_prev(), 'LabTick': dsl_tick(), 'Paleta': dsl_paleta()}
    out = {'funcs': [[n, c, [('Dt', 'float')] if n == 'Paleta' else []] for n, c in F.items()],
           'vars': [['PuntaPose', 'Transform'], ['PalPrevC', 'int'], ['PalPrevB', 'int'], ['PalPrevU', 'bool']], 'ie': ['PuntaPose'],
           'reescribir': ['Paso4', 'LabInit', 'LabPrev', 'LabTick']}
    json.dump(out, open('../../out/tk39_dsl_f2.json', 'w', encoding='utf-8'))
    print({n: (c.count('('), c.count(')')) for n, c in F.items()})
