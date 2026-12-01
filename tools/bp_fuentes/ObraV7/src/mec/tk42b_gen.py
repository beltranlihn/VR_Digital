# tk42b_gen.py (MEC 02:50) · TK-42: orb A "guijarro sellado" (ART, import_cm/MandoV2/OrbGoma/LEEME.md).
# OrbAnim(Dt) = UNICO escritor de la pose y la visibilidad del orb. OrbT avanza en goma (cierre 0,35 s) y retrocede x1,4 al salir (apertura 0,25 s:
# la misma curva al reves). Por pieza: p = prog(t), X = Xab(1-back(p,0,55)), Roll = Rab(1-back(p,0,9)), esc = max(0, back(p,1,25)).
# Relativa a la perla: T(X) R_X(roll) S(esc) = MakeTransform((X,0,0), MakeRotator(roll,0,0), esc). Cuerpo: Xab -1,2, Rab +70, p en [0; 0,25].
# Cara: Xab +1,2, Rab -70, p en [0,10; 0,35].
import json, tk39_gen_fase6 as f6
from tk39_gen import V, C
def clamp(e, a, b): return '(Math|Float|Clamp(Float) %s %s %s)' % (e, a, b)
def back(p, k):
    q = '(- %s 1.0)' % p
    return '(+ 1.0 (+ (* %s (* %s (* %s %s))) (* %s (* %s %s))))' % (k + 1.0, q, q, q, k, q, q)
def pieza(comp, p, xab, rab):
    x = '(* %s (- 1.0 %s))' % (xab, back(p, 0.55))
    r = '(* %s (- 1.0 %s))' % (rab, back(p, 0.9))
    e = '(Math|Float|Max(Float) 0.0 %s)' % back(p, 1.25)
    return ('  (Transformation|SetRelativeTransform %s (Math|Transform|MakeTransform (Math|Vector|MakeVector %s 0.0 0.0) (Math|Rotator|MakeRotator %s 0.0 0.0) (Math|Vector|MakeVector %s %s %s)))\n'
            % (C(comp), x, r, e, e, e))
def orb_anim():
    s = '(fn OrbAnim (Dt)\n'
    s += '  (Variables|Default|SetOrbT %s)\n' % clamp('(+ %s (select %s Dt (* Dt -1.4)))' % (V('OrbT'), V('bModoGoma')), 0.0, 0.35)
    pc = clamp('(/ %s 0.25)' % V('OrbT'), 0.0, 1.0)
    pf = clamp('(/ (- %s 0.1) 0.25)' % V('OrbT'), 0.0, 1.0)
    for lado in ('R', 'L'):
        s += pieza('Orb' + lado, pc, -1.2, 70.0)
        s += pieza('Orb' + lado + 'Cara', pf, 1.2, -70.0)
    for lado, est, arm in (('R', 'Est0', 'Arm0'), ('L', 'Est1', 'Arm1')):
        vis = '(and (> %s 0.0) (and (== %s 2) (== (Class|BPCArmadoV7SC|GetFase %s) 2)))' % (V('OrbT'), V(est), V(arm))
        s += '  (Rendering|SetVisibility %s %s)\n  (Rendering|SetVisibility %s %s)\n' % (C('Orb' + lado), vis, C('Orb' + lado + 'Cara'), vis)
    return s.rstrip('\n') + ')'
if __name__ == '__main__':
    F = {'OrbAnim': orb_anim(), 'PerlaTinte': f6.perla_tinte()}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    json.dump({'funcs': [[n, c, [('Dt', 'float')] if n == 'OrbAnim' else []] for n, c in F.items()]}, open('../../out/tk42b_dsl.json', 'w', encoding='utf-8'))
    print('desbalanceadas', bad, {n: len(c) for n, c in F.items()})
    # control de la curva contra la tabla del LEEME (t = 0,05 / 0,15 / 0,25)
    def b(p, k): return 1 + (k + 1) * (p - 1) ** 3 + k * (p - 1) ** 2
    for t in (0.05, 0.15, 0.25):
        p = min(1, max(0, t / 0.25)); print(t, 'cuerpo X', round(-1.2 * (1 - b(p, 0.55)), 3), 'roll', round(70 * (1 - b(p, 0.9)), 1), 'esc', round(max(0, b(p, 1.25)), 3))
