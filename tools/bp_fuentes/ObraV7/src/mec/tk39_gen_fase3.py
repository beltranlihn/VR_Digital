# tk39_gen_fase3.py (MEC 19:20) · TK-39 correcciones de Beltran (5 puntos). Importa fase 2 y cambia:
#  (1) ranura 4 vuelve al camino CON armado (BP_DrawPaletteV7_SC ahora lleva SK + BPC_ArmadoV7_SC como la paleta de ANI).
#  (3) clics de la Obra (BP_TBDirector_NC.ClickStep/SliderStep): VR_click1 0,7 al CAMBIAR la seleccion (color/pincel) o entrar al ERASER;
#      VR_click2 0,3 cada decimo del fader (floor(T*10)). + PrintString 'LAB CLIC ...' (evidencia en el log).
#  (4) la Punta cuelga del RightAim (MotionControllerRightAim) en PuntaPose = TipOffset (2,5;0;0), escala TipScale 0,006 (InstallTip).
#      Visible solo con el mando R en la mano (LabTick, unico escritor).
#  (5) radio de toque de la paleta 12 cm (flota a la escala de la mano).
import json, tk39_gen as g, tk39_gen_fase2 as f2
from tk39_gen import V, C, vec
g.CLASES[4] = '/Game/SoulCharger/ObraV7/Blueprints/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC_C'
CLIC = '(Audio|PlaySound2D "/SC_Base/Audio/VR_click1.VR_click1" 0.7)'
DET = '(Audio|PlaySound2D "/SC_Base/Audio/VR_click2.VR_click2" 0.3)'
def pr(t): return '(Development|PrintString "%s")' % t
def dsl_paleta():
    s = f2.dsl_paleta()
    sel_c = "    (if (and (>= _c 0) (not (== _c %s))) %s)\n" % (V('PalPrevC'), f2.S('SelectedColor', '_c'))
    sel_b = "    (if (and (>= _b 0) (not (== _b %s))) %s)\n" % (V('PalPrevB'), f2.S('SelectedBrush', '_b'))
    assert sel_c in s and sel_b in s
    s = s.replace(sel_c, "    (if (and (>= _c 0) (not (== _c (Class|BPDrawPaletteSC|GetSelectedColor _pal)))) %s %s %s)\n" % (f2.S('SelectedColor', '_c'), CLIC, pr('LAB CLIC color')))
    s = s.replace(sel_b, "    (if (and (>= _b 0) (not (== _b (Class|BPDrawPaletteSC|GetSelectedBrush _pal)))) %s %s %s)\n" % (f2.S('SelectedBrush', '_b'), CLIC, pr('LAB CLIC pincel')))
    th = "    (if _canal %s)\n" % f2.S('Thickness', '(Math|Float|Clamp(Float) (/ (+ _a 33.976) 67.952) 0.0 1.0)')
    assert th in s
    t = '(Math|Float|Clamp(Float) (/ (+ _a 33.976) 67.952) 0.0 1.0)'
    s = s.replace(th, ("    (if _canal %s\n      (if (and (>= %s 0) (not (== (Math|Float|Floor (* %s 10.0)) %s))) %s %s)\n      (Variables|Default|SetPalPrevDet (Math|Float|Floor (* %s 10.0))))\n"
                       % (f2.S('Thickness', t), V('PalPrevDet'), t, V('PalPrevDet'), DET, pr('LAB CLIC fader'), t)))
    s = s.replace("    (Variables|Default|SetPalPrevU _borr)))", "    (if (and _borr (not %s)) %s %s)\n    (Variables|Default|SetPalPrevU _borr)))" % (V('PalPrevU'), CLIC, pr('LAB CLIC borrar')))
    return s
def dsl_init():
    s = g.dsl_init()[:-1]
    return s + '\n  (Variables|Default|SetPalPrevC -1)\n  (Variables|Default|SetPalPrevB -1)\n  (Variables|Default|SetPalPrevDet -1))'
def dsl_pawn():
    s = g.dsl_pawn()
    old = '            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft") (Variables|Default|SetHandL _c))))))))'
    assert old in s
    new = ('            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "HandLeft") (Variables|Default|SetHandL _c))\n'
           '            (if (Utilities|String|Contains (Utilities|GetObjectName _c) "MotionControllerRightAim") (Variables|Default|SetAimR _c)))\n'
           '          (Utilities|IsValid %s\n            (:"Is Valid"\n'
           '              (Transformation|AttachComponentToComponent %s %s)\n'
           '              (Transformation|SetRelativeTransform %s %s))))))))') % (V('AimR'), C('Punta'), V('AimR'), C('Punta'), V('PuntaPose'))
    return s.replace(old, new)
def dsl_toque4():
    g.TOQUE_CM = 12.0
    s = g.dsl_toque(4); g.TOQUE_CM = 9.0
    return s
def dsl_tick():
    s = f2.dsl_tick()
    return s.replace('  (CallFunction|Paleta :Dt _dt)\n', '  (CallFunction|Paleta :Dt _dt)\n  (Rendering|SetVisibility %s (== %s 2))\n' % (C('Punta'), V('Est0')))
if __name__ == '__main__':
    F = {'Paso4': g.dsl_paso(4), 'LabInit': dsl_init(), 'LabPawn': dsl_pawn(), 'Toque4': dsl_toque4(), 'Paleta': dsl_paleta(), 'LabTick': dsl_tick()}
    out = {'funcs': [[n, c, [('Dt', 'float')] if n == 'Paleta' else []] for n, c in F.items()],
           'vars': [['PalPrevDet', 'int']], 'objs': [['AimR', '/Script/Engine.SceneComponent']], 'reescribir': list(F.keys())}
    json.dump(out, open('../../out/tk39_dsl_f3.json', 'w', encoding='utf-8'))
    print({n: (c.count('('), c.count(')')) for n, c in F.items()})
    print([n for n, c in F.items() if 'Arm4' in c])
# --- 19:45: el padre (BP_DrawPalette_SC, FollowParent) deja en identidad la relativa del actor del arte: la pose se pierde.
# La pose va en un ancla del lab (PalAncla, Scene) colgada del GripL; el arte se pega al ancla con relativa cero (lo que el padre impone).
def dsl_paso4_ancla():
    s = g.dsl_paso(4)
    a = '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (V('Obj4'), V('GripL'))
    b = '        (CallFunction|PoseDe4)\n        (Transformation|SetActorRelativeTransform %s %s)\n' % (V('Obj4'), V('PoseTmp'))
    assert a in s and b in s
    s = s.replace(a, '        (Transformation|AttachComponentToComponent %s %s)\n' % (C('PalAncla'), V('GripL')))
    s = s.replace(b, '        (CallFunction|PoseDe4)\n        (Transformation|SetRelativeTransform %s %s)\n'
                     '        (Transformation|AttachActorToComponent %s %s "None" "SnapToTarget" "SnapToTarget" "SnapToTarget" false)\n' % (C('PalAncla'), V('PoseTmp'), V('Obj4'), C('PalAncla')))
    return s
if __name__ == '__main__':
    d = json.load(open('../../out/tk39_dsl_f3.json', encoding='utf-8'))
    d['funcs'] = [[n, (dsl_paso4_ancla() if n == 'Paso4' else c), ps] for n, c, ps in d['funcs']]
    json.dump(d, open('../../out/tk39_dsl_f3.json', 'w', encoding='utf-8'))
    c = dsl_paso4_ancla(); print('Paso4 ancla', c.count('('), c.count(')'))
