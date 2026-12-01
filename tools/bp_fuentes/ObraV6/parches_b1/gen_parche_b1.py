# gen_parche_b1.py (2026-11-21) - PARCHE de t14/ y b1/ contra la API REAL de BP_SoulV6_SC y BP_InstrPanel_V6_SC
# (out/informe_T12_T13_voces.md + trackers BP_SoulV6_SC.md, BP_InstrPanel_V6_SC.md). t14/ y b1/ NO se tocan: ya estan en jobs/
# (01-07). Este parche se corre DESPUES de los jobs 01-07:
#   python gen_parche_b1.py -> spec_parche_b1.json + parche_b1_dsl.json -> ../jobs/07b_parche_estructura.py, 07c_parche_cdo.py,
#   07d_parche_grafos.py
# Lo que corrige:
#   1. BP_ObraV6_SC.V6Charge:      Charge(K, TP, Color)  -> Charge(Stage, Target, Color)
#   2. BP_ObraV6_SC.V6FinalCharge: FinalCharge(TP)       -> FinalCharge(Target)
#   3. los seis guiones, <p>PanelUp: las claves del panel son STRING (el guion las tenia como Name): variables nuevas TitleS / LineS
#      (string, instancia) con los mismos valores, cableadas a PanelOpen(TitleKey) / PanelLine(LineKey)
#   4. los seis guiones, <p>PanelDown: PanelClose(GiveOut) (el pin no se llama bGiveOut)
# El panel se destruye solo al cerrar (bAutoDestroy true en su CDO): queda resuelto ese VERIFICAR de b1.
import ast, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(SRC, 't14'))
sys.path.insert(0, os.path.join(SRC, 'b1'))
import spec_obrav6 as T14
import obrav6_dsl as O6
import spec_b1 as B1
import b1_dsl as B1D

S_ = 'string'
BPS, OUT = [], []
# 1 y 2: el director
ch = O6.CODES['V6Charge'].replace(' :K ', ' :Stage ').replace(' :TP ', ' :Target ')
fc = O6.CODES['V6FinalCharge'].replace(' :TP ', ' :Target ')
assert ':Stage ' in ch and ':Target ' in ch and ':Target ' in fc
ch = ch.replace('VERIFICAR: firma real de BP_SoulV6_SC.Charge (T12; el plan §1.5 dice\n  ;; Charge(K, TP, Color))', 'firma real (T12): Charge(Stage, Target, Color)')
OUT.append({'bp': T14.BPS[1]['path'] + '.BP_ObraV6_SC', 'order': ['V6Charge', 'V6FinalCharge'],
            'codes': {'V6Charge': O6.strip_comments(ch), 'V6FinalCharge': O6.strip_comments(fc)}})
DSLDIR = os.path.join(HERE, 'dsl')
os.makedirs(os.path.join(DSLDIR, 'BP_ObraV6_SC'), exist_ok=True)
open(os.path.join(DSLDIR, 'BP_ObraV6_SC', 'V6Charge.dsl'), 'w', encoding='utf-8').write(ch)
open(os.path.join(DSLDIR, 'BP_ObraV6_SC', 'V6FinalCharge.dsl'), 'w', encoding='utf-8').write(fc)
# 3 y 4: los guiones
for b in B1.BPS:
    bp, p = b['name'], b['prefix']
    C, G, S, P = B1D.common(b)
    up = C[p + 'PanelUp'].replace(G('TitleKey'), '(Variables|A-Autor|GetTitleS)').replace(G('LineKey'), '(Variables|A-Autor|GetLineS)')
    up = up.replace('PanelLine(LineKey); tipos de TitleKey/LineKey (Name aca) y de Steps (int).', 'PanelLine(LineKey), claves STRING (parche_b1).')
    dn = C[p + 'PanelDown'].replace(':bGiveOut ', ':GiveOut ')
    assert 'GetTitleS' in up and ':GiveOut ' in dn
    BPS.append(dict(name=bp, path=b['path'], create=False, vars=[[ 'TitleS', S_, 'A-Autor', True, False], ['LineS', S_, 'A-Autor', True, False]],
                    funcs=[], comps=[], cdo=dict(TitleS=b['cdo']['TitleKey'], LineS=b['cdo']['LineKey'])))
    OUT.append({'bp': b['path'] + '.' + bp, 'order': [p + 'PanelUp', p + 'PanelDown'],
                'codes': {p + 'PanelUp': B1D.strip_comments(up), p + 'PanelDown': B1D.strip_comments(dn)}})
    os.makedirs(os.path.join(DSLDIR, bp), exist_ok=True)
    open(os.path.join(DSLDIR, bp, p + 'PanelUp.dsl'), 'w', encoding='utf-8').write(up)
    open(os.path.join(DSLDIR, bp, p + 'PanelDown.dsl'), 'w', encoding='utf-8').write(dn)
json.dump({'bps': BPS}, open(os.path.join(HERE, 'spec_parche_b1.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
json.dump({'bps': OUT}, open(os.path.join(HERE, 'parche_b1_dsl.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)

fwd = lambda x: os.path.abspath(x).replace('\\', '/')
OUTD = os.path.join(os.path.dirname(SRC), 'out')
tpl = open(os.path.join(SRC, 't14', 'build_obrav6.py'), encoding='utf-8').read()
for name, mode, only in [('07b_parche_estructura', 'estructura', []), ('07c_parche_cdo', 'cdo', []), ('07d_parche_grafos', 'grafos', [])]:
    s = (tpl.replace("'__SPEC__'", repr(fwd(os.path.join(HERE, 'spec_parche_b1.json')))).replace("'__DSL__'", repr(fwd(os.path.join(HERE, 'parche_b1_dsl.json'))))
         .replace("'__MODE__'", repr(mode)).replace("'__OUT__'", repr(fwd(os.path.join(OUTD, name + '.json')))).replace('ONLY = __ONLY__', 'ONLY = ' + repr(only)))
    ast.parse(s)
    open(os.path.join(SRC, 'jobs', name + '.py'), 'w', encoding='utf-8').write(s)
print('parche_b1: director 2 grafos, 6 guiones x 2 grafos + 2 variables; jobs 07b/07c/07d')
