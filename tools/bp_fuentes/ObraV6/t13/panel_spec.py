# panel_spec.py (T13, 2026-11-21) - estructura de BP_InstrPanel_V6_SC (panel de instrucciones de la V6, plan §1.6) -> panel_spec.json
# Todas las variables en la categoria Default: asi las funciones de la maqueta 7 se toman TAL CUAL de ic_tutor2_dsl.py (Inner Canvas)
# con sus mismos nombres (Pal, Ped, Pc, Anch, LabB, Labs, Lines, DotsA, DotsB, Mants, On, LabK, TouchC, TouchB, ...).
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
F, I, B, S, VEC, LCL, ROT = 'float', 'int', 'bool', 'string', 'Vector', 'LinearColor', 'Rotator'
O = lambda c: 'obj:' + c
SND = O('/Script/Engine.SoundBase')
ACT = O('/Script/Engine.Actor')
SMC = O('/Script/Engine.StaticMeshComponent')
PAL = O('/SC_Draw/Blueprints/BP_DrawPalette_SC.BP_DrawPalette_SC_C')
PED = O('/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C')
STROKE = O('/SC_Draw/Blueprints/BP_TBStroke.BP_TBStroke_C')
PLANE = '/Engine/BasicShapes/Plane.Plane'
TXT = '/Game/SoulCharger/ObraV6/Materials/M_V6Text_SC.M_V6Text_SC'
PAN = '/Game/SoulCharger/ObraV6/Materials/M_V6Panel_SC.M_V6Panel_SC'
MAN = '/Game/SoulCharger/ObraV6/Materials/M_V6Mantle_SC.M_V6Mantle_SC'
FIG = '/Game/SoulCharger/ObraV6/Materials/M_V6InstrFig_SC.M_V6InstrFig_SC'
TOR = '/Game/SoulCharger/ObraV6/Materials/MI_V6Torso_SC.MI_V6Torso_SC'
ROTTXT = '(Pitch=0.000000,Yaw=90.000000,Roll=90.000000)'
ZERO = '(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)'
P90 = '(Pitch=-90.000000,Yaw=0.000000,Roll=0.000000)'


def v(n, t, ed=False, arr=False):
    return [n, t, 'Default', ed, arr]


def ks(names, t=F, ed=True):
    return [v(n, t, ed) for n in names.split()]


VARS = (ks('Dist Below FrameW FrameH FrameR FrameX FrameZ RimW FillA InT OutT PedScale PalScale DotD LabH LineW TipL MSign GiveTime OkTime')
        + [v('StepOkSound', SND, True), v('PalInSound', SND, True), v('OutSound', SND, True), v('bAutoDestroy', B, True), v('AnchorTag', 'name', True),
           v('GiveTarget', ACT, True), v('TestDemo', I, True), v('TestTitle', S, True), v('TestLine', S, True), v('TestSteps', I, True)]
        + [v('Keys', S, False, True), v('KRect', VEC, False, True), v('KMeta', VEC, False, True), v('LabB', VEC, True, True),
           v('LabKeys2', S, True, True), v('LabKeys7', S, True, True), v('SlotA', LCL, True, True), v('SlotB', LCL, True, True)]
        + [v('bOpen', B), v('bClosing', B), v('bGiveOut', B), v('bES', B), v('K', F), v('T', F), v('OutT0', F), v('OkT', F), v('Live', F), v('LiveSet', F),
           v('DemoId', I), v('DemoT', F), v('DemoPrev', F), v('Steps', I), v('StepI', I), v('Yaw', F), v('GiveP0', VEC),
           v('Ped', PED), v('Pal', PAL), v('Stroke', STROKE), v('TB', ACT), v('Pc', VEC), v('PedP', VEC), v('RestRot', ROT), v('DrawRot', ROT),
           v('TouchC', VEC), v('TouchB', VEC), v('On', B, False, True), v('LabK', F, False, True), v('Anch', VEC, False, True),
           v('Labs', SMC, False, True), v('Lines', SMC, False, True), v('DotsA', SMC, False, True), v('DotsB', SMC, False, True),
           v('Mants', SMC, False, True), v('StepDots', SMC, False, True), v('TestDone', B)])

FUNCS = [('PanelBoot', []), ('PanelOpen', [('TitleKey', S, True), ('Steps', I, True)]), ('PanelLine', [('LineKey', S, True)]),
         ('PanelLabel', [('Lab', I, True), ('bOn', B, True)]), ('PanelDemo', [('Demo', I, True)]), ('SetLive', [('R', F, True)]),
         ('PanelStepOk', []), ('PanelClose', [('GiveOut', B, True)]), ('PanelTick', [('Dt', F, True)]),
         ('TextPut', [('Cm', SMC, True), ('Key', S, True), ('Y', F, True), ('Z', F, True), ('Align', F, True)]),
         ('DemoClear', []), ('Demo2', []), ('Demo3', []), ('Demo7', []), ('DemoTick', []), ('Kill', [('A', ACT, True)]),
         ('PlaceLabels', []), ('MantleSet', []), ('DemoStep', []), ('LabTick', [('Dt', F, True)]), ('StrokeOut', [('R', F, True)]),
         ('TestTick', [])]


def c(name, mat, rot=ROTTXT, scale=(0.05, 0.03, 1), hidden=True):
    return dict(name=name, type='/Script/Engine.StaticMeshComponent', mesh=PLANE, mats=[mat], loc=(0, 0, 0), rot=rot, scale=scale, hidden=hidden)


COMPS = ([c('Frame', PAN), c('Title', TXT), c('Line', TXT), c('SD0', TXT), c('SD1', TXT), c('SD2', TXT),
          c('Fig0', FIG, rot=P90), c('Fig1', FIG, rot=P90), c('Torso', TOR), c('Beam', TXT)]
         + [c('L%d' % k, TXT) for k in range(6)] + [c('K%d' % k, TXT) for k in range(6)]
         + [c('DA%d' % k, TXT) for k in range(6)] + [c('DB%d' % k, TXT) for k in range(6)]
         + [c('M%d' % k, MAN, rot=ZERO) for k in range(5)])

RJ = json.load(open(os.path.join(HERE, '../../../../../../tools/obra_v6/out/texts_rects_v6.json'), encoding='utf-8'))
MJ = json.load(open(os.path.join(HERE, '../../../../../../tools/obra_v6/out/texts_meta_v6.json'), encoding='utf-8'))
KEYS = list(RJ.keys())
LC = lambda r, g, b: {'r': r, 'g': g, 'b': b, 'a': 1.0}
CDO = {'Dist': 150.0, 'Below': 2.0, 'FrameW': 137.0, 'FrameH': 75.0, 'FrameR': 6.0, 'FrameX': 7.0, 'FrameZ': 0.0, 'RimW': 0.45, 'FillA': 0.272,
       'InT': 0.5, 'OutT': 0.45, 'PedScale': 1.8, 'PalScale': 0.91, 'DotD': 1.1, 'LabH': 5.8, 'LineW': 0.22, 'TipL': 6.0, 'MSign': 1.0,
       'GiveTime': 0.9, 'OkTime': 0.3,
       'StepOkSound': '/SC_Base/Audio/ProtoSelect.ProtoSelect', 'PalInSound': '/Game/InnerCanvas/Audio/SFX/SND_IC_PaletteIn.SND_IC_PaletteIn',
       'OutSound': '/Game/SoulCharger/Demo/Audio/Mix/SND_Demo_InOut.SND_Demo_InOut', 'bAutoDestroy': True, 'AnchorTag': 'v6_start',
       'TestDemo': 0, 'TestTitle': 't_entering', 'TestLine': 'l_belly', 'TestSteps': 2,
       'Keys': KEYS, 'KRect': [{'x': RJ[k][0], 'y': RJ[k][1], 'z': RJ[k][2]} for k in KEYS],
       'KMeta': [{'x': RJ[k][3], 'y': RJ[k][4], 'z': (MJ.get(k, {}).get('plano_alto_cm') or 2.0)} for k in KEYS],
       'LabB': [{'x': 0.0, 'y': 8.7, 'z': 0.0}, {'x': 0.0, 'y': -11.5, 'z': 7.0}, {'x': 0.0, 'y': 6.6, 'z': -7.5},
                {'x': 0.0, 'y': -8.9, 'z': 0.0}, {'x': 0.0, 'y': -8.9, 'z': 0.0}, {'x': 0.0, 'y': -14.0, 'z': 0.0}],
       'LabKeys2': ['e_point', 'e_trigger'], 'LabKeys7': ['e_color', 'e_brush', 'e_size', 'e_undo', 'e_redo', 'e_trigger'],
       'SlotA': [LC(1, 0.55, 0.2), LC(0.2, 0.7, 1), LC(0.9, 0.3, 0.8), LC(0.95, 0.95, 1)],
       'SlotB': [LC(1, 0.2, 0.1), LC(0.1, 0.95, 0.7), LC(0.35, 0.2, 0.9), LC(0.4, 0.5, 0.7)],
       'OkT': -1.0, 'DemoT': -1.0, 'LiveSet': -1.0}

if __name__ == '__main__':
    spec = {'bps': [dict(name='BP_InstrPanel_V6_SC', path='/Game/SoulCharger/ObraV6/Blueprints/BP_InstrPanel_V6_SC', create=True,
                         vars=VARS, funcs=FUNCS, comps=COMPS, cdo=CDO)]}
    json.dump(spec, open(os.path.join(HERE, 'panel_spec.json'), 'w', encoding='utf-8'), indent=1)
    print(len(VARS), 'vars', len(FUNCS), 'funcs', len(COMPS), 'comps', len(KEYS), 'keys')
