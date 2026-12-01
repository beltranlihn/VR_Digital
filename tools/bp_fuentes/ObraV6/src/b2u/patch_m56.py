# patch_m56.py (agente Unreal, 2026-11-21): agrega las maquetas 5 (foco) y 6 (golpear el hang) a ../b3/panel_b3.py
import os
HERE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(HERE, '..', 'b3', 'panel_b3.py')
s = open(p, encoding='utf-8').read()
assert 'Demo5' not in s, 'ya parcheado'

a = "COMPN = set(c['name'] for c in COMPS)"
assert a in s
s = s.replace(a, a + """
# (agente Unreal) maqueta 5: la amebita y sus 6 puntos son esferas con M_MindMote_SC (componentes nuevos del panel)
MOTE_MAT = '/Game/SoulCharger/Mechanics/Mind/Materials/M_MindMote_SC.M_MindMote_SC'
NEW_COMPS = [dict(name=n, mesh='/Engine/BasicShapes/Sphere.Sphere', mat=MOTE_MAT, loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)',
                  scale=(0.05, 0.05, 0.05), coll=False, hidden=False, vis=False) for n in ['Mote'] + ['Pt%d' % i for i in range(6)]]
COMPN |= set(c['name'] for c in NEW_COMPS)""", 1)

COL = lambda c: '(Math|Vector|MakeVector %s %s %s)' % c
names = ['Mote'] + ['Pt%d' % i for i in range(6)]
setcols = '\n  '.join(
    ('(Rendering|Material|SetVectorParameterValueonMaterials (C %(n)s) "Body" %(b)s)\n'
     '  (Rendering|Material|SetVectorParameterValueonMaterials (C %(n)s) "Rim" %(r)s)\n'
     '  (Rendering|Material|SetVectorParameterValueonMaterials (C %(n)s) "Glow" %(g)s)\n'
     '  (Rendering|Material|SetScalarParameterValueonMaterials (C %(n)s) "Seed" %(sd).2f)\n'
     '  (Rendering|SetVisibility (C %(n)s) true false)')
    % dict(n=n, b=COL((0.35, 0.25, 0.55)), r=COL((0.16, 0.12, 0.27)), g=COL((0.95, 0.8, 0.9)), sd=0.13 * i + 0.1)
    for i, n in enumerate(names))
scale_pts = '\n  '.join('(Transformation|SetRelativeScale3D (C Pt%d) (Math|Vector|MakeVector 0.025 0.025 0.025))' % i for i in range(6))
pts = '\n  '.join(
    ('(Transformation|SetRelativeLocation (C Pt%(i)d) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ %(a)d.0 (* 12.0 tt))))) '
     '(+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ %(a)d.0 (* 12.0 tt)))))) false true)\n'
     '  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt%(i)d) "Lit" (* k (+ 0.15 (* 0.85 on))))') % dict(i=i, a=60 * i)
    for i in range(6))

DEMO5 = """(fn Demo5 ()
  (Transformation|SetRelativeLocation (C Mote) (Math|Vector|MakeVector -2.0 6.0 2.0) false true)
  (Transformation|SetRelativeScale3D (C Mote) (Math|Vector|MakeVector 0.07 0.07 0.07))
  SCALEPTS
  SETCOLS
  (Transformation|SetRelativeLocation (C Fig0) (Math|Vector|MakeVector -1.0 -30.0 0.0) false true)
  (Transformation|SetRelativeScale3D (C Fig0) (Math|Vector|MakeVector 0.07 0.07 0.07))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Radius" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Width" 0.4)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Fill" 0.7)
  (Rendering|SetVisibility (C Fig0) true false)
  (Rendering|SetVisibility (C Beam) true false))
""".replace('SCALEPTS', scale_pts).replace('SETCOLS', setcols)

DEMO5T = """;; ciclo de 8 s: la mirada (linea desde el ojo, a la izquierda) llega a la amebita y se posa (1,5 s): la amebita se enciende y
;; los 6 puntos se juntan; a los 5 s la mirada se va hacia arriba (1,5 s) y todo se apaga y se dispersa
(fn Demo5Tick ()
  (bind k (G K))
  (bind tt (G T))
  (bind s (* 8.0 (Math|Float|Fraction (/ tt 8.0))))
  (bind a (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ s 1.5) 0.0 1.0) 2.0))
  (bind b (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 5.0) 1.5) 0.0 1.0) 2.0))
  (bind on (Math|Float|Max(Float) (- a b) 0.0))
  (bind r (- 15.0 (* 6.0 on)))
  (bind py (+ 14.0 (* -8.0 on)))
  (bind pz (+ 22.0 (* -20.0 on)))
  (bind dy (- py -27.0))
  (bind dz pz)
  (Transformation|SetRelativeLocationAndRotation (C Beam) (Math|Vector|MakeVector -0.6 (* 0.5 (+ -27.0 py)) (* 0.5 pz)) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator (* -1.0 (Math|Trig|Atan2(Degrees) dz dy)) 0.0 0.0)) false true)
  (Transformation|SetRelativeScale3D (C Beam) (Math|Vector|MakeVector (/ (Math|Float|Sqrt (+ (* dy dy) (* dz dz))) 100.0) 0.0035 1.0))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Beam) "Fade" (* k (+ 0.35 (* 0.65 on))))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Amount" (* k 0.7))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Mote) "Lit" (* k (+ 0.1 (* 0.9 on))))
  PTS)
""".replace('PTS', pts)

DEMO6 = """(fn Demo6 ()
  SPAWN
  (Transformation|SetActorRelativeRotation (G Ped) (Math|Rotator|MakeRotator 0.0 -75.0 180.0) false true)
  (Transformation|SetRelativeLocation (C Fig0) (Math|Vector|MakeVector -1.0 4.0 -10.0) false true)
  (Transformation|SetRelativeScale3D (C Fig0) (Math|Vector|MakeVector 0.18 0.18 0.18))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Radius" 0.0)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Width" 0.35)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Fill" 0.6)
  (Rendering|SetVisibility (C Fig0) true false)
  (Transformation|SetRelativeLocation (C Fig1) (Math|Vector|MakeVector -1.5 4.0 -10.0) false true)
  (Transformation|SetRelativeScale3D (C Fig1) (Math|Vector|MakeVector 0.5 0.5 0.5))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Fill" 0.0)
  (Rendering|SetVisibility (C Fig1) true false))
"""

DEMO6T = """;; ciclo de 4 s: el mando baja y toca el disco (onda chica), rebota, vuelve a tocar (onda grande) y se va
(fn Demo6Tick ()
  (bind k (G K))
  (bind s (* 4.0 (Math|Float|Fraction (/ (G T) 4.0))))
  (bind d1 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ s 0.9) 0.0 1.0) 2.0))
  (bind u1 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 1.0) 0.5) 0.0 1.0) 2.0))
  (bind d2 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 1.6) 0.5) 0.0 1.0) 2.0))
  (bind u2 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 2.4) 1.2) 0.0 1.0) 2.0))
  (bind h (+ (* 20.0 (- 1.0 d1)) (+ (* 7.0 (- u1 d2)) (* 20.0 u2))))
  (Transformation|SetActorRelativeLocation (G Ped) (Math|Vector|MakeVector -4.0 4.0 (+ -4.0 h)) false true)
  (Transformation|SetActorScale3D (G Ped) (Math|Vector|MakeVector (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001))))
  (bind c1 (Math|Float|Clamp(Float) (/ (- s 0.9) 0.8) 0.0 1.0))
  (bind c2 (Math|Float|Clamp(Float) (/ (- s 2.1) 1.3) 0.0 1.0))
  (bind w1 (< s 2.0))
  (bind cw (select w1 c1 c2))
  (bind g (Math|Float|Clamp(Float) (* 20.0 (- s (select w1 0.9 2.1))) 0.0 1.0))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Radius" (select w1 (+ 0.08 (* 0.22 c1)) (+ 0.1 (* 0.4 c2))))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Width" (select w1 0.05 0.08))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Amount" (* k (* g (- 1.0 cw))))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Amount" (* k (+ 0.5 (* 0.5 (Math|Float|Max(Float) (- 1.0 (* 3.0 (Math|Float|Abs (- s 0.95)))) (- 1.0 (* 3.0 (Math|Float|Abs (- s 2.15))))))))))
"""

a = "src = open(os.path.join(SRC, 't13', 'panel_src.dsl'), encoding='utf-8').read()"
assert a in s
block = ("# ---- (agente Unreal, 2026-11-21) maquetas 5 (foco, Loving) y 6 (golpear el hang, Attracting), plan §1.6\n"
         "C['Demo5'] = %r\nC['Demo5Tick'] = %r\nC['Demo6'] = %r.replace('SPAWN', SPAWNPED)\nC['Demo6Tick'] = %r\n\n" % (DEMO5, DEMO5T, DEMO6, DEMO6T))
s = s.replace(a, block + a, 1)

nl = '\\n'
old = "'%s  (if (== Demo 1)%s    (CallFunction|Demo1))%s  (if (== Demo 4)%s    (CallFunction|Demo4)))%s'" % (nl, nl, nl, nl, nl)
assert old in s, 'PanelDemo'
new = "'%s  (if (== Demo 1)%s    (CallFunction|Demo1))%s  (if (== Demo 4)%s    (CallFunction|Demo4))%s  (if (== Demo 5)%s    (CallFunction|Demo5))%s  (if (== Demo 6)%s    (CallFunction|Demo6)))%s'" % ((nl,) * 9)
s = s.replace(old, new, 1)
old = "'  (if (== id 1)%s    (CallFunction|Demo1Tick))%s  (if (== id 4)%s    (CallFunction|Demo4Tick))%s'" % (nl, nl, nl, nl)
assert old in s, 'DemoTick'
new = "'  (if (== id 1)%s    (CallFunction|Demo1Tick))%s  (if (== id 4)%s    (CallFunction|Demo4Tick))%s  (if (== id 5)%s    (CallFunction|Demo5Tick))%s  (if (== id 6)%s    (CallFunction|Demo6Tick))%s'" % ((nl,) * 8)
s = s.replace(old, new, 1)
old = "vars=[], comps=[], cdo={},\n                        funcs=[['Demo1', []], ['Demo1Tick', []], ['Demo4', []], ['Demo4Tick', []]])]},"
assert old in s, 'spec'
s = s.replace(old, "vars=[], comps=NEW_COMPS, cdo={},\n                        funcs=[['Demo1', []], ['Demo1Tick', []], ['Demo4', []], ['Demo4Tick', []], ['Demo5', []], ['Demo5Tick', []], ['Demo6', []], ['Demo6Tick', []]])]},", 1)
old = "order = ['Demo1', 'Demo1Tick', 'Demo4', 'Demo4Tick', 'PanelDemo', 'DemoTick']"
assert old in s, 'order'
s = s.replace(old, "order = ['Demo1', 'Demo1Tick', 'Demo4', 'Demo4Tick', 'Demo5', 'Demo5Tick', 'Demo6', 'Demo6Tick', 'PanelDemo', 'DemoTick']", 1)
open(p, 'w', encoding='utf-8').write(s)
print('ok')
