# tk39_gen_fase6.py (MEC 21:30) · TK-39: la paleta se toma con CUALQUIER mano (Mano4: 0 der, 1 izq). Derecha = Espejo(PosePaleta) con K2
# (escala -Y; el arte compensa con PiezasRaiz, P18-1) y las zonas usan x * signo. La punta es la perla del mando de la OTRA mano:
# Punta (mando R, PuntaPose) o PuntaL (mando L, espejo X de PuntaPose). Guardas IsValid (fase 5) en todo lo que lee Obj<k>.
import json, tk39_gen as g, tk39_gen_fase2 as f2, tk39_gen_fase3 as f3, tk39_gen_fase4 as f4, tk39_gen_fase5 as f5
from tk39_gen import V, C, vec, TL, TD
H = g.H


def en_h(j, h):
    return ('(== %s %d)' % (V('Mano4'), h)) if j == 4 else ('true' if H[j] == h else None)


def OR(xs):
    e = xs[-1]
    for x in reversed(xs[:-1]):
        e = '(or %s %s)' % (x, e)
    return e


def soltando(h):
    t = []
    for j in range(5):
        c = en_h(j, h)
        if c is None:
            continue
        t.append('(== %s 3)' % V('Est%d' % j) if c == 'true' else '(and %s (== %s 3))' % (c, V('Est%d' % j)))
    return OR(t)


def ocupada(h):
    t = []
    for j in range(5):
        c = en_h(j, h)
        if c is None:
            continue
        b = '(or (== %s 1) (== %s 3))' % (V('Est%d' % j), V('Est%d' % j))
        t.append(b if c == 'true' else '(and %s %s)' % (c, b))
    return OR(t)


def en_mano(h):
    e = '-1'
    for j in reversed(range(5)):
        c = en_h(j, h)
        if c is None:
            continue
        b = '(and (>= %s 1) (<= %s 3))' % (V('Est%d' % j), V('Est%d' % j))
        e = '(select %s %d %s)' % (b if c == 'true' else '(and %s %s)' % (c, b), j, e)
    return e


def swaps(k, h, ind):
    s = ''
    for j in range(5):
        if j == k:
            continue
        c = en_h(j, h)
        if c is None:
            continue
        cond = '(== %s 2)' % V('Est%d' % j) if c == 'true' else '(and %s (== %s 2))' % (c, V('Est%d' % j))
        s += '%s(if %s\n%s  (Variables|Default|SetEst%d 3)\n%s  %s)\n' % (ind, cond, ind, j, ind, g.call('Desarmar', V('Arm%d' % j)))
    return s


def toque(k):
    h = H[k]
    G = 'GripL' if h else 'GripR'
    dist = '(Math|Vector|Distance(Vector) (Transformation|GetWorldLocation %s) (Transformation|GetActorLocation %s))' % (V(G), V('Obj%d' % k))
    s = '(fn Toque%d ()\n  (Utilities|IsValid %s\n    (:"Is Valid"\n      (bind _dentro (< %s 9.0))\n' % (k, V(G), dist)
    s += '      (if (and _dentro (and (not %s) (and (== %s 0) (not %s))))\n' % (V('Prev%d' % k), V('Est%d' % k), V('OcupadaL' if h else 'OcupadaR'))
    s += swaps(k, h, '        ') + '        (Variables|Default|SetEst%d 1))\n      (Variables|Default|SetPrev%d _dentro))))' % (k, k)
    return f5.envolver(s, ['Obj%d' % k])


def toque4():
    s = '(fn Toque4 ()\n'
    s += '  (bind _dr (< (Math|Vector|Distance(Vector) (Transformation|GetWorldLocation %s) (Transformation|GetActorLocation %s)) 12.0))\n' % (V('GripR'), V('Obj4'))
    s += '  (bind _dl (< (Math|Vector|Distance(Vector) (Transformation|GetWorldLocation %s) (Transformation|GetActorLocation %s)) 12.0))\n' % (V('GripL'), V('Obj4'))
    for h, d, prev in ((1, '_dl', 'Prev4L'), (0, '_dr', 'Prev4')):
        s += '  (if (and %s (and (not %s) (and (== %s 0) (not %s))))\n' % (d, V(prev), V('Est4'), V('OcupadaL' if h else 'OcupadaR'))
        s += swaps(4, h, '    ')
        s += '    (Variables|Default|SetMano4 %d)\n    (Variables|Default|SetEst4 1))\n' % h
    s += '  (Variables|Default|SetPrev4 _dr)\n  (Variables|Default|SetPrev4L _dl))'
    return f5.envolver(s, ['Obj4', 'GripR', 'GripL'])


def posede4():
    t = V('PosePaleta')
    M = vec(1.0, -1.0, 1.0)
    loc = '(* %s %s)' % (TL(t, vec(0.0, 0.0, 0.0)), M)
    x = '(* %s %s)' % (TD(t, vec(1.0, 0.0, 0.0)), M)
    z = '(* %s %s)' % (TD(t, vec(0.0, 0.0, 1.0)), M)
    s = '(Math|Vector|VectorLength (- %s %s))' % (TL(t, vec(1.0, 0.0, 0.0)), TL(t, vec(0.0, 0.0, 0.0)))
    der = '(Math|Transform|MakeTransform %s (Math|Rotator|MakeRotfromXZ %s %s) (Math|Vector|MakeVector %s (* -1.0 %s) %s))' % (loc, x, z, s, s, s)
    return '(fn PoseDe4 ()\n  (Variables|Default|SetPoseTmp (select (== %s 1) %s %s)))' % (V('Mano4'), t, der)


def paso4():
    s = g.dsl_paso(4)
    sol = g.soltando(1)
    a = '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (V('Obj4'), V('GripL'))
    b = '        (CallFunction|PoseDe4)\n        (Transformation|SetActorRelativeTransform %s %s)\n' % (V('Obj4'), V('PoseTmp'))
    assert a in s and b in s and sol in s
    grip = '(select (== %s 1) %s %s)' % (V('Mano4'), V('GripL'), V('GripR'))
    s = s.replace(sol, '(select (== %s 1) %s %s)' % (V('Mano4'), soltando(1), soltando(0)))
    s = s.replace(a, '        (Transformation|AttachComponentToComponent %s %s)\n' % (C('PalAncla'), grip))
    s = s.replace(b, '        (CallFunction|PoseDe4)\n        (Transformation|SetRelativeTransform %s %s)\n'
                     '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (C('PalAncla'), V('PoseTmp'), V('Obj4'), C('PalAncla')))
    s = s.replace('            (Variables|Default|SetEst4 4)\n', '            (Variables|Default|SetMano4 -1)\n            (Variables|Default|SetEst4 4)\n')
    return f5.envolver(s, ['Obj4'])


def paleta():
    s = f4.dsl_paleta(False)
    cond = '  (if (and (== %s 2) (== %s 2))\n' % (V('Est4'), V('Est0'))
    assert cond in s
    s = s.replace(cond, '  (if (and (== %s 2) (select (== %s 1) (== %s 2) (== %s 2)))\n' % (V('Est4'), V('Mano4'), V('Est0'), V('Est1')))
    tip = '(Transformation|GetWorldLocation %s)' % C('Punta')
    assert tip in s
    s = s.replace(tip, '(Transformation|GetWorldLocation (select (== %s 1) %s %s))' % (V('Mano4'), C('Punta'), C('PuntaL')))
    xb = '    (bind _x (.x _p))\n'
    assert xb in s
    s = s.replace(xb, '    (bind _sc (Transformation|GetActorScale3D %s))\n    (bind _x (* (.x _p) (select (< (* (.x _sc) (* (.y _sc) (.z _sc))) 0.0) -1.0 1.0)))\n' % V('Obj4'))
    return f5.envolver(s, ['Obj4', 'Obj0', 'Obj1'])


def perla_tinte():
    col = '(Math|Conversions|ToVector(LinearColor) (Utilities|Array|Get(acopy) (Class|BPDrawPaletteSC|GetKeyColors _pal) (Class|BPDrawPaletteSC|GetSelectedColor _pal)))'
    s = ('(fn PerlaTinte ()\n  (bind _pal (Utilities|Casting|CastToBP_DrawPalette_SC %s))\n  (if (== %s 2)\n'
         '    (Rendering|Material|SetVectorParameterValueOnMaterials %s "ColorPincel" %s)\n'
         '    (Rendering|Material|SetVectorParameterValueOnMaterials %s "ColorPincel" %s)))') % (V('Obj4'), V('Est4'), C('Punta'), col, C('PuntaL'), col)
    return f5.envolver(s, ['Obj4'])


def lab_init():
    s = f4.dsl_init()[:-1]
    t = V('PuntaPose')
    M = vec(-1.0, 1.0, 1.0)
    pl = '(Math|Transform|MakeTransform (* %s %s) (Math|Rotator|MakeRotfromXZ (* %s %s) (* %s %s)) (Math|Vector|MakeVector 1.0 1.0 1.0))' % (
        TL(t, vec(0.0, 0.0, 0.0)), M, TD(t, vec(1.0, 0.0, 0.0)), M, TD(t, vec(0.0, 0.0, 1.0)), M)
    s += '\n  (Transformation|AttachComponentToComponent %s (Actor|GetComponentbyClass %s "/Script/Engine.SceneComponent"))\n' % (C('PuntaL'), V('Obj1'))
    s += '  (Transformation|SetRelativeTransform %s %s)\n  (Variables|Default|SetMano4 -1))' % (C('PuntaL'), pl)
    return s


def lab_tick():
    s = f4.dsl_tick()
    for a, b in ((g.ocupada(0), ocupada(0)), (g.ocupada(1), ocupada(1)), (g.en_mano(0), en_mano(0)), (g.en_mano(1), en_mano(1))):
        assert a in s
        s = s.replace(a, b)
    vis = '  (Rendering|SetVisibility %s (and (== %s 2) (== (Class|BPCArmadoV7SC|GetFase %s) 2)))\n' % (C('Punta'), V('Est0'), V('Arm0'))
    assert vis in s
    return s.replace(vis, vis + '  (Rendering|SetVisibility %s (and (== %s 2) (== (Class|BPCArmadoV7SC|GetFase %s) 2)))\n' % (C('PuntaL'), V('Est1'), V('Arm1')))


def pasos_mano_fija():
    F = {}
    for k in range(4):
        s = g.dsl_paso(k)
        sol = g.soltando(H[k])
        assert sol in s
        F['Paso%d' % k] = f5.envolver(s.replace(sol, soltando(H[k])), ['Obj%d' % k])
    return F


if __name__ == '__main__':
    F = {'PoseDe4': posede4(), 'Toque4': toque4(), 'Paso4': paso4(), 'Paleta': paleta(), 'PerlaTinte': perla_tinte(), 'LabInit': lab_init(), 'LabTick': lab_tick()}
    for k in range(4):
        F['Toque%d' % k] = toque(k)
    F.update(pasos_mano_fija())
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    out = {'funcs': [[n, c, [('Dt', 'float')] if n == 'Paleta' else []] for n, c in F.items()], 'vars': [['Mano4', 'int'], ['Prev4L', 'bool']],
           'reescribir': list(F.keys())}
    json.dump(out, open('../../out/tk39_dsl_f6.json', 'w', encoding='utf-8'))
    print(len(F), 'desbalanceadas', bad, {n: len(c) for n, c in F.items()})
