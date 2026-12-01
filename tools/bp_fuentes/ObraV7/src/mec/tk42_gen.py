# tk42_gen.py (MEC 01:35) · TK-42: ERASER como MODO goma (turnos/TK-42-MEC-modo-goma.md). Genera out/tk42_dsl.json.
# bModoGoma (lab) con UN escritor: Paleta. Orb = OrbR/OrbL (perla x1,6, hijos de Punta/PuntaL), visibilidad + 'Aparece' escritos por PerlaTinte.
import json, tk39_gen_fase6 as f6, tk39_gen_fase5 as f5, tk39_gen_fase2 as f2
from tk39_gen import V, C
CLIC = '(Audio|PlaySound2D "/SC_Base/Audio/VR_click1.VR_click1" 0.7)'
def S(var, val): return '(Class|BPDrawPaletteSC|Set%s :self _pal :%s %s)' % (var, var, val)
def G(var): return '(Class|BPDrawPaletteSC|Get%s _pal)' % var
def paleta():
    s = f6.paleta()
    # 1) la tecla ERASER se ve seleccionada mientras dura la goma (HoverUndo lo pinta V7PalTick: sube y brilla)
    a = S('HoverUndo', '_borr'); assert a in s
    s = s.replace(a, S('HoverUndo', '(or _borr %s)' % V('bModoGoma')))
    # 2) entrar: flanco de entrada al ERASER -> modo goma, se guarda el pincel y se suelta (SelectedBrush -1). El clic de entrada ya estaba.
    e = '(if (and _borr (not %s)) %s (Development|PrintString "LAB CLIC borrar"))' % (V('PalPrevU'), CLIC)
    assert e in s, 'clic borrar'
    s = s.replace(e, ('(if (and _borr (not %s))\n      (if (not %s) (Variables|Default|SetBrushAntes %s))\n      (Variables|Default|SetbModoGoma true)\n'
                      '      %s\n      %s\n      (Development|PrintString "LAB GOMA on"))') % (V('PalPrevU'), V('bModoGoma'), G('SelectedBrush'), S('SelectedBrush', '-1'), CLIC))
    # 3) salir con un pincel: el bloque de seleccion de pincel ya se dispara (SelectedBrush es -1 en goma); se apaga la goma ahi
    b = '(Development|PrintString "LAB CLIC pincel")'; assert b in s
    s = s.replace(b, b + ' (Variables|Default|SetbModoGoma false)')
    # 4) salir con un color: aunque el color no cambie, tocarlo saca de la goma y vuelve el pincel de antes (con su clic)
    marca = '    (Variables|Default|SetPalPrevC _c)\n'
    assert marca in s
    salir = ('    (if (and (>= _c 0) %s)\n      (Variables|Default|SetbModoGoma false)\n      %s\n      %s\n      (Development|PrintString "LAB GOMA off color"))\n'
             % (V('bModoGoma'), S('SelectedBrush', V('BrushAntes')), CLIC))
    s = s.replace(marca, salir + marca)
    return s
def perla_tinte():
    s = f6.perla_tinte()
    # envuelto en IsValid(Obj4): la visibilidad del orb va al final del cuerpo. Se agrega antes del cierre del (if (== Est4 2) ...).
    vis = lambda orb, est, arm: ('(Rendering|SetVisibility %s (and %s (and (== %s 2) (== (Class|BPCArmadoV7SC|GetFase %s) 2))))'
                                 % (C(orb), V('bModoGoma'), V(est), V(arm)))
    ap = lambda orb: '(Rendering|Material|SetScalarParameterValueOnMaterials %s "Aparece" (select %s 1.0 0.0))' % (C(orb), V('bModoGoma'))
    extra = '\n        %s\n        %s\n        %s\n        %s' % (vis('OrbR', 'Est0', 'Arm0'), vis('OrbL', 'Est1', 'Arm1'), ap('OrbR'), ap('OrbL'))
    # insertar dentro del :"Is Valid" de Obj4, despues del (if ...) del tinte
    cola = ')))'
    assert s.endswith(cola)
    return s[:-len(cola)] + extra + cola
def lab_prev():
    # el CS aplica las perillas del orb (malla, material, escala): cuando Beltran elija la propuesta de ART solo cambian esos valores
    s = f2.dsl_prev()[:-1]
    for orb in ('OrbR', 'OrbL'):
        s += chr(10) + '  (Components|StaticMesh|SetStaticMesh %s %s)' % (C(orb), V('OrbMalla'))
        s += chr(10) + '  (Rendering|Material|SetMaterial %s 0 %s)' % (C(orb), V('OrbMaterial'))
        s += chr(10) + '  (Transformation|SetRelativeScale3D %s (Math|Vector|MakeVector %s %s %s))' % (C(orb), V('OrbEscala'), V('OrbEscala'), V('OrbEscala'))
    return s + ')'
if __name__ == '__main__':
    F = {'Paleta': paleta(), 'PerlaTinte': perla_tinte(), 'LabPrev': lab_prev()}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': [[n, c, [('Dt', 'float')] if n == 'Paleta' else []] for n, c in F.items()], 'vars': [['bModoGoma', 'bool'], ['BrushAntes', 'int'], ['OrbEscala', 'float']], 'objs': [['OrbMalla', '/Script/Engine.StaticMesh'], ['OrbMaterial', '/Script/Engine.MaterialInterface']]},
              open('../../out/tk42_dsl.json', 'w', encoding='utf-8'))
    print('desbalanceadas', bad); print(F['LabPrev'][-420:])
