# gen2.py (agente Unreal, CORRECCIONES-1 #6, revision de Fable): el alma NO cambia de material en el final.
# - V6F10 sin V6SoulOverVeil.
# - BP_SoulV6_SC: bFinalHud. FinalCharge lo prende; SoulStep fuerza HudLook mientras este prendido: el alma sale del HUD con su
#   cuerpo y su anillo de HUD (los que ya tenia en el HUD: sin prueba de profundidad) y se queda con ellos todo el final.
#   Sus componentes BodyH/RingH/... con prioridad de translucidez sobre el velo (32600): propiedad fija, no un relevo.
#   -> spec_corr2.json + dsl_corr2_soul.json + dsl_corr2_dir.json
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..')
V6 = '/Game/SoulCharger/ObraV6/Blueprints/'
soul = json.load(open(os.path.join(SRC, 't12', 'soul_dsl.json'), encoding='utf-8'))
soul = soul['bps'][0] if 'bps' in soul else soul
fc = soul['codes']['FinalCharge']
a = '  (Variables|Z-Estado|SetHudLook true)\n'
assert a in fc
fc = fc.replace(a, a + '  (Variables|Z-Estado|SetFinalHud true)\n')
ss = soul['codes']['SoulStep'].rstrip()
assert ss.endswith(')')
ss = ss[:-1] + '\n  (if (Variables|Z-Estado|GetFinalHud)\n    (Variables|Z-Estado|SetHudLook true)))\n'
f10 = json.load(open(os.path.join(SRC, 'b2u', 'dsl_BP_ObraV6_SC.json'), encoding='utf-8'))['bps'][0]['codes']['V6F10']
b = '    (CallFunction|V6SoulOverVeil)\n'
assert b in f10
f10 = f10.replace(b, '')
for c in (fc, ss, f10):
    assert c.count('(') == c.count(')')
spec = {'bps': [dict(name='BP_SoulV6_SC', path=V6 + 'BP_SoulV6_SC', create=False, vars=[['bFinalHud', 'bool', 'Z-Estado', False, False]],
                     funcs=[], comps=[], cdo={})]}
json.dump(spec, open(os.path.join(HERE, 'spec_corr2.json'), 'w', encoding='utf-8'), indent=1)
json.dump({'bps': [{'bp': V6 + 'BP_SoulV6_SC.BP_SoulV6_SC', 'order': ['FinalCharge', 'SoulStep'], 'codes': {'FinalCharge': fc, 'SoulStep': ss}},
                   {'bp': V6 + 'BP_ObraV6_SC.BP_ObraV6_SC', 'order': ['V6F10'], 'codes': {'V6F10': f10}}]},
          open(os.path.join(HERE, 'dsl_corr2.json'), 'w', encoding='utf-8'), indent=1)
print('ok')
