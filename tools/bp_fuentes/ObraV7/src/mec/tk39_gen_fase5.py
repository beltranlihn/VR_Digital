# tk39_gen_fase5.py (MEC 21:00) · TK-39: guardas IsValid sobre Obj0..4 (director: si un componente se reescribe en PIE salen 45 "Accessed None"
# y la mano vuelve a verse). LabPrev (CS) NO lee objetos (solo PF/PO/PrevPunta): no cambia. Se protegen las que leen Obj<k>/Arm<k>:
#  Paso0..4 y Toque0..4 (cuerpo entero dentro de IsValid(Obj<k>)), Paleta (IsValid(Obj4) e IsValid(Obj0)), PerlaTinte (IsValid(Obj4)).
# IsValid es nodo de ramas: va como UNICA sentencia de la funcion (todo lo demas adentro de "Is Valid").
import json, tk39_gen as g, tk39_gen_fase3 as f3, tk39_gen_fase4 as f4
from tk39_gen import V
def envolver(code, objs):
    # (fn N (params)\n  cuerpo...) -> (fn N (params)\n  (IsValid O1 (:"Is Valid" (IsValid O2 (:"Is Valid" cuerpo...)))))
    i = code.index('\n'); cab, cuerpo = code[:i], code[i + 1:]
    assert cuerpo.endswith(')'); cuerpo = cuerpo[:-1]
    for o in reversed(objs):
        cuerpo = '  (Utilities|IsValid %s\n    (:"Is Valid"\n%s))' % (V(o), '\n'.join('    ' + l for l in cuerpo.split('\n')))
    return cab + '\n' + cuerpo + ')'
PERLA_TINTE = ('(fn PerlaTinte ()\n  (bind _pal (Utilities|Casting|CastToBP_DrawPalette_SC (Variables|Default|GetObj4)))\n  (if (== (Variables|Default|GetEst4) 2)\n'
               '    (Rendering|Material|SetVectorParameterValueOnMaterials (Variables|Default|GetPunta) "ColorPincel" (Math|Conversions|ToVector(LinearColor) (Utilities|Array|Get(acopy) (Class|BPDrawPaletteSC|GetKeyColors _pal) (Class|BPDrawPaletteSC|GetSelectedColor _pal))))))')
def funciones():
    F = {}
    for k in range(5):
        F['Paso%d' % k] = envolver(f3.dsl_paso4_ancla() if k == 4 else g.dsl_paso(k), ['Obj%d' % k])
        F['Toque%d' % k] = envolver(f3.dsl_toque4() if k == 4 else g.dsl_toque(k), ['Obj%d' % k])
    F['Paleta'] = envolver(f4.dsl_paleta(False), ['Obj4', 'Obj0'])
    F['PerlaTinte'] = envolver(PERLA_TINTE, ['Obj4'])
    return F
if __name__ == '__main__':
    F = funciones()
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    out = {'funcs': [[n, c, [('Dt', 'float')] if n == 'Paleta' else []] for n, c in F.items()], 'reescribir': list(F.keys())}
    json.dump(out, open('../../out/tk39_dsl_f5.json', 'w', encoding='utf-8'))
    print('funciones', len(F), 'desbalanceadas', bad); print(F['Toque1'][:400])
