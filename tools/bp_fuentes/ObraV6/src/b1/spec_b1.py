# spec_b1.py (2026-11-21, pista paralela de la noche V6) - la ESTRUCTURA de los seis guiones minimos de la Fase B1
# (T20a-T25a): BP_StageHall/Entering/Recognizing/Loving/Attracting/Surrounding_V6_SC.
#   python spec_b1.py  ->  spec_b1.json  (lo leen ../t14/build_obrav6.py, modos "estructura" y "cdo", y b1_dsl.py)
# Mismo formato que t14/spec_obrav6.py. Cada guion es el esqueleto del guion completo de la Fase B3 (se amplia, no se tira).
#
# El contrato (PLAN §1.4): StagePrepare(bRight, bAuto) · StageIntro() · StageBegin() · StageRequestEnd() · StageOutro() y
# las salidas bInstrReady / bStageDone (el director las lee con GetInstrReady / GetStageDone).
# Los parametros de StagePrepare se llaman bRight/bAuto (la firma del plan); las variables donde se guardan se llaman
# bRightUse/bAutoSim para no chocar nombre de parametro con nombre de variable.
import json, os

V6 = '/Game/SoulCharger/ObraV6/'
F, I, B, S, N, VEC, LC = 'float', 'int', 'bool', 'string', 'name', 'Vector', 'LinearColor'
O = lambda c: 'obj:' + c
SND = O('/Script/Engine.SoundBase')
R = lambda p: {'refPath': p}
VO = lambda n: R(V6 + 'Audio/VO/%s.%s' % (n, n))
C = lambda r, g, b: {'r': r, 'g': g, 'b': b, 'a': 1.0}

C_ALMA = '/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C'
C_TOOL = '/Game/SoulCharger/Shared/UserTool/BP_UserTool_SC.BP_UserTool_SC_C'
C_PANEL = V6 + 'Blueprints/BP_InstrPanel_V6_SC.BP_InstrPanel_V6_SC_C'     # T13: tiene que existir antes de esta tanda
C_SOUL = V6 + 'Blueprints/BP_SoulV6_SC.BP_SoulV6_SC_C'                     # T12
C_PART = V6 + 'Partitura/BP_PartituraV6_SC.BP_PartituraV6_SC_C'
DA = V6 + 'Partitura/DA_Partitura_V6.DA_Partitura_V6'
C_HALL = '/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC_C'
C_BSTAGE = '/Game/SoulCharger/Mechanics/Breath/Blueprints/BP_BreathStage_SC.BP_BreathStage_SC_C'
C_BRIG = '/SC_Breath/Blueprints/BP_BreathRig_SC.BP_BreathRig_SC_C'
C_BLOB = '/SC_Breath/Blueprints/BP_BreathBlob_SC.BP_BreathBlob_SC_C'
C_PACER = '/SC_Breath/Blueprints/BP_Pacer_SC.BP_Pacer_SC_C'
C_HM = '/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC_C'
C_MD = '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC.BP_MindDirector_SC_C'
C_AW = '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC_C'
C_HARP = '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC.BP_Harp_SC_C'
C_QCTRL = '/SC_Base/Blueprints/BP_QuestCtrl_SC.BP_QuestCtrl_SC_C'
C_TB = '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C'


def v(name, t, cat, ed=False, arr=False):
    return [name, t, cat, ed, arr]


CONTRACT_FUNCS = [['StagePrepare', [['bRight', B, True], ['bAuto', B, True]]], ['StageIntro', []], ['StageBegin', []],
                  ['StageRequestEnd', []], ['StageOutro', []]]


def common_vars():
    return ([v('bAutoSim', B, '0-Contrato', True), v('bRightUse', B, '0-Contrato'), v('bInstrReady', B, '0-Contrato'),
             v('bStageDone', B, '0-Contrato')]
            + [v('VoInstr', SND, 'A-Autor', True), v('TitleKey', S, 'A-Autor', True), v('LineKey', S, 'A-Autor', True),
               v('Steps', I, 'A-Autor', True), v('bGiveOut', B, 'A-Autor', True), v('Partitura', O(C_PART), 'A-Autor', True)]
            + [v('Ph', I, 'Z-Estado'), v('PT', F, 'Z-Estado'), v('T', F, 'Z-Estado'), v('VoEndT', F, 'Z-Estado'),
               v('bSaid', B, 'Z-Estado'), v('bHandsOn', B, 'Z-Estado'), v('Alma', O(C_ALMA), 'Z-Estado'),
               v('Tool', O(C_TOOL), 'Z-Estado'), v('Panel', O(C_PANEL), 'Z-Estado')])


def common_funcs(p):
    # helpers con prefijo propio por guion (gotcha de colision de nombres de funcion del DSL)
    return [[p + 'Tick', [['Dt', F, True]]], [p + 'Find', []], [p + 'Say', [['Clip', SND, True]]], [p + 'SayAlma', [['Clip', SND, True]]],
            [p + 'PanelUp', []], [p + 'PanelDown', []], [p + 'HandsBack', []], [p + 'Prep', []], [p + 'IntroMech', []],
            [p + 'BeginMech', []], [p + 'EndMech', []], [p + 'OutroMech', []], [p + 'Mech', []]]


def common_cdo(vo, title, line, steps=1):
    return dict(VoInstr=VO(vo), TitleKey=title, LineKey=line, Steps=steps, bGiveOut=False, Partitura=R(DA), bAutoSim=False,
                bRightUse=True, bInstrReady=False, bStageDone=False, bHandsOn=True)


STAGES = [
    # nombre, prefijo, mecanica (var, clase), extras de variables, extras de funciones, cdo
    dict(name='BP_StageHall_V6_SC', p='SHa', k=-1,
         vars=[v('HD', O(C_HALL), 'Z-Estado'), v('Soul', O(C_SOUL), 'Z-Estado'), v('SensorColor', LC, 'A-Autor', True),
               v('SensorTag', N, 'A-Autor', True)] + [v(n, B, 'Z-Estado') for n in 'bHandDone bBornDone bHudDone'.split()],
         funcs=[['SHaHand', []], ['SHaBorn', []], ['SHaGoHud', []]],
         cdo=dict(SensorColor=C(0.35, 0.7, 1.0), SensorTag='hall_sensor', **common_cdo('V6_04', 't_hand', 'l_hand'))),
    dict(name='BP_StageEntering_V6_SC', p='SEn', k=0,
         vars=[v('BS', O(C_BSTAGE), 'Z-Estado'), v('BRig', O(C_BRIG), 'Z-Estado'), v('SensorColor', LC, 'A-Autor', True)],
         funcs=[['SEnHideMech', []], ['SEnShowMech', []]],
         cdo=dict(SensorColor=C(0.35, 0.7, 1.0), **common_cdo('V6_11', 't_entering', 'l_belly', 2))),
    dict(name='BP_StageRecognizing_V6_SC', p='SRe', k=1,
         vars=[v('HM', O(C_HM), 'Z-Estado'), v('SensorColor', LC, 'A-Autor', True)],
         funcs=[],
         cdo=dict(SensorColor=C(1.0, 0.34, 0.28), **common_cdo('V6_21', 't_recognizing', 'l_heart'))),
    dict(name='BP_StageLoving_V6_SC', p='SLo', k=2,
         vars=[v('MD', O(C_MD), 'Z-Estado'), v('HoldDelay', F, 'A-Autor', True)],
         funcs=[],
         cdo=dict(HoldDelay=99999.0, **common_cdo('V6_31', 't_loving', 'l_look', 2))),
    dict(name='BP_StageAttracting_V6_SC', p='SAt', k=3,
         vars=[v('AW', O(C_AW), 'Z-Estado'), v('Hang', O(C_HARP), 'Z-Estado'), v('bHangHold', B, 'Z-Estado'),
               v('bPrereq', B, 'Z-Estado')],
         funcs=[['SAtHold', []], ['SAtHideCtrls', []]],
         cdo=dict(**common_cdo('V6_41', 't_attracting', 'l_strike'))),
    dict(name='BP_StageSurrounding_V6_SC', p='SSu', k=4,
         vars=[v('TB', O(C_TB), 'Z-Estado'), v('bWaitTB', B, 'Z-Estado')],
         funcs=[['SSuStart', []]],
         cdo=dict(**common_cdo('V6_54', 't_surrounding', 'l_draw'))),
]

BPS = []
for st in STAGES:
    BPS.append(dict(name=st['name'], path=V6 + 'Blueprints/' + st['name'], create=True, prefix=st['p'], k=st['k'],
                    vars=common_vars() + st['vars'], funcs=CONTRACT_FUNCS + common_funcs(st['p']) + st['funcs'],
                    comps=[], cdo=st['cdo']))

if __name__ == '__main__':
    for b in BPS:
        names = [x[0] for x in b['vars']]
        assert len(names) == len(set(names)), 'variable repetida en ' + b['name']
        keys = [n[1:] if (n.startswith('b') and n[1:2].isupper()) else n for n in names]
        assert len(keys) == len(set(keys)), 'dos variables con el mismo getter en ' + b['name']
        fn = [f[0] for f in b['funcs']]
        assert len(fn) == len(set(fn)), 'funcion repetida en ' + b['name']
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump({'bps': BPS}, open(os.path.join(here, 'spec_b1.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('spec_b1.json:', ', '.join('%s (%d vars, %d funcs)' % (b['name'], len(b['vars']), len(b['funcs'])) for b in BPS))
