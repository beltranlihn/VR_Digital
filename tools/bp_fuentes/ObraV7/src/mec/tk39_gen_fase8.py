# tk39_gen_fase8.py (MEC 00:55) · TK-39: la correccion por mano tambien en el mando L y el sensor L, y PrintString LAB GRIP.
# AjusteDerecha (A) es la correccion de la DERECHA (paleta). En la izquierda va D = espejo(A^-1) (verificado: con el valor por defecto
# reproduce EXACTO la pose L medida del SeqRig de la Obra a partir de la R). La inversa se arma con nodos ya usados (sin InvertTransform):
#   A^-1: loc = InverseTransformLocation(A, 0) · rot = MakeRotFromXZ(InverseTransformDirection(A, X), InverseTransformDirection(A, Z)).
#   D = espejo(A^-1) (loc * (1,-1,1), rot = MakeRotFromXZ(Sy X, Sy Z), escala 1).
#   PoseDe1 = ComposeTransforms(espejo(PoseMando) o K1, D) · PoseDe3 = ComposeTransforms(espejo(PoseSensor), D)  (D en el marco del grip).
# GripPrint: cada 1 s, 'LAB GRIP R rot ' + rotacion de mundo del grip derecho, y lo mismo con el izquierdo. Ids sin verificar como
# marcadores <ROT2STR>, <APPEND>, <GETWROT>: los resuelve tk39_ajuste_l.py (fase 'ids') con find_node_types antes de escribir.
import json, tk39_gen as g
from tk39_gen import V, vec, TL, TD
M = vec(1.0, -1.0, 1.0)
def rxz(x, z): return '(Math|Rotator|MakeRotfromXZ %s %s)' % (x, z)
def D():
    A = V('AjusteDerecha')
    inv_loc = '(Math|Transform|InverseTransformLocation %s %s)' % (A, vec(0.0, 0.0, 0.0))
    ix = '(Math|Transform|InverseTransformDirection %s %s)' % (A, vec(1.0, 0.0, 0.0))
    iz = '(Math|Transform|InverseTransformDirection %s %s)' % (A, vec(0.0, 0.0, 1.0))
    # espejo de A^-1: sus ejes X y Z ya son ix e iz (unitarios); se reflejan en Y. Solo nodos ya probados en el lab.
    x2 = '(* %s %s)' % (ix, M)
    z2 = '(* %s %s)' % (iz, M)
    return '(Math|Transform|MakeTransform (* %s %s) %s (Math|Vector|MakeVector 1.0 1.0 1.0))' % (inv_loc, M, rxz(x2, z2))
def posede(k):
    base = g.espejo(V('PoseMando'), True) if k == 1 else g.espejo(V('PoseSensor'), False)
    return '(fn PoseDe%d ()\n  (Variables|Default|SetPoseTmp (Math|Transform|ComposeTransforms %s %s)))' % (k, base, D())
def grip_print():
    linea = lambda lado, grip: '(Development|PrintString (<APPEND> "LAB GRIP %s rot " (<ROT2STR> (<GETWROT> %s))))' % (lado, V(grip))
    s = '(fn GripPrint ()\n  (if (> (- %s %s) 1.0)\n' % (V('T'), V('GripT'))
    s += '    (Variables|Default|SetGripT %s)\n' % V('T')
    s += '    (Utilities|IsValid %s\n      (:"Is Valid"\n        %s\n        (Utilities|IsValid %s\n          (:"Is Valid"\n            %s))))))' % (V('GripR'), linea('R', 'GripR'), V('GripL'), linea('L', 'GripL'))
    return s
if __name__ == '__main__':
    F = {'PoseDe1': posede(1), 'PoseDe3': posede(3), 'GripPrint': grip_print()}
    out = {'funcs': [[n, c, []] for n, c in F.items()], 'vars': [['GripT', 'float']], 'reescribir': ['PoseDe1', 'PoseDe3']}
    json.dump(out, open('../../out/tk39_dsl_f8.json', 'w', encoding='utf-8'))
    print({n: (c.count('('), c.count(')')) for n, c in F.items()})
