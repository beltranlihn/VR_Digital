# tk42c_refactor.py (MEC 03:15) · TK-42: refactor de OrbAnim en funciones CHICAS (la escritura de OrbAnim tardo 188 s: peligro de crash).
# APLICAR SOLO si QA o Beltran piden un cambio del orb. Si QA pasa, no se toca.
# Genera out/tk42c_dsl.json con:
#   OrbPieza(C, P, Xab, Rab): la curva del LEEME para UNA pieza (back(p,k) con binds locales) -> SetRelativeTransform(C, T(X) R_X(roll) S(esc)).
#   OrbAnim(Dt): OrbT (unico escritor) + 4 llamadas a OrbPieza (con keywords: las funciones propias se leen posicionales, se escriben con
#                keywords) + la visibilidad. Cada grafo < 2.500 caracteres (antes OrbAnim tenia ~11.000).
# Aplicacion (neutro, una llamada por paso, nunca vaciar y escribir en la misma): 1) add_function_graph OrbPieza + params (C objeto
# StaticMeshComponent, P/Xab/Rab float) y compilar · 2) escribir OrbPieza · 3) vaciar OrbAnim · 4) escribir OrbAnim, compilar, guardar.
import json
from tk39_gen import V, C
def clamp(e, a, b): return '(Math|Float|Clamp(Float) %s %s %s)' % (e, a, b)
def back(k):
    return '(+ 1.0 (+ (* %s (* _q (* _q _q))) (* %s (* _q _q))))' % (k + 1.0, k)
ORB_PIEZA = ('(fn OrbPieza (C P Xab Rab)\n'
             '  (bind _q (- P 1.0))\n'
             '  (bind _e (Math|Float|Max(Float) 0.0 ' + back(1.25) + '))\n'
             '  (Transformation|SetRelativeTransform C (Math|Transform|MakeTransform (Math|Vector|MakeVector (* Xab (- 1.0 ' + back(0.55) + ')) 0.0 0.0) '
             '(Math|Rotator|MakeRotator (* Rab (- 1.0 ' + back(0.9) + ')) 0.0 0.0) (Math|Vector|MakeVector _e _e _e))))')
def orb_anim():
    s = '(fn OrbAnim (Dt)\n'
    s += '  (Variables|Default|SetOrbT %s)\n' % clamp('(+ %s (select %s Dt (* Dt -1.4)))' % (V('OrbT'), V('bModoGoma')), 0.0, 0.35)
    pc = clamp('(/ %s 0.25)' % V('OrbT'), 0.0, 1.0)
    pf = clamp('(/ (- %s 0.1) 0.25)' % V('OrbT'), 0.0, 1.0)
    for lado in ('R', 'L'):
        s += '  (CallFunction|OrbPieza :C %s :P %s :Xab -1.2 :Rab 70.0)\n' % (C('Orb' + lado), pc)
        s += '  (CallFunction|OrbPieza :C %s :P %s :Xab 1.2 :Rab -70.0)\n' % (C('Orb' + lado + 'Cara'), pf)
    for lado, est, arm in (('R', 'Est0', 'Arm0'), ('L', 'Est1', 'Arm1')):
        vis = '(and (> %s 0.0) (and (== %s 2) (== (Class|BPCArmadoV7SC|GetFase %s) 2)))' % (V('OrbT'), V(est), V(arm))
        s += '  (Rendering|SetVisibility %s %s)\n  (Rendering|SetVisibility %s %s)\n' % (C('Orb' + lado), vis, C('Orb' + lado + 'Cara'), vis)
    return s.rstrip('\n') + ')'
if __name__ == '__main__':
    F = {'OrbPieza': ORB_PIEZA, 'OrbAnim': orb_anim()}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': [[n, c, ([('C', 'smc'), ('P', 'float'), ('Xab', 'float'), ('Rab', 'float')] if n == 'OrbPieza' else [('Dt', 'float')])] for n, c in F.items()]},
              open('../../out/tk42c_dsl.json', 'w', encoding='utf-8'))
    print('desbalanceadas', bad, {n: len(c) for n, c in F.items()})
    # la misma curva que tk42b (y que la tabla del LEEME): control numerico
    def b(p, k): return 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2
    for t in (0.05, 0.15, 0.25):
        p = min(1, max(0, t / 0.25)); print(t, round(-1.2 * (1 - b(p, 0.55)), 3), round(70 * (1 - b(p, 0.9)), 1), round(max(0, b(p, 1.25)), 3))
