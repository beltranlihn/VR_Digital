import os
# patch_v4.py (2026-11-17 noche) - Contraluz V4 (Mode 9): el entorno es el VALLE DE BREATH (BP_BreathValley_SC puesto en el nivel
# con M_AttractValley_SC); el director no crea suelo ni cielo: adopta sus dos componentes (ValleyGround, ValleySky) en AirComps
# y les empuja lo mismo que antes + la amplitud de cada pozo (WA, calculada aca) y su direccion (WX/WY, una vez).
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('aw_src.dsl', encoding='utf-8').read()
if 'AwWellPush' in s:
    raise SystemExit('ya aplicado')
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)
# AwBootAir: Mode 9 adopta el valle
rep("""(fn AwBootAir ()
  (bind g (CallFunction|AwAirComp :M (G AirGroundMesh) :Part 0.0))
  (Transformation|SetWorldLocation g (Math|Vector|MakeVector :X (.x (G EyePos)) :Y (.y (G EyePos)) :Z (- (.z (G EyePos)) 120.0)))
  (bind s (CallFunction|AwAirComp :M (G AirSkyMesh) :Part 1.0))
  (Transformation|SetWorldLocation s (G EyePos))
  (Transformation|SetWorldScale3D s (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G AirSkyScale)))""",
"""(fn AwBootAir ()
  (if (== (G Mode) 9)
    (Utilities|Array|Add (G AirComps) (G ValleyGround))
    (Utilities|Array|Add (G AirComps) (G ValleySky))
    (else
      (bind g (CallFunction|AwAirComp :M (G AirGroundMesh) :Part 0.0))
      (Transformation|SetWorldLocation g (Math|Vector|MakeVector :X (.x (G EyePos)) :Y (.y (G EyePos)) :Z (- (.z (G EyePos)) 120.0)))
      (bind s (CallFunction|AwAirComp :M (G AirSkyMesh) :Part 1.0))
      (Transformation|SetWorldLocation s (G EyePos))
      (Transformation|SetWorldScale3D s (* (Math|Vector|MakeVector :X 1.0 :Y 1.0 :Z 1.0) (G AirSkyScale)))))""")
rep("""  (if (== (G Mode) 8)
    (bind dn (CallFunction|AwAirComp""", """  (if (>= (G Mode) 8)
    (bind dn (CallFunction|AwAirComp""")
rep("""    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az2" (Math|Color|MakeColor (AR VoiceAz 8) 0.0 0.0 0.0)))""",
"""    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az2" (Math|Color|MakeColor (AR VoiceAz 8) 0.0 0.0 0.0))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WX0" (Math|Color|MakeColor (Math|Trig|Cos(Degrees) (AR VoiceAz 0)) (Math|Trig|Cos(Degrees) (AR VoiceAz 1)) (Math|Trig|Cos(Degrees) (AR VoiceAz 2)) (Math|Trig|Cos(Degrees) (AR VoiceAz 3))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WX1" (Math|Color|MakeColor (Math|Trig|Cos(Degrees) (AR VoiceAz 4)) (Math|Trig|Cos(Degrees) (AR VoiceAz 5)) (Math|Trig|Cos(Degrees) (AR VoiceAz 6)) (Math|Trig|Cos(Degrees) (AR VoiceAz 7))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WX2" (Math|Color|MakeColor (Math|Trig|Cos(Degrees) (AR VoiceAz 8)) 1.0 1.0 1.0))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WY0" (Math|Color|MakeColor (Math|Trig|Sin(Degrees) (AR VoiceAz 0)) (Math|Trig|Sin(Degrees) (AR VoiceAz 1)) (Math|Trig|Sin(Degrees) (AR VoiceAz 2)) (Math|Trig|Sin(Degrees) (AR VoiceAz 3))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WY1" (Math|Color|MakeColor (Math|Trig|Sin(Degrees) (AR VoiceAz 4)) (Math|Trig|Sin(Degrees) (AR VoiceAz 5)) (Math|Trig|Sin(Degrees) (AR VoiceAz 6)) (Math|Trig|Sin(Degrees) (AR VoiceAz 7))))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WY2" (Math|Color|MakeColor (Math|Trig|Sin(Degrees) (AR VoiceAz 8)) 0.0 0.0 0.0)))""")
# modos >= 8 usan V2
rep("""  (if (== (G Mode) 8)
    (CallFunction|AwV2 :Dt Dt))""", """  (if (>= (G Mode) 8)
    (CallFunction|AwV2 :Dt Dt))""")
rep("""      (if (== (G Mode) 8)
        (CallFunction|AwCodaBegin)""", """      (if (>= (G Mode) 8)
        (CallFunction|AwCodaBegin)""")
rep("""(select (== (G Mode) 8) (CallFunction|AwSS :A (G CodaFrom)""", """(select (>= (G Mode) 8) (CallFunction|AwSS :A (G CodaFrom)""")
rep("""  (CallFunction|AwTramaPush))

;;@ AwRailScan""", """  (CallFunction|AwTramaPush)
  (if (== (G Mode) 9)
    (CallFunction|AwWellPush)))

;;@ AwRailScan""")
s += """
;;@ AwWellAmp
;; V4: cuanto brilla el pozo de la voz I este cuadro (lo que antes calculaba cada pixel): carga x WellGlowK + (destello + florecer al
;; llegar el pulso de ida) x WellFlashK + exhalacion al lanzar el eco x WellBreathK.
(fn AwWellAmp (I)
  (bind u (CallFunction|AwAgeU :I I))
  (bind wf (* (CallFunction|AwSS :A (- (G RailOut) 0.25) :B (G RailOut) :X u) (Math|Float|Exp (/ (Math|Float|Max(Float) (- u (G RailOut)) 0.0) -1.8))))
  (bind xa (- (G RailBack) (CallFunction|AwEta :V I :Slot 0)))
  (bind xb (- (G RailBack) (CallFunction|AwEta :V I :Slot 1)))
  (bind ba (select (> xa 0.0) (* (/ xa 0.35) (Math|Float|Exp (- 1.0 (/ xa 0.35)))) 0.0))
  (bind bb (select (> xb 0.0) (* (/ xb 0.35) (Math|Float|Exp (- 1.0 (/ xb 0.35)))) 0.0))
  (return (select (< I (G Voices)) (+ (+ (* (G WellGlowK) (CallFunction|AwVal :I I)) (* (G WellFlashK) (+ (* 0.2 (CallFunction|AwFl :I I)) wf))) (* (G WellBreathK) (+ ba bb))) 0.0)))

;;@ AwWellPush
;; V4: las 9 amplitudes de los pozos (WA0..2) a suelo y cielo del valle.
(fn AwWellPush ()
  (bind w0 (Math|Color|MakeColor (CallFunction|AwWellAmp :I 0) (CallFunction|AwWellAmp :I 1) (CallFunction|AwWellAmp :I 2) (CallFunction|AwWellAmp :I 3)))
  (bind w1 (Math|Color|MakeColor (CallFunction|AwWellAmp :I 4) (CallFunction|AwWellAmp :I 5) (CallFunction|AwWellAmp :I 6) (CallFunction|AwWellAmp :I 7)))
  (bind w2 (Math|Color|MakeColor (CallFunction|AwWellAmp :I 8) 0.0 0.0 0.0))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WA0" w0)
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WA1" w1)
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "WA2" w2)))
"""
open('aw_src.dsl', 'w', encoding='utf-8').write(s)
b = open('build_aw.py', encoding='utf-8').read()
a = "+ [('MsaaStage', 'int', 'C-Cierre', True, False)]"
assert b.count(a) == 1
b = b.replace(a, a + "\n        + [('ValleyGround', SMC, 'D-Valle', True, False), ('ValleySky', SMC, 'D-Valle', True, False)] + k('D-Valle', 'WellGlowK WellFlashK WellBreathK')")
a = "('AwCodaHang', []), ('AwDismantle', [('Tc', F, True)])]"
assert b.count(a) == 1
b = b.replace(a, "('AwCodaHang', []), ('AwDismantle', [('Tc', F, True)]), ('AwWellAmp', [('I', 'int', True), ('ReturnValue', F, False)]), ('AwWellPush', [])]")
open('build_aw.py', 'w', encoding='utf-8').write(b)
print('ok')
