import os
# patch_def.py (2026-11-17) - agrega la segunda ronda (D Contraluz / E Velos / F Astro, Mode 3/4/5) a aw_src.dsl y build_aw.py.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('aw_src.dsl', encoding='utf-8').read()
if 'AwBootAir' in s:
    raise SystemExit('ya aplicado')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:60]
    s = s.replace(a, b)
rep("""    (Utilities|Array|Add (G Flash) 0.0))""", """    (Utilities|Array|Add (G Flash) 0.0)
    (Utilities|Array|Add (G LastT) -99.0))""")
rep("""      (else
        (for e (range (G MaxEvents))""", """      (elif (== (G Mode) 2)
        (for e (range (G MaxEvents))""")
rep("""        (S AxisComp a))))""", """        (S AxisComp a)
        (else
          (CallFunction|AwBootAir)))))""")
rep("""      (else
        (CallFunction|AwSpiral))))""", """      (elif (== (G Mode) 2)
        (CallFunction|AwSpiral)
        (else
          (CallFunction|AwAir)))))""")
rep("""  (WR Flash I (Math|Float|Max(Float) (AR Flash I) v))""", """  (WR Flash I (Math|Float|Max(Float) (AR Flash I) v))
  (WR LastT I (G Clock))""")
rep("""  (WR EvLast E (G Clock))""", """  (WR EvLast E (G Clock))
  (WR LastT v (G Clock))""")
s += open('def_add.dsl', encoding='utf-8').read()
open('aw_src.dsl', 'w', encoding='utf-8').write(s)
b = open('build_aw.py', encoding='utf-8').read()
b = b.replace("""         ('AwAirComp', [('M', SM, True), ('Part', F, True), ('ReturnValue', SMC, False)])]""", """         ('AwAirComp', [('M', SM, True), ('Part', F, True), ('ReturnValue', SMC, False)]),
         ('AwBall', [('I', 'int', True), ('ReturnValue', 'LinearColor', False)])]""")
open('build_aw.py', 'w', encoding='utf-8').write(b)
print('ok')
