import os
# patch_v2.py (2026-11-17) - Contraluz V2 (Mode 8): agrega v2_add.dsl + AwTramaPush (generada) a aw_src.dsl, retoca AwBoot,
# AwNote, AwStep, AwPhase, AwAir y AwBootAir, y suma variables y funciones a build_aw.py.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('aw_src.dsl', encoding='utf-8').read()
if 'AwV2' in s:
    raise SystemExit('ya aplicado')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
rep("""    (Utilities|Array|Add (G LastT) -99.0))""", """    (Utilities|Array|Add (G LastT) -99.0)
    (Utilities|Array|Add (G LastU) -99.0)
    (Utilities|Array|Add (G PulA) -99.0)
    (Utilities|Array|Add (G PulB) -99.0)
    (Utilities|Array|Add (G Rv) 0.0))""")
rep("""  (WR LastT I (G Clock))""", """  (WR LastT I (G Clock))
  (WR LastU I (G Clock))""")
rep("""  (CallFunction|AwDrone)
  (CallFunction|AwSense))""", """  (if (== (G Mode) 8)
    (CallFunction|AwV2 :Dt Dt))
  (CallFunction|AwDrone)
  (CallFunction|AwSense))""")
rep("""      (Rendering|SetActorHiddenInGame :self (G Harp) :bNewHidden true)""", """      (if (== (G Mode) 8)
        (CallFunction|AwCodaBegin)
        (else
          (Rendering|SetActorHiddenInGame :self (G Harp) :bNewHidden true)))""")
rep("""  (S Coda (select (>= (G Phase) 2) (CallFunction|AwSS :A 0.0 :B (* 0.7 (G EndHold)) :X (G PhaseT)) 0.0))""",
    """  (S Coda (select (>= (G Phase) 2) (select (== (G Mode) 8) (CallFunction|AwSS :A (G CodaFrom) :B (G CodaTo) :X (G PhaseT)) (CallFunction|AwSS :A 0.0 :B (* 0.7 (G EndHold)) :X (G PhaseT))) 0.0))""")
rep("""  (for L (range (Utilities|Array|Length (G AirComps)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az0\"""", """  (if (== (G Mode) 8)
    (bind dn (CallFunction|AwAirComp :M (G DustMesh) :Part 3.0))
    (Rendering|Material|SetMaterial dn 0 (G DustMatNear))
    (Transformation|SetWorldLocation dn (G EyePos))
    (Rendering|SetBoundsScale dn 200.0)
    (bind dm (CallFunction|AwAirComp :M (G DustMesh) :Part 3.0))
    (Rendering|Material|SetMaterial dm 0 (G DustMatMid))
    (Transformation|SetWorldLocation dm (G EyePos))
    (Rendering|SetBoundsScale dm 200.0))
  (for L (range (Utilities|Array|Length (G AirComps)))
    (Rendering|Material|SetColorParameterValueonMaterials (AR AirComps L) "Az0\"""")
# AwTramaPush generada
def col(fn, k, extra=''):
    a = ['(CallFunction|%s :%s %d%s)' % (fn, 'V' if fn == 'AwEta' else 'I', i, extra) if i < 9 else '8.0' for i in range(4 * k, 4 * k + 4)]
    if fn in ('AwRvI',):
        a = [x if x != '8.0' else '0.0' for x in a]
    if fn == 'AwEta':
        a = [x if x != '8.0' else '99.0' for x in a]
    return '(Math|Color|MakeColor %s)' % ' '.join(a)
L = [';;@ AwTramaPush', ';; A suelo, cielo y polvo: Fu (edad del toque del usuario), Ea/Eb (llegada del eco), Rv (revelado), Tor (toro).',
     '(fn AwTramaPush ()', '  (for L (range (Utilities|Array|Length (G AirComps)))', '    (bind c (AR AirComps L))']
for k in range(3):
    L.append('    (Rendering|Material|SetColorParameterValueonMaterials c "Fu%d" %s)' % (k, col('AwAgeU', k)))
    L.append('    (Rendering|Material|SetColorParameterValueonMaterials c "Ea%d" %s)' % (k, col('AwEta', k, ' :Slot 0')))
    L.append('    (Rendering|Material|SetColorParameterValueonMaterials c "Eb%d" %s)' % (k, col('AwEta', k, ' :Slot 1')))
    L.append('    (Rendering|Material|SetColorParameterValueonMaterials c "Rv%d" %s)' % (k, col('AwRvI', k)))
L.append('    (Rendering|Material|SetColorParameterValueonMaterials c "Tor" (Math|Color|MakeColor (G TorAmt) (G TorA) (G TorB) (G TorGlow)))))')
s += open('v2_add.dsl', encoding='utf-8').read() + '\n' + '\n'.join(L) + '\n'
open('aw_src.dsl', 'w', encoding='utf-8').write(s)

b = open('build_aw.py', encoding='utf-8').read()
a = "        + [('Harp', HARP, '8-Mundo', True, False),"
assert b.count(a) == 1
b = b.replace(a, """        + k('A-Trama', 'RailOut RailBack EchoLead RevTau')
        + [('DustMesh', SM, 'B-Polvo', True, False), ('DustMatNear', MI, 'B-Polvo', True, False), ('DustMatMid', MI, 'B-Polvo', True, False)]
        + k('C-Cierre', 'PadStagger PadFlyTime BodyFrom BodySinkTime RailFarCm TorFrom TorTo TorSpeedA TorSpeedB TorGlow CodaFrom CodaTo')
""" + a)
a = "        + z('LastT', F, True) + z('AirComps', SMC, True)"
assert b.count(a) == 1
b = b.replace(a, a + "\n        + z('LastU PulA PulB Rv PadGo', F, True) + z('PadRest', V, True) + z('LoopP2 TorAmt TorA TorB', F, False) + z('BodyRest', V, False)")
a = "         ('AwBall', [('I', 'int', True), ('ReturnValue', 'LinearColor', False)])]"
assert b.count(a) == 1
b = b.replace(a, """         ('AwBall', [('I', 'int', True), ('ReturnValue', 'LinearColor', False)]),
         ('AwV2', [('Dt', F, True)]), ('AwRailScan', []), ('AwRailLaunch', [('V', 'int', True)]), ('AwReveal', [('Dt', F, True)]),
         ('AwEta', [('V', 'int', True), ('Slot', 'int', True), ('ReturnValue', F, False)]),
         ('AwAgeU', [('I', 'int', True), ('ReturnValue', F, False)]), ('AwRvI', [('I', 'int', True), ('ReturnValue', F, False)]),
         ('AwTramaPush', []), ('AwCodaBegin', []), ('AwCodaStep', [('Dt', F, True)]), ('AwPadFly', [('J', 'int', True), ('Tc', F, True)])]""")
open('build_aw.py', 'w', encoding='utf-8').write(b)
print('ok')
