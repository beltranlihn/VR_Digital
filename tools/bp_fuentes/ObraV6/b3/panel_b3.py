# panel_b3.py (2026-11-21, B3) - maquetas 1 y 4 de BP_InstrPanel_V6_SC, en el mismo lenguaje de t13/panel_src.dsl (G/S/C/WR).
#   python panel_b3.py -> spec_panel_b3.json (4 funciones nuevas) + panel_b3_dsl.json (las 4 + PanelDemo y DemoTick REESCRITAS)
# t13/ no se toca (lo construyo el agente de Unreal): PanelDemo y DemoTick se leen de t13/panel_src.dsl y se les agregan las
# ramas 1 y 4. Como el panel es un BP nuevo de la V6, esas dos se reescriben en su grafo vaciado (regla 10 del plan).
#   1  (Hall, la mano) el mando se acerca a una luz y la toca: la luz se enciende al contacto (ciclo de 4 s)
#   4  (Recognizing) el torso con el punto en el CORAZON (tools/obra_v6/out/torso_anclas_v6.json): el mando se apoya ahi y el
#      punto pasa a un aro que LATE (1 Hz, o SetLive(R) con el latido real, como la 3 respira)
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(SRC, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(SRC, 't13'))
from panel_spec import VARS, COMPS   # sin efectos al importar

ANC = json.load(open(os.path.join(ROOT, 'tools', 'obra_v6', 'out', 'torso_anclas_v6.json'), encoding='utf-8'))
# el torso de la maqueta 3 va en (1, -12, 4) con escala 0,46 (plano de 46 cm); las anclas estan en cm sobre un plano de 40 cm
K_T = 46.0 / ANC['plano_cm']
HY = -12.0 + ANC['corazon']['cm_desde_centro']['derecha'] * K_T          # +Y del panel = derecha de la imagen
HZ = 4.0 + ANC['corazon']['cm_desde_centro']['arriba'] * K_T
CAT = {(n[1:] if (n.startswith('b') and n[1:2].isupper()) else n): c for n, t, c, ed, arr in VARS}
COMPN = set(c['name'] for c in COMPS)
# (agente Unreal) maqueta 5: la amebita y sus 6 puntos son esferas con M_MindMote_SC (componentes nuevos del panel)
MOTE_MAT = '/Game/SoulCharger/Mechanics/Mind/Materials/M_MindMote_SC.M_MindMote_SC'
NEW_COMPS = [dict(name=n, mesh='/Engine/BasicShapes/Sphere.Sphere', mat=MOTE_MAT, loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)',
                  scale=(0.05, 0.05, 0.05), coll=False, hidden=False, vis=False) for n in ['Mote'] + ['Pt%d' % i for i in range(6)]]
COMPN |= set(c['name'] for c in NEW_COMPS)


def expand(code):
    def var(n):
        if n not in CAT: raise SystemExit('variable del panel desconocida: ' + n)
        return '(Variables|%s|Get%s)' % (CAT[n], n)

    def setter(m):
        if m.group(1) not in CAT: raise SystemExit('variable del panel desconocida: ' + m.group(1))
        return '(Variables|%s|Set%s ' % (CAT[m.group(1)], m.group(1))

    def comp(m):
        if m.group(1) not in COMPN: raise SystemExit('componente desconocido: ' + m.group(1))
        return '(Variables|Default|Get%s)' % m.group(1)
    code = re.sub(r'\(C ([A-Za-z0-9]+)\)', comp, code)
    code = re.sub(r'\(WR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|SetArrayElem ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(G ([A-Za-z0-9]+)\)', lambda m: var(m.group(1)), code)
    code = re.sub(r'\(S ([A-Za-z0-9]+) ', setter, code)
    return code


SPAWNPED = '\n  '.join(['(bind _ped (Game|SpawnActorfromClass "/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C" (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation self)) "AlwaysSpawn"))',
                        '(Variables|Default|SetPed _ped)', '(Collision|SetActorEnableCollision _ped false)',
                        '(Class|BPQuestCtrlSC|SetLeft :self _ped :bLeft false)', '(Class|BPQuestCtrlSC|ApplyHand _ped)',
                        '(Class|BPQuestCtrlSC|SetTrigger :self _ped :Amount 0.0)', '(Class|BPQuestCtrlSC|ApplyTrigger _ped)',
                        '(Transformation|AttachActorToActor :self _ped :ParentActor self :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)'])
C = {}
C['Demo1'] = '''(fn Demo1 ()
  %s
  (Transformation|SetRelativeLocation (C Fig1) (Math|Vector|MakeVector -1.0 -8.0 4.0) false true)
  (Transformation|SetRelativeScale3D (C Fig1) (Math|Vector|MakeVector 0.18 0.18 0.18))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Radius" 0.3)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Width" 0.3)
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Fill" 0.6)
  (Rendering|SetVisibility (C Fig1) true false))
''' % SPAWNPED
C['Demo1Tick'] = ''';; ciclo de 4 s: el mando entra desde la derecha (1,6 s), toca la luz (se enciende y crece), se queda y sale (1 s)
(fn Demo1Tick ()
  (bind k (G K))
  (bind s (* 4.0 (Math|Float|Fraction (/ (G T) 4.0))))
  (bind a (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ s 1.6) 0.0 1.0) 2.0))
  (bind b (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 2.8) 1.0) 0.0 1.0) 2.0))
  (bind ka (Math|Float|Max(Float) (- a b) 0.0))
  (bind pin (Math|Vector|MakeVector -4.0 -2.0 1.0))
  (bind pout (Math|Vector|MakeVector -3.0 26.0 -12.0))
  (Transformation|SetActorRelativeLocation (G Ped) (+ pout (* (- pin pout) ka)) false true)
  (Transformation|SetActorRelativeRotation (G Ped) (Math|Rotator|Lerp(Rotator) (G RestRot) (Math|Rotator|MakeRotator 0.0 -30.0 160.0) ka true) false true)
  (Transformation|SetActorScale3D (G Ped) (Math|Vector|MakeVector (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001))))
  (bind c (* (Math|Float|Clamp(Float) (/ (- s 1.4) 0.4) 0.0 1.0) (- 1.0 b)))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Radius" (+ 0.3 (* 0.15 c)))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Amount" (* k (+ 0.45 (* 0.55 c)))))
'''
C['Demo4'] = '''(fn Demo4 ()
  %s
  (Transformation|SetRelativeLocation (C Torso) (Math|Vector|MakeVector 1.0 -12.0 4.0) false true)
  (Transformation|SetRelativeScale3D (C Torso) (Math|Vector|MakeVector 0.46 0.46 1.0))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Torso) "Fade" 0.0)
  (Rendering|SetVisibility (C Torso) true false)
  (Transformation|SetRelativeLocation (C Fig0) (Math|Vector|MakeVector -9.0 %.2f %.2f) false true)
  (Transformation|SetRelativeScale3D (C Fig0) (Math|Vector|MakeVector 0.34 0.34 0.34))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Fill" 0.0)
  (Rendering|SetVisibility (C Fig0) true false))
''' % (SPAWNPED, HY, HZ)
C['Demo4Tick'] = ''';; como la 3 (ciclo de 7 s: entra, se apoya, sale) con el punto en el corazon; el aro LATE a 1 Hz o con SetLive(R) (el latido real)
(fn Demo4Tick ()
  (bind k (G K))
  (bind tt (G T))
  (bind s (* 7.0 (Math|Float|Fraction (/ tt 7.0))))
  (bind a (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ s 1.6) 0.0 1.0) 2.0))
  (bind b (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 5.4) 1.2) 0.0 1.0) 2.0))
  (bind ka (Math|Float|Max(Float) (- a b) 0.0))
  (bind pin (Math|Vector|MakeVector -4.0 %(hy).2f %(hz).2f))
  (bind pout (Math|Vector|MakeVector -3.0 26.0 -14.0))
  (Transformation|SetActorRelativeLocation (G Ped) (+ pout (* (- pin pout) ka)) false true)
  (Transformation|SetActorRelativeRotation (G Ped) (Math|Rotator|Lerp(Rotator) (G RestRot) (Math|Rotator|MakeRotator 0.0 -80.0 180.0) ka true) false true)
  (Transformation|SetActorScale3D (G Ped) (Math|Vector|MakeVector (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001))))
  (bind c (Math|Float|Clamp(Float) (/ (- s 1.6) 0.6) 0.0 1.0))
  (bind beat (+ 0.26 (* 0.1 (Math|Float|Max(Float) (- 1.0 (* 4.0 (Math|Float|Fraction tt))) 0.0))))
  (bind live (Math|Float|Clamp(Float) (select (>= (G LiveSet) 0.0) (G LiveSet) beat) 0.12 0.45))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Radius" (* live (* c (- 1.0 b))))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Width" (+ 0.04 (* 0.1 (- 1.0 (* c (- 1.0 b))))))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Amount" (* k 0.9))
  (Rendering|Material|SetScalarParameterValueonMaterials (C Torso) "Fade" k))
''' % dict(hy=HY, hz=HZ)

# ---- (agente Unreal, 2026-11-21) maquetas 5 (foco, Loving) y 6 (golpear el hang, Attracting), plan §1.6
C['Demo5'] = '(fn Demo5 ()\n  (Transformation|SetRelativeLocation (C Mote) (Math|Vector|MakeVector -2.0 6.0 2.0) false true)\n  (Transformation|SetRelativeScale3D (C Mote) (Math|Vector|MakeVector 0.07 0.07 0.07))\n  (Transformation|SetRelativeScale3D (C Pt0) (Math|Vector|MakeVector 0.025 0.025 0.025))\n  (Transformation|SetRelativeScale3D (C Pt1) (Math|Vector|MakeVector 0.025 0.025 0.025))\n  (Transformation|SetRelativeScale3D (C Pt2) (Math|Vector|MakeVector 0.025 0.025 0.025))\n  (Transformation|SetRelativeScale3D (C Pt3) (Math|Vector|MakeVector 0.025 0.025 0.025))\n  (Transformation|SetRelativeScale3D (C Pt4) (Math|Vector|MakeVector 0.025 0.025 0.025))\n  (Transformation|SetRelativeScale3D (C Pt5) (Math|Vector|MakeVector 0.025 0.025 0.025))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Mote) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Mote) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Mote) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Mote) "Seed" 0.10)\n  (Rendering|SetVisibility (C Mote) true false)\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt0) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt0) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt0) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt0) "Seed" 0.23)\n  (Rendering|SetVisibility (C Pt0) true false)\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt1) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt1) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt1) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt1) "Seed" 0.36)\n  (Rendering|SetVisibility (C Pt1) true false)\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt2) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt2) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt2) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt2) "Seed" 0.49)\n  (Rendering|SetVisibility (C Pt2) true false)\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt3) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt3) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt3) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt3) "Seed" 0.62)\n  (Rendering|SetVisibility (C Pt3) true false)\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt4) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt4) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt4) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt4) "Seed" 0.75)\n  (Rendering|SetVisibility (C Pt4) true false)\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt5) "Body" (Math|Vector|MakeVector 0.35 0.25 0.55))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt5) "Rim" (Math|Vector|MakeVector 0.16 0.12 0.27))\n  (Rendering|Material|SetVectorParameterValueonMaterials (C Pt5) "Glow" (Math|Vector|MakeVector 0.95 0.8 0.9))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt5) "Seed" 0.88)\n  (Rendering|SetVisibility (C Pt5) true false)\n  (Transformation|SetRelativeLocation (C Fig0) (Math|Vector|MakeVector -1.0 -30.0 0.0) false true)\n  (Transformation|SetRelativeScale3D (C Fig0) (Math|Vector|MakeVector 0.07 0.07 0.07))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Radius" 0.0)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Width" 0.4)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Fill" 0.7)\n  (Rendering|SetVisibility (C Fig0) true false)\n  (Rendering|SetVisibility (C Beam) true false))\n'
C['Demo5Tick'] = ';; ciclo de 8 s: la mirada (linea desde el ojo, a la izquierda) llega a la amebita y se posa (1,5 s): la amebita se enciende y\n;; los 6 puntos se juntan; a los 5 s la mirada se va hacia arriba (1,5 s) y todo se apaga y se dispersa\n(fn Demo5Tick ()\n  (bind k (G K))\n  (bind tt (G T))\n  (bind s (* 8.0 (Math|Float|Fraction (/ tt 8.0))))\n  (bind a (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ s 1.5) 0.0 1.0) 2.0))\n  (bind b (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 5.0) 1.5) 0.0 1.0) 2.0))\n  (bind on (Math|Float|Max(Float) (- a b) 0.0))\n  (bind r (- 15.0 (* 6.0 on)))\n  (bind py (+ 14.0 (* -8.0 on)))\n  (bind pz (+ 22.0 (* -20.0 on)))\n  (bind dy (- py -27.0))\n  (bind dz pz)\n  (Transformation|SetRelativeLocationAndRotation (C Beam) (Math|Vector|MakeVector -0.6 (* 0.5 (+ -27.0 py)) (* 0.5 pz)) (Math|Rotator|CombineRotators (Math|Rotator|MakeRotator 90.0 0.0 90.0) (Math|Rotator|MakeRotator (* -1.0 (Math|Trig|Atan2(Degrees) dz dy)) 0.0 0.0)) false true)\n  (Transformation|SetRelativeScale3D (C Beam) (Math|Vector|MakeVector (/ (Math|Float|Sqrt (+ (* dy dy) (* dz dz))) 100.0) 0.0035 1.0))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Beam) "Fade" (* k (+ 0.35 (* 0.65 on))))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Amount" (* k 0.7))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Mote) "Lit" (* k (+ 0.1 (* 0.9 on))))\n  (Transformation|SetRelativeLocation (C Pt0) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ 0.0 (* 12.0 tt))))) (+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ 0.0 (* 12.0 tt)))))) false true)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt0) "Lit" (* k (+ 0.15 (* 0.85 on))))\n  (Transformation|SetRelativeLocation (C Pt1) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ 60.0 (* 12.0 tt))))) (+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ 60.0 (* 12.0 tt)))))) false true)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt1) "Lit" (* k (+ 0.15 (* 0.85 on))))\n  (Transformation|SetRelativeLocation (C Pt2) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ 120.0 (* 12.0 tt))))) (+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ 120.0 (* 12.0 tt)))))) false true)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt2) "Lit" (* k (+ 0.15 (* 0.85 on))))\n  (Transformation|SetRelativeLocation (C Pt3) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ 180.0 (* 12.0 tt))))) (+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ 180.0 (* 12.0 tt)))))) false true)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt3) "Lit" (* k (+ 0.15 (* 0.85 on))))\n  (Transformation|SetRelativeLocation (C Pt4) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ 240.0 (* 12.0 tt))))) (+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ 240.0 (* 12.0 tt)))))) false true)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt4) "Lit" (* k (+ 0.15 (* 0.85 on))))\n  (Transformation|SetRelativeLocation (C Pt5) (Math|Vector|MakeVector -2.0 (+ 6.0 (* r (Math|Trig|Cos(Degrees) (+ 300.0 (* 12.0 tt))))) (+ 2.0 (* r (Math|Trig|Sin(Degrees) (+ 300.0 (* 12.0 tt)))))) false true)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Pt5) "Lit" (* k (+ 0.15 (* 0.85 on)))))\n'
C['Demo6'] = '(fn Demo6 ()\n  SPAWN\n  (Transformation|SetActorRelativeRotation (G Ped) (Math|Rotator|MakeRotator 0.0 -75.0 180.0) false true)\n  (Transformation|SetRelativeLocation (C Fig0) (Math|Vector|MakeVector -1.0 4.0 -10.0) false true)\n  (Transformation|SetRelativeScale3D (C Fig0) (Math|Vector|MakeVector 0.18 0.18 0.18))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Radius" 0.0)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Width" 0.35)\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Fill" 0.6)\n  (Rendering|SetVisibility (C Fig0) true false)\n  (Transformation|SetRelativeLocation (C Fig1) (Math|Vector|MakeVector -1.5 4.0 -10.0) false true)\n  (Transformation|SetRelativeScale3D (C Fig1) (Math|Vector|MakeVector 0.5 0.5 0.5))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Fill" 0.0)\n  (Rendering|SetVisibility (C Fig1) true false))\n'.replace('SPAWN', SPAWNPED)
C['Demo6Tick'] = ';; ciclo de 4 s: el mando baja y toca el disco (onda chica), rebota, vuelve a tocar (onda grande) y se va\n(fn Demo6Tick ()\n  (bind k (G K))\n  (bind s (* 4.0 (Math|Float|Fraction (/ (G T) 4.0))))\n  (bind d1 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ s 0.9) 0.0 1.0) 2.0))\n  (bind u1 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 1.0) 0.5) 0.0 1.0) 2.0))\n  (bind d2 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 1.6) 0.5) 0.0 1.0) 2.0))\n  (bind u2 (Math|Float|FInterpEaseinOut 0.0 1.0 (Math|Float|Clamp(Float) (/ (- s 2.4) 1.2) 0.0 1.0) 2.0))\n  (bind h (+ (* 20.0 (- 1.0 d1)) (+ (* 7.0 (- u1 d2)) (* 20.0 u2))))\n  (Transformation|SetActorRelativeLocation (G Ped) (Math|Vector|MakeVector -4.0 4.0 (+ -4.0 h)) false true)\n  (Transformation|SetActorScale3D (G Ped) (Math|Vector|MakeVector (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001)) (* (G PedScale) (Math|Float|Max(Float) k 0.001))))\n  (bind c1 (Math|Float|Clamp(Float) (/ (- s 0.9) 0.8) 0.0 1.0))\n  (bind c2 (Math|Float|Clamp(Float) (/ (- s 2.1) 1.3) 0.0 1.0))\n  (bind w1 (< s 2.0))\n  (bind cw (select w1 c1 c2))\n  (bind g (Math|Float|Clamp(Float) (* 20.0 (- s (select w1 0.9 2.1))) 0.0 1.0))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Radius" (select w1 (+ 0.08 (* 0.22 c1)) (+ 0.1 (* 0.4 c2))))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Width" (select w1 0.05 0.08))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig1) "Amount" (* k (* g (- 1.0 cw))))\n  (Rendering|Material|SetScalarParameterValueonMaterials (C Fig0) "Amount" (* k (+ 0.5 (* 0.5 (Math|Float|Max(Float) (- 1.0 (* 3.0 (Math|Float|Absolute(Float) (- s 0.95)))) (- 1.0 (* 3.0 (Math|Float|Absolute(Float) (- s 2.15))))))))))\n'

src = open(os.path.join(SRC, 't13', 'panel_src.dsl'), encoding='utf-8').read()
blocks, cur = {}, None
for line in src.splitlines():
    m = re.match(r';;@\s*(\S+)', line)
    if m:
        cur = m.group(1); blocks[cur] = []; continue
    if cur is not None:
        blocks[cur].append(line)
pd = '\n'.join(blocks['PanelDemo']).strip()
assert pd.endswith('(CallFunction|Demo7)))')
C['PanelDemo'] = pd[:-1] + '\n  (if (== Demo 1)\n    (CallFunction|Demo1))\n  (if (== Demo 4)\n    (CallFunction|Demo4))\n  (if (== Demo 5)\n    (CallFunction|Demo5))\n  (if (== Demo 6)\n    (CallFunction|Demo6)))\n'
dt = '\n'.join(blocks['DemoTick']).strip()
# (agente Unreal) el aro de la maqueta 3 se iba de escala con SetLive (la respiracion cruda): se acota como el de la 4
_old = '(bind live (select (>= (G LiveSet) 0.0) (G LiveSet) (+ 0.3 (* 0.08 (Math|Trig|Sin(Radians) (* tt 1.2566))))))'
assert _old in dt
dt = dt.replace(_old, '(bind live (Math|Float|Clamp(Float) (select (>= (G LiveSet) 0.0) (G LiveSet) (+ 0.3 (* 0.08 (Math|Trig|Sin(Radians) (* tt 1.2566))))) 0.12 0.45))')
anchor = '  (if (== id 7)'
assert anchor in dt
C['DemoTick'] = dt.replace(anchor, '  (if (== id 1)\n    (CallFunction|Demo1Tick))\n  (if (== id 4)\n    (CallFunction|Demo4Tick))\n  (if (== id 5)\n    (CallFunction|Demo5Tick))\n  (if (== id 6)\n    (CallFunction|Demo6Tick))\n' + anchor, 1) + '\n'
codes = {k: expand(v) for k, v in C.items()}
strip = lambda c: '\n'.join(l for l in c.splitlines() if not l.strip().startswith(';;')) + '\n'
for k, v in codes.items():
    b = strip(v)
    assert b.count('(') == b.count(')'), k
    assert not re.search(r'\((G|S|C|WR) ', b), k
d = os.path.join(HERE, 'dsl', 'BP_InstrPanel_V6_SC')
os.makedirs(d, exist_ok=True)
for k, v in codes.items():
    open(os.path.join(d, k + '.dsl'), 'w', encoding='utf-8').write(v)
BP = '/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC'
json.dump({'bps': [dict(name='BP_InstrPanel_V6_SC', path=BP, create=False, vars=[], comps=NEW_COMPS, cdo={},
                        funcs=[['Demo1', []], ['Demo1Tick', []], ['Demo4', []], ['Demo4Tick', []], ['Demo5', []], ['Demo5Tick', []], ['Demo6', []], ['Demo6Tick', []]])]},
          open(os.path.join(HERE, 'spec_panel_b3.json'), 'w', encoding='utf-8'), indent=1)
order = ['Demo1', 'Demo1Tick', 'Demo4', 'Demo4Tick', 'Demo5', 'Demo5Tick', 'Demo6', 'Demo6Tick', 'PanelDemo', 'DemoTick']
json.dump({'bps': [{'bp': BP + '.BP_InstrPanel_V6_SC', 'order': order, 'codes': {k: strip(codes[k]) for k in order}}]},
          open(os.path.join(HERE, 'panel_b3_dsl.json'), 'w', encoding='utf-8'), indent=1)
print('panel_b3: corazon en el panel (y, z) = (%.2f, %.2f); %d grafos' % (HY, HZ, len(order)))
