# spec_obrav6.py (2026-11-21, pista paralela de la noche V6) - la ESTRUCTURA de BP_ObraV6_SC (el director de la V6) y de
# BP_StageStub_V6_SC (el guion de prueba que cumple el contrato con esperas de StubWait s): variables (nombre, tipo,
# categoria, instancia, arreglo), componentes, funciones con sus parametros y los valores del CDO.
#   python spec_obrav6.py  ->  spec_obrav6.json  (lo leen build_obrav6.py, modo "estructura" y modo "cdo", y obrav6_dsl.py)
# Formato de cada variable: [nombre, tipo, categoria, instance_editable, es_arreglo]
#   tipo: float | int | bool | string | name | Vector | Rotator | LinearColor | obj:<ruta de clase>
# Sin espacios en las categorias: el DSL lee Variables|<categoria>|Get<Nombre>.
# Los bool pierden la b en el DSL (bAuto -> GetAuto); los guiones bajos tambien (por eso aca no hay guiones bajos).
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', '..', '..', '..', 'tools', 'unreal'))
from partitura_v6_def import P as PARTITURA   # la definicion de DA_Partitura_V6 (valores de creacion)

V6 = '/Game/SoulCharger/ObraV6/'
F, I, B, S, N, VEC, LC = 'float', 'int', 'bool', 'string', 'name', 'Vector', 'LinearColor'
O = lambda c: 'obj:' + c
SND = O('/Script/Engine.SoundBase')
MI = O('/Script/Engine.MaterialInterface')
SM = O('/Script/Engine.StaticMesh')
SKM = O('/Script/Engine.SkeletalMesh')
SMC = O('/Script/Engine.StaticMeshComponent')
LSD = O('/Script/Engine.LevelStreamingDynamic')
C_ALMA = '/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C'
C_HUD = '/Game/SoulCharger/Shared/HUD/Blueprints/BP_SoulHUD3D_SC.BP_SoulHUD3D_SC_C'
C_HALL = '/Game/SoulCharger/Hall/Blueprints/BP_HallDirector_SC.BP_HallDirector_SC_C'
C_SOUL = V6 + 'Blueprints/BP_SoulV6_SC.BP_SoulV6_SC_C'          # T12 (tiene que existir antes de esta tanda)
C_STUB = V6 + 'Blueprints/BP_StageStub_V6_SC.BP_StageStub_V6_SC_C'
C_PART = V6 + 'Partitura/BP_PartituraV6_SC.BP_PartituraV6_SC_C'
DA = V6 + 'Partitura/DA_Partitura_V6.DA_Partitura_V6'
VO = lambda n: {'refPath': V6 + 'Audio/VO/%s.%s' % (n, n)}
R = lambda p: {'refPath': p}
C = lambda r, g, b: {'r': r, 'g': g, 'b': b, 'a': 1.0}


def v(name, t, cat, ed=False, arr=False):
    return [name, t, cat, ed, arr]


# ------------------------------------------------------------------ la Partitura: copia local (fallback = valor de creacion)
# Solo las filas que usa el director. Nombre local = la fila sin guiones bajos (igual que el getter del DA en el DSL).
PART_ROWS = ['Titulo_RevelaIni', 'Titulo_RevelaFin', 'Bajada_RevelaIni', 'Bajada_RevelaFin', 'Logos_RevelaIni', 'Logos_RevelaFin',
             'Titulo_SaleIni', 'Titulo_SaleFin', 'Titulo_Fin', 'Hall_VeloAbreIni', 'Hall_VeloAbreFin', 'Hall_IntroA',
             'Trans_VeloCierra', 'Trans_TituloRevelaA', 'Trans_TituloDur', 'Trans_VeloMinimo', 'Trans_VeloAbre', 'Trans_CargaTope',
             'Alma_EntraTrasVelo', 'Alma_VozRetardo', 'Instr_SolapeVoz', 'Cierre_AlmaA', 'Cierre_VozRetardo', 'Invita_Retardo',
             'Invita_VeloAntesFinVoz', 'Instr_Tope', 'Etapa_Tope', 'Corte_Espera', 'Carga_SaleAntesFinVoz', 'Carga_Aviso',
             'Carga_Vuelo', 'Carga_Dur', 'Carga_Asienta', 'Carga_Vuelta', 'Carga_Nido', 'Final_Giro', 'Final_NegroRampa',
             'Final_AnilloSuelta', 'Final_Pausa', 'Final_Viaje', 'Res_PanelA', 'Res_AlmaA', 'Res_Explorar', 'Res_Cortafuegos',
             'Res_Tope', 'Creditos_Dur', 'Fin_Espera', 'Fundido_Dur']
PDEF = {p[0]: p for p in PARTITURA}
for r in PART_ROWS:
    assert r in PDEF, 'fila que no existe en partitura_v6_def: ' + r
DN = lambda n: n.replace('_', '')
PART_VARS = [v(DN(r), F, 'C-Partitura', False, PDEF[r][1] != 'f') for r in PART_ROWS]
PART_CDO = {DN(r): PDEF[r][2] for r in PART_ROWS}

# ------------------------------------------------------------------ BP_ObraV6_SC
STAGES = ['ENTERING', 'RECOGNIZING', 'LOVING', 'ATTRACTING', 'SURROUNDING']
CELLS = ['V6_Hall', 'V6_Entering', 'V6_Recognizing', 'V6_Loving', 'V6_Attracting', 'V6_Surrounding']
DIR_VARS = (
    # A-Autor (instancia): voces, colores, celdas, puntos, perillas tecnicas
    [v('VoWelcome', SND, 'A-Autor', True, True), v('VoClose', SND, 'A-Autor', True, True), v('VoInvite', SND, 'A-Autor', True, True),
     v('VeilTop', LC, 'A-Autor', True, True), v('VeilHor', LC, 'A-Autor', True, True), v('StageColor', LC, 'A-Autor', True, True),
     v('CavParam', N, 'A-Autor', True, True), v('RenderPct', F, 'A-Autor', True, True),
     v('CellPath', S, 'A-Autor', True, True), v('CellName', S, 'A-Autor', True, True), v('CellProbe', N, 'A-Autor', True, True),
     v('TitleMIs', MI, 'A-Autor', True, True), v('TpIn', N, 'A-Autor', True, True), v('TpSide', N, 'A-Autor', True, True),
     v('TpCharge', N, 'A-Autor', True, True), v('StartTag', N, 'A-Autor', True), v('AlmaTagA', N, 'A-Autor', True),
     v('AlmaTagB', N, 'A-Autor', True), v('AmbTag', N, 'A-Autor', True), v('IntroTag', N, 'A-Autor', True),
     v('LeadTag', N, 'A-Autor', True), v('LevelName', S, 'A-Autor', True),
     v('EyeRef', F, 'A-Autor', True), v('TitleDist', F, 'A-Autor', True), v('AlmaSclRate', F, 'A-Autor', True),
     v('AlmaVeloFrac', F, 'A-Autor', True), v('LogoStagger', F, 'A-Autor', True),
     v('PrewarmMats', MI, 'A-Autor', True, True), v('PrewarmMesh', SM, 'A-Autor', True), v('PrewarmFrames', I, 'A-Autor', True),
     v('PrewarmDist', F, 'A-Autor', True),
     v('HandMeshR', SKM, 'A-Autor', True), v('HandMeshL', SKM, 'A-Autor', True), v('HandMat', MI, 'A-Autor', True),
     v('HandScale', F, 'A-Autor', True), v('HandCurlRate', F, 'A-Autor', True),
     v('VoiceVol', F, 'A-Autor', True), v('SfxVol', F, 'A-Autor', True),
     v('Partitura', O(C_PART), 'A-Autor', True)]
    # B-Debug (instancia)
    + [v('DebugStage', I, 'B-Debug', True), v('Speed', F, 'B-Debug', True), v('bAuto', B, 'B-Debug', True),
       v('bUseStub', B, 'B-Debug', True), v('bSmoke', B, 'B-Debug', True)]
    + PART_VARS
    # Z-Estado
    + [v(n, I, 'Z-Estado') for n in 'Fase FaseNext K Verb CurIdx NextIdx LoadN CellWait Chosen PrewarmF PctIdx TitleSt'.split()]
    + [v(n, F, 'Z-Estado') for n in 'PT T DtS VoEndT ReqAt AlmaScl StartYaw'.split()]
    + [v(n, B, 'Z-Estado') for n in ('bFA bFB bFC bFD bSaid bLoaded bCellVis bRight bReq bDone bReady bAlmaTalk bAlmaTalked '
                                     'bAlmaGone bPrewarmed bHudDone bSoulBusy bEnded').split()]
    + [v('StartLoc', VEC, 'Z-Estado'), v('UnloadTag', N, 'Z-Estado'), v('PrewarmC', SMC, 'Z-Estado', False, True),
       v('CurLS', LSD, 'Z-Estado'), v('KeepLS', LSD, 'Z-Estado'), v('ChargeTP', O('/Script/Engine.Actor'), 'Z-Estado'),
       v('Alma', O(C_ALMA), 'Z-Estado'), v('Soul', O(C_SOUL), 'Z-Estado'), v('Hall', O(C_HALL), 'Z-Estado'),
       v('Hud', O(C_HUD), 'Z-Estado'), v('Stub', O(C_STUB), 'Z-Estado')])

PLANE = '/Engine/BasicShapes/Plane.Plane'
SPHERE = '/Engine/BasicShapes/Sphere.Sphere'
DIR_COMPS = [
    # el velo: esfera de 30 cm pegada a la camara (M_TourVeil_SC tiene bDisableDepthTest); sort 32600 como en la Obra
    dict(name='Veil', mesh=SPHERE, mat='/Game/SoulCharger/Obra/Materials/M_TourVeil_SC.M_TourVeil_SC',
         loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)', scale=(0.3, 0.3, 0.3), coll=False, hidden=False, sort=32600),
    # el titulo de la etapa sobre el velo: plano con MI_TourTitle_<ETAPA> (escala 4 x 1 como el FPlaceTitle de la demo); sort 32700
    dict(name='Title', mesh=PLANE, mat='/Game/SoulCharger/Obra/Titles/MI_TourTitle_ENTERING.MI_TourTitle_ENTERING',
         loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)', scale=(4, 1, 1), coll=False, hidden=True, sort=32700),
]

# Funciones: [nombre, [[param, tipo, es_entrada]]]. Todas con prefijo V6 (gotcha de colision de nombres: Boot, Run, Say,
# Mark, CellLoad... ya existen en otros BP y CallFunction|X se cablea a la homonima ajena).
SNDP = SND
DIR_FUNCS = (
    [['V6Boot', []], ['V6CmdLine', []], ['V6LoadPartitura', []], ['V6FindRefs', []], ['V6HudHide', []], ['V6HandsApply', []],
     ['V6PrewarmStart', []], ['V6PrewarmTick', []],
     ['V6Run', [['Dt', F, True]]], ['V6GoFase', []], ['V6Mark', []],
     ['V6CellLoad', []], ['V6CellUnload', []], ['V6UnloadKeep', []], ['V6CellTick', []], ['V6CellReady', []],
     ['V6CellFadeAudio', []], ['V6RenderPct', []],
     ['V6VeilTick', []], ['V6TitleTick', []], ['V6PawnTo', []], ['V6Recenter', []],
     ['V6AlmaTick', [['Dt', F, True]]], ['V6AlmaTalkCalc', []], ['V6AlmaPlace', [['Src', N, True], ['Dst', N, True]]],
     ['V6AlmaIn', []], ['V6AlmaAside', []], ['V6AlmaBack', []], ['V6AlmaOut', []],
     ['V6Say', [['Clip', SNDP, True]]], ['V6SayAlma', [['Clip', SNDP, True]]],
     ['V6StageCall', []], ['V6StageRead', []], ['V6StubCall', []], ['V6StubRead', []]]
    + [['V6Call%d' % k, []] for k in range(5)] + [['V6Read%d' % k, []] for k in range(5)]
    + [['V6HallPrep', []], ['V6HallIntro', []], ['V6FlowHall', []], ['V6HudBirth', []], ['V6IntroTitle', []],
       ['V6HandsTick', [['Dt', F, True]]], ['V6Charge', []], ['V6SoulBusyCalc', []], ['V6DebugJump', []],
       ['V6FinalCharge', []], ['V6Depart', []], ['V6HallReturn', []], ['V6HallExit', []], ['V6HallFlags', []]]
    + [['V6F%02d' % n, []] for n in range(19)])

DIR_CDO = dict(
    VoWelcome=[VO(n) for n in ['V6_10', 'V6_20', 'V6_30', 'V6_40', 'V6_50']],
    VoClose=[VO(n) for n in ['V6_17', 'V6_25', 'V6_38', 'V6_46', 'V6_60']],
    VoInvite=[VO(n) for n in ['V6_18', 'V6_26', 'V6_39', 'V6_47']],
    # CTop/CHor de los BP_StageRunner_SC de cada Test_* (out/t01.json) + indice 5 = final: NEGRO (decision del pedido)
    VeilTop=[C(0.55, 0.64, 0.82), C(0.40, 0.30, 0.31), C(0.0369, 0.0273, 0.0482), C(0.863, 0.745, 0.631), C(0.0027, 0.0033, 0.008), C(0.0, 0.0, 0.0)],
    VeilHor=[C(0.66, 0.73, 0.88), C(0.95, 0.85, 0.83), C(0.0176, 0.013, 0.0232), C(0.973, 0.815, 0.565), C(0.0137, 0.0194, 0.0395), C(0.0, 0.0, 0.0)],
    # StageCols / CavNames de BP_Obra_SC (out/t01.json)
    StageColor=[C(0.1095, 0.2122, 0.7454), C(0.7454, 0.0931, 0.147), C(0.3231, 0.1559, 0.7913), C(0.807, 0.3515, 0.0762), C(0.0782, 0.5395, 0.2747)],
    CavParam=['Charge_Entering', 'Charge_Recognizing', 'Charge_Loving', 'Charge_Attracting', 'Charge_Surrounding'],
    # [Hall, Entering, Recognizing, Loving, Attracting, Surrounding, final y resultados] (PLAN §5.1)
    RenderPct=[100.0, 100.0, 100.0, 100.0, 100.0, 115.0, 100.0],
    CellPath=[V6 + 'Maps/' + c for c in CELLS], CellName=CELLS,
    # que tag prueba que la celda ya esta en el mundo: hall_tiles (baldosas del Hall) y v6_start (TP de cada etapa)
    CellProbe=['hall_tiles'] + ['v6_start'] * 5,
    TitleMIs=[R('/Game/SoulCharger/Obra/Titles/MI_TourTitle_%s.MI_TourTitle_%s' % (s, s)) for s in STAGES],
    TpIn=['sc%d_alma_in' % k for k in range(5)], TpSide=['sc%d_alma_side' % k for k in range(5)],
    TpCharge=['sc%d_charge' % k for k in range(5)],
    StartTag='v6_start', AlmaTagA='ObraAlmaA', AlmaTagB='ObraAlmaB', AmbTag='v6_amb', IntroTag='hall_intro_title',
    LeadTag='V6LeadTP', LevelName='L_SoulCharger_V6',
    EyeRef=120.0, TitleDist=300.0, AlmaSclRate=1.5, AlmaVeloFrac=0.6, LogoStagger=0.3,
    PrewarmMats=[R('/Game/SoulCharger/Shared/HUD/Materials/M_ChargeHalo_SC.M_ChargeHalo_SC'),
                 R('/Game/SoulCharger/Shared/HUD/Materials/M_ChargeHaloTint_SC.M_ChargeHaloTint_SC'),
                 R(V6 + 'Materials/M_V6Panel_SC.M_V6Panel_SC'), R(V6 + 'Materials/M_V6Text_SC.M_V6Text_SC'),
                 R(V6 + 'Materials/M_V6Mantle_SC.M_V6Mantle_SC'), R(V6 + 'Materials/M_V6InstrFig_SC.M_V6InstrFig_SC'),
                 R(V6 + 'Materials/M_V6TravelDust_SC.M_V6TravelDust_SC')],
    PrewarmMesh=R(PLANE), PrewarmFrames=2, PrewarmDist=30.0,
    HandMeshR=R('/Game/InnerCanvas/Hands/SKM_ICMano8_R.SKM_ICMano8_R'), HandMeshL=R('/Game/InnerCanvas/Hands/SKM_ICMano8_L.SKM_ICMano8_L'),
    HandMat=R('/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC'), HandScale=0.9, HandCurlRate=16.0,
    VoiceVol=1.0, SfxVol=0.6, Partitura=R(DA),
    DebugStage=-1, Speed=1.0, bAuto=False, bUseStub=False, bSmoke=False,
    Fase=0, K=-1, bRight=True, Chosen=-1, AlmaScl=1.0, UnloadTag='None', CurIdx=0, PctIdx=0)
DIR_CDO.update(PART_CDO)

# ------------------------------------------------------------------ BP_StageStub_V6_SC (guion de prueba de la columna)
STUB_VARS = ([v('StubWait', F, 'A-Autor', True)]
             + [v(n, B, 'Z-Estado') for n in 'bRightUse bAutoSim bInstrReady bStageDone'.split()]
             + [v('Step', I, 'Z-Estado'), v('Clock', F, 'Z-Estado')])
STUB_FUNCS = [['StagePrepare', [['bRight', B, True], ['bAuto', B, True]]], ['StageIntro', []], ['StageBegin', []],
              ['StageRequestEnd', []], ['StageOutro', []], ['StubTick', [['Dt', F, True]]]]
STUB_CDO = dict(StubWait=3.0)

BPS = [
    dict(name='BP_StageStub_V6_SC', path=V6 + 'Blueprints/BP_StageStub_V6_SC', create=True,
         vars=STUB_VARS, funcs=STUB_FUNCS, comps=[], cdo=STUB_CDO),
    dict(name='BP_ObraV6_SC', path=V6 + 'Blueprints/BP_ObraV6_SC', create=True,
         vars=DIR_VARS, funcs=DIR_FUNCS, comps=DIR_COMPS, cdo=DIR_CDO),
]

if __name__ == '__main__':
    for b in BPS:
        names = [x[0] for x in b['vars']]
        assert len(names) == len(set(names)), 'variable repetida en ' + b['name']
        keys = [n[1:] if (n.startswith('b') and n[1:2].isupper()) else n for n in names]
        assert len(keys) == len(set(keys)), 'dos variables con el mismo getter en ' + b['name']
        fn = [f[0] for f in b['funcs']]
        assert len(fn) == len(set(fn)), 'funcion repetida en ' + b['name']
    json.dump({'bps': BPS}, open(os.path.join(HERE, 'spec_obrav6.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('spec_obrav6.json:', ', '.join('%s (%d vars, %d funcs, %d comps)' % (b['name'], len(b['vars']), len(b['funcs']), len(b['comps'])) for b in BPS))
