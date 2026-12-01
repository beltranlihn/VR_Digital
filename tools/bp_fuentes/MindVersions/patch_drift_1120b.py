# patch_drift_1120b.py (2026-11-20, segunda vuelta de Beltran sobre La corriente):
#  - el crecimiento al recibir (Recv) sigue a las particulas de la amebita: parte con la primera y llega al maximo con la ultima
#    (MArrived[i] / Packets), se sostiene RecvHold s y se relaja;
#  - repartidas: el lado alterna izquierda/derecha y la distancia lateral y la altura siguen secuencias aureas (no se amontonan).
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('mind_src.dsl', encoding='utf-8').read()
if 'MArrived' in s:
    raise SystemExit('ya aplicado')


def rep(a, b):
    global s
    assert s.count(a) == 1, ('NO', a[:120])
    s = s.replace(a, b)


# MdBoot: contador de particulas llegadas por amebita, origen de cada estela
rep('''    (Utilities|Array|Add (G MNextDrip) 0.0)''', '''    (Utilities|Array|Add (G MNextDrip) 0.0)
    (Utilities|Array|Add (G MArrived) 0)''')
rep('''    (Utilities|Array|Add (G PAt) 0.0))''', '''    (Utilities|Array|Add (G PAt) 0.0)
    (Utilities|Array|Add (G PSrc) 0))''')
rep('''  (S Recv 0.0)''', '''  (S Recv 0.0)
  (S RecvI -1)
  (S LastArr -99.0)''')
# MdSpawn: repartidas
rep('''  (bind sg (select (< (Math|Random|RandomFloatinRange :Min 0.0 :Max 1.0) 0.5) -1.0 1.0))
  (bind y (select First 55.0 (* sg (Math|Random|RandomFloatinRange :Min (G PassMin) :Max (G LaneWide)))))
  (bind zz (select First 10.0 (Math|Random|RandomFloatinRange :Min (G LaneLo) :Max (G LaneHi))))''',
    '''  (bind sn (Math|Conversions|ToFloat(Integer) (G Spawned)))
  (bind sg (select (< (Math|Float|Fraction (* sn 0.5)) 0.25) -1.0 1.0))
  (bind y (select First 55.0 (* sg (Math|Float|Lerp (G PassMin) (G LaneWide) (Math|Float|Fraction (+ (* sn 0.618034) 0.3))))))
  (bind zz (select First 10.0 (Math|Float|Lerp (G LaneLo) (G LaneHi) (Math|Float|Fraction (+ (* sn 0.381966) 0.7)))))''')
rep('''  (WR MWTaken I -1.0)
  (WR MWVis I 0.0)''', '''  (WR MWTaken I -1.0)
  (WR MWVis I 0.0)
  (WR MArrived I 0)''')
# MdLaunch: la estela recuerda su amebita; sin estela libre, llega al instante (y cuenta)
rep('''  (if (< (G SpawnSlot) 0)
    (S ChargeT (+ (G ChargeT) (/ 1.0 (* (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)) (Math|Float|Max(Float) (G FillMotes) 1.0)))))''',
    '''  (if (< (G SpawnSlot) 0)
    (S ChargeT (+ (G ChargeT) (/ 1.0 (* (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)) (Math|Float|Max(Float) (G FillMotes) 1.0)))))
    (WR MArrived I (+ (AR MArrived I) 1))
    (S RecvI I)
    (S LastArr (G Clock))''')
rep('''      (WR PFrom j (AR MPos I))''', '''      (WR PFrom j (AR MPos I))
      (WR PSrc j I)''')
# MdPackets: al llegar, cuenta para su amebita
rep('''        (S Pulse (Math|Float|Min(Float) (+ (G Pulse) (G PulseKick)) 1.5))''',
    '''        (S Pulse (Math|Float|Min(Float) (+ (G Pulse) (G PulseKick)) 1.5))
        (bind src (AR PSrc j))
        (WR MArrived src (+ (AR MArrived src) 1))
        (S RecvI src)
        (S LastArr (G Clock))''')
# MdMain: Recv = fraccion llegada de la amebita en curso (sube suave hacia ella; se sostiene RecvHold s; baja con RecvFall)
rep('''      (bind ron (or (> (G InFlight) 0) (and (>= (G Target) 0) (== (G Phase) 1))))
      (S Recv (Math|Float|Clamp(Float) (+ (G Recv) (* Dt (select ron (G RecvRise) (- 0.0 (G RecvFall)))))))''',
    '''      (bind npk (Math|Conversions|ToFloat(Integer) (Math|Integer|Max(Integer) (G Packets) 1)))
      (bind rtg (Math|Float|Clamp(Float) (select (and (>= (G RecvI) 0) (< (- (G Clock) (G LastArr)) (G RecvHold))) (/ (Math|Conversions|ToFloat(Integer) (AR MArrived (Math|Integer|Max(Integer) (G RecvI) 0))) npk) 0.0)))
      (S Recv (select (> rtg (G Recv)) (Math|Interpolation|FInterpTo :Current (G Recv) :Target rtg :DeltaTime Dt :InterpSpeed (G RecvRise)) (Math|Float|Max(Float) (- (G Recv) (* Dt (G RecvFall))) rtg)))''')
open('mind_src.dsl', 'w', encoding='utf-8').write(s)

b = open('build_mind.py', encoding='utf-8').read()
a = "        + z('InFlight WordNext PickW', 'int', False))"
assert b.count(a) == 1
b = b.replace(a, """        + z('InFlight WordNext PickW', 'int', False)
        # 2026-11-20 b: crecimiento por particula de la amebita en curso
        + k('E-Corriente', 'RecvHold') + z('MArrived PSrc', 'int', True) + z('RecvI', 'int', False) + z('LastArr', F, False))""")
open('build_mind.py', 'w', encoding='utf-8').write(b)
print('ok')
