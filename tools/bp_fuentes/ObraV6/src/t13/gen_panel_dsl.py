import re, json, sys, os
# gen_panel_dsl.py (T13) - expande panel_src.dsl y agrega las funciones de la maqueta 7 tomadas de Inner Canvas (ic_tutor2_dsl.py),
# re-ejecutado con el atlas V6 (las etiquetas lab0..lab5 -> e_color, e_brush, e_size, e_undo, e_redo, e_trigger) y sin el director
# de dibujo (los colores de ranura salen de SlotA / SlotB). -> panel_dsl.json {bp, order, codes, evg}
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
from panel_spec import VARS, FUNCS, COMPS
ROOT = os.path.abspath(os.path.join(HERE, '../../../../../..'))
ICD = os.path.join(ROOT, 'VR_Test/Saved/ClaudeScripts/InnerCanvas')
V6R = json.load(open(os.path.join(ROOT, 'tools/obra_v6/out/texts_rects_v6.json'), encoding='utf-8'))
TX = json.load(open(os.path.join(ICD, 'texts_rects.json'), encoding='utf-8'))
for i, k in enumerate(['e_color', 'e_brush', 'e_size', 'e_undo', 'e_redo', 'e_trigger']):
    TX['lab%d_en' % i] = V6R[k]; TX['lab%d_es' % i] = V6R[k]
for k, v in V6R.items():
    TX[k] = v
sys.path.insert(0, ICD)
icsrc = open(os.path.join(ICD, 'ic_tutor2_dsl.py'), encoding='utf-8').read()
icsrc = icsrc.replace("TX = json.load(open(os.path.join(HERE, 'texts_rects.json'), encoding='utf-8'))", "TX = __TX__")
assert 'TX = __TX__' in icsrc
ns = {'__TX__': TX, '__file__': os.path.join(ICD, 'ic_tutor2_dsl.py'), '__name__': 'ic_v6'}
exec(compile(icsrc, 'ic_tutor2_dsl.py', 'exec'), ns)
IC = ns['CODES']
TBA = '(Class|BPTBDirectorNC|GetSlotColorA (Variables|Default|GetTB))'
TBB = '(Class|BPTBDirectorNC|GetSlotColorB (Variables|Default|GetTB))'
ext = {}
for n in ['PlaceLabels', 'MantleSet', 'DemoStep', 'LabTick', 'StrokeOut']:
    c = IC[n].replace(TBA, '(Variables|Default|GetSlotA)').replace(TBB, '(Variables|Default|GetSlotB)')
    assert 'BPTBDirectorNC' not in c, n
    ext[n] = c.strip()
ext['LabTick'] = ext['LabTick'].replace('(if (< _k 5)', '(if (and (< _k 5) (== (Variables|Default|GetDemoId) 7))')
assert '(== (Variables|Default|GetDemoId) 7)' in ext['LabTick']

CAT = {}
for n, t, c, ed, arr in VARS:
    key = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
    if key in CAT: sys.exit('collision ' + key)
    CAT[key] = c
COMPN = set(c['name'] for c in COMPS)
D = lambda n: '(Variables|Default|Get%s)' % n
CAM = '(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))'
CAMROT = '(Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))'
VP = lambda c, n, x: '(Rendering|Material|SetVectorParameterValueonMaterials %s "%s" %s)' % (c, n, x)
SP = lambda c, n, x: '(Rendering|Material|SetScalarParameterValueonMaterials %s "%s" %s)' % (c, n, x)
RV = lambda k: '(Math|Vector|MakeVector %f %f %f)' % tuple(V6R[k][:3])
RECT = lambda c, k: VP(c, 'Rect', RV(k)) + '\n  ' + SP(c, 'VS', '%f' % V6R[k][3])
MAC = {
    'ADDS': '\n  '.join(['(Utilities|Array|Add %s %s)' % (D(a), D(p % k)) for a, p, n in (('Labs', 'L%d', 6), ('Lines', 'K%d', 6), ('DotsA', 'DA%d', 6), ('DotsB', 'DB%d', 6), ('Mants', 'M%d', 5), ('StepDots', 'SD%d', 3)) for k in range(n)]),
    'RECTWHITE': '\n  '.join([RECT(D('K%d' % k), 'white') for k in range(6)] + [RECT(D('DA%d' % k), 'dot') for k in range(6)] +
                              [RECT(D('DB%d' % k), 'dot') for k in range(6)] + [RECT(D('SD%d' % k), 'dot') for k in range(3)] + [RECT(D('Beam'), 'white')] +
                              ['(Components|StaticMesh|SetStaticMesh %s "/Engine/BasicShapes/Plane.Plane")' % D('M%d' % k) for k in range(5)]),
    'FIGS': '\n  '.join(sum([[SP(D(f), 'Radius', '0.3'), SP(D(f), 'Width', '0.06'), SP(D(f), 'Fill', '0.0'), SP(D(f), 'Flicker', '0.0'), SP(D(f), 'Inner', '0.0'),
                              SP(D(f), 'Amount', '0.0'), VP(D(f), 'Color', '(Math|Vector|MakeVector 1.0 0.9 0.75)')] for f in ('Fig0', 'Fig1')], [])),
    'HIDEDEMO': '\n  '.join(['(Rendering|SetVisibility %s false false)' % D(n) for n in ('Torso', 'Fig0', 'Fig1', 'Beam', 'M0', 'M1', 'M2', 'M3', 'M4')]),
    'SPAWNPED': '\n  '.join(['(bind _ped (Game|SpawnActorfromClass "/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C" (Math|Transform|MakeTransform :Location (Transformation|GetActorLocation self)) "AlwaysSpawn"))',
                             '(Variables|Default|SetPed _ped)', '(Collision|SetActorEnableCollision _ped false)',
                             '(Class|BPQuestCtrlSC|SetLeft :self _ped :bLeft false)', '(Class|BPQuestCtrlSC|ApplyHand _ped)',
                             '(Class|BPQuestCtrlSC|SetTrigger :self _ped :Amount 0.0)', '(Class|BPQuestCtrlSC|ApplyTrigger _ped)',
                             '(Transformation|AttachActorToActor :self _ped :ParentActor self :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "KeepWorld" :bWeldSimulatedBodies false)']),
    'LAB2': ns['_lab'](0, 'e_point', None).replace('\n  ', '\n  ') + '\n  ' + ns['_lab'](1, 'e_trigger', None),
    'PALCOLS': '\n  '.join(VP('(Class|BPDrawPaletteSC|Get%s _pal)' % n, 'BaseColor', '(Math|Conversions|ToVector(LinearColor) (Utilities|Array|Get(acopy) %s %d))' % (D('SlotA'), i))
                           for n, i in (('Color0', 0), ('Color1', 1), ('Color2', 2), ('Color3', 3), ('Swatch', 0))),
}
src = open('panel_src.dsl', encoding='utf-8').read()
blocks, cur = {}, None
for line in src.splitlines():
    m = re.match(r';;@\s*(\S+)', line)
    if m:
        cur = m.group(1); blocks[cur] = []; continue
    if line.strip().startswith(';;') or cur is None: continue
    blocks[cur].append(line)


def var(n):
    if n not in CAT: raise SystemExit('unknown var ' + n)
    return '(Variables|%s|Get%s)' % (CAT[n], n)


def expand(code):
    code = re.sub(r'@([A-Z0-9]+)', lambda m: MAC[m.group(1)] if m.group(1) in MAC else m.group(0), code)
    code = code.replace('@CAMROT', CAMROT).replace('@CAM', CAM)

    def comp(m):
        if m.group(1) not in COMPN: raise SystemExit('unknown comp ' + m.group(1))
        return '(Variables|Default|Get%s)' % m.group(1)
    code = re.sub(r'\(C ([A-Za-z0-9]+)\)', comp, code)
    code = re.sub(r'\(AR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|Get(acopy) ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(WR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|SetArrayElem ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(G ([A-Za-z0-9]+)\)', lambda m: var(m.group(1)), code)

    def s(m):
        n = m.group(1)
        if n not in CAT: raise SystemExit('unknown var ' + n)
        return '(Variables|%s|Set%s ' % (CAT[n], n)
    code = re.sub(r'\(S ([A-Za-z0-9]+) ', s, code)
    return code


out = {k: expand('\n'.join(v).strip()) for k, v in blocks.items()}
out.update(ext)
for k, v in out.items():
    if v.count('(') != v.count(')'): sys.exit('paren mismatch in %s: %d vs %d' % (k, v.count('('), v.count(')')))
    for bad in ('(G ', '(S ', '(AR ', '(WR ', '(C ', '@'):
        if bad in v: sys.exit('unexpanded %s in %s' % (bad, k))
fn = set(f for f, _ in FUNCS)
for k in out:
    if k != 'EventGraph' and k not in fn: sys.exit('block without function graph: ' + k)
for f in fn:
    if f not in out: sys.exit('function without code: ' + f)
evg = out.pop('EventGraph')
first = ['Kill', 'TextPut', 'StrokeOut', 'LabTick', 'PlaceLabels', 'MantleSet', 'DemoStep', 'DemoClear', 'Demo2', 'Demo3', 'Demo7', 'DemoTick',
         'PanelBoot', 'PanelOpen', 'PanelLine', 'PanelLabel', 'SetLive', 'PanelStepOk', 'PanelClose', 'PanelDemo', 'PanelTick', 'TestTick']
assert set(first) == set(out.keys()), set(out.keys()) ^ set(first)
json.dump({'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC', 'order': first, 'codes': out, 'evg': evg},
          open('panel_dsl.json', 'w', encoding='utf-8'), indent=1)
s = ' '.join(out.values()) + evg
ids = sorted(set(re.findall(r'\(([A-Za-z][A-Za-z0-9_\-]*\|[^ ()]*(?:\([A-Za-z]+\))?)', s)))
ids = [i for i in ids if not i.startswith('Variables|') and not i.startswith('CallFunction|')]
json.dump(ids, open('_ids.json', 'w'))
print(len(out), 'graphs', len(ids), 'node ids')
