# make_jobs_corr1.py (CORRECCIONES-1, agente B) - arma src/jobs/20..28_corr1_*.py. Fuera de Unreal: python make_jobs_corr1.py
# Corre gen2.py (fuentes + validacion) y despues arma:
#   - con el constructor de siempre (../../t14/build_obrav6.py): estructura, cdo y grafos de las funciones NUEVAS;
#   - con tpl_lib.py + tpl_*.py: lecturas (20), Partitura (22b), cirugias (2Xb) y niveles (2Xc..).
# El orden de corrida para el agente de Unreal y lo que se mira despues de cada job: src/LEEME_FUENTES.md, seccion CORR1.
import ast, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))
OUTD = os.path.join(os.path.dirname(SRC), 'out')
JOBS = os.path.join(SRC, 'jobs')
fwd = lambda p: os.path.abspath(p).replace('\\', '/')
O = fwd(OUTD) + '/'

if subprocess.call([sys.executable, os.path.join(HERE, 'gen2.py')], cwd=HERE) != 0:
    raise SystemExit('gen2.py con ERRORES: no se arman los jobs')
sys.path.insert(0, HERE)
import gen2

SPEC, DSL = fwd(os.path.join(HERE, 'spec_corr1b_build.json')), fwd(os.path.join(HERE, 'dsl_corr1b.json'))
BPR = lambda n: gen2.NEW[n]['path'] + '.' + n
REC, SOUL, HALL, PANEL = BPR('BP_StageRecognizing_V6_SC'), BPR('BP_SoulV6_SC'), BPR('BP_StageHall_V6_SC'), BPR('BP_InstrPanel_V6_SC')
SURR, LF, ATT, DIR = BPR('BP_StageSurrounding_V6_SC'), BPR('BP_LovingFocus_V6_SC'), BPR('BP_StageAttracting_V6_SC'), BPR('BP_ObraV6_SC')
HM = '/Game/SoulCharger/Mechanics/Heart/Blueprints/BP_HeartManager_SC.BP_HeartManager_SC'
BIOHUB = '/Game/SoulCharger/Core/Signals/BP_BioHub.BP_BioHub'
AW = '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC.BP_AttractWorld_SC'
OBRA = '/Game/SoulCharger/Obra/Blueprints/BP_Obra_SC.BP_Obra_SC'
TBD = '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC'
FLUID = '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_FluidMedium_SC.BP_FluidMedium_SC'
DEMOAMB = '/Game/SoulCharger/Demo/Blueprints/BP_DemoAmb_SC.BP_DemoAmb_SC'
CELL = '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_LovingCell_SC.BP_LovingCell_SC'
M = '/Game/SoulCharger/ObraV6/Maps/'
LV = {'rec': M + 'V6_Recognizing', 'hall': M + 'V6_Hall', 'surr': M + 'V6_Surrounding', 'lov': M + 'V6_Loving', 'att': M + 'V6_Attracting',
      'ent': M + 'V6_Entering', 'per': '/Game/SoulCharger/ObraV6/L_SoulCharger_V6', 'test': M + 'Test_SoulV6',
      'bdw': '/Game/SoulCharger/Demo/Maps/L_Demo_Heart', 'obra': '/Game/SoulCharger/Obra/L_SoulCharger_Obra',
      'neutro': '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'}
CDO = lambda n: dict(gen2.NEW[n]['cdo'])

# ------------------------------------------------------------------------------------------------ cirugias (una lista por item)
OPS = {
 'heart': [dict(op='insert_first', bp=REC, graph='SReMech', new='CallFunction|SReGate'),
           dict(op='set_pin', bp=REC, graph='SRePrep', anchor='Class|BPHeartManagerSC|SetAutoHand', pin='bAutoHand', value='true',
                getter='Variables|A-Autor|GetYes')],
 'hall': [dict(op='insert_after', bp=HALL, graph='SHaTick', anchor='CallFunction|SHaMech', new=['CallFunction|SHaRing']),
          dict(op='bypass', bp=HALL, graph='SHaMech', anchor='CallFunction|SHaBorn')],
 'dibujo': [dict(op='branch_true', bp=PANEL, graph='DemoTick', literal='7', new='CallFunction|Demo7Tick'),
            dict(op='replace', bp=SURR, graph='StageIntro', anchor='CallFunction|SSuPanelUp', new='CallFunction|SSuPanelUpC1'),
            dict(op='replace', bp=SURR, graph='SSuMech', anchor='CallFunction|SSuTut', new='CallFunction|SSuTutC1')],
 'loving': [dict(op='insert_after', bp=LF, graph='EventGraph', anchor='CallFunction|LfStep', new=['CallFunction|LfFocusFx']),
            dict(op='replace', bp=LF, graph='LfStep', anchor='CallFunction|LfDot', new='CallFunction|LfDotC1')],
 'attracting': [dict(op='replace', bp=ATT, graph='SAtMech', anchor='CallFunction|SAtCoda', new='CallFunction|SAtCodaC1'),
                dict(op='replace', bp=ATT, graph='SAtMech', anchor='CallFunction|SAtRise', new='CallFunction|SAtRiseC1')],
 'audio': [dict(op='insert_after', bp=DIR, graph='V6Run', anchor='CallFunction|V6TitleTick',
                new=['CallFunction|V6AmbPick', 'CallFunction|V6AmbTick', 'CallFunction|V6SfxTick'])],
}
ALL_OPS = [o for k in ('heart', 'hall', 'dibujo', 'loving', 'attracting', 'audio') for o in OPS[k]]

# ------------------------------------------------------------------------------------------------ lecturas (job 20)
VER = json.load(open(os.path.join(HERE, 'verificar_corr1b.json'), encoding='utf-8'))
GRAPH_OF = {'BP_StageRecognizing_V6_SC': REC + ':SReMech', 'BP_StageHall_V6_SC': HALL + ':SHaMech', 'BP_StageSurrounding_V6_SC': SURR + ':SSuMech',
            'BP_LovingFocus_V6_SC': LF + ':LfStep', 'BP_StageAttracting_V6_SC': ATT + ':SAtMech', 'BP_ObraV6_SC': DIR + ':V6Run',
            'BP_SoulV6_SC': SOUL + ':Born', 'BP_InstrPanel_V6_SC': PANEL + ':DemoTick'}
verif = []
for k, x in VER['verificar'].items():
    verif.append({'id': k, 'graph': GRAPH_OF[x['donde'][0].split('.')[0]]})
for k, x in VER['pin'].items():
    verif.append({'id': k.split(' :')[0], 'graph': GRAPH_OF[x['donde'][0].split('.')[0]], 'pins': True})
verif += [{'id': 'Class|AudioComponent|SetVolumeMultiplier', 'graph': DIR + ':V6Run', 'pins': True},
          {'id': 'Class|BPHeartManagerSC|SetAutoHand', 'graph': REC + ':SRePrep', 'pins': True},
          {'id': 'Class|BPProtoSoulSC|GetSize', 'graph': SOUL + ':Born', 'pins': True}]
HMP = ['BackupAfter', 'ActivateDelay', 'DeactivateDelay', 'BeatDiv', 'StageBeats', 'OrbitAtBeat', 'HeartHorizMax', 'HeartVDropMin', 'HeartVDropMax',
       'VO16', 'VO16h', 'VO17a', 'VO17c', 'bAutoHand', 'bRightHand', 'bIgnoreTracking', 'bFakeBeat', 'bForceZone']
AWP = ['bDismantle', 'PadStagger', 'PadFlyTime', 'BodyFrom', 'BodySinkTime', 'EyePos', 'HangDrop', 'EndHold', 'LoopLen', 'Voice', 'Harp', 'Mode']
LFP = ['bWords', 'FocusLight', 'LightTol', 'NoiseStir', 'AgitActive', 'AgitCalm', 'SleepDim', 'FocusRise', 'FocusFallMul', 'GazeDeg', 'GazeOut',
       'StirVol', 'HapFocus', 'MergeGap', 'MergeTime', 'ShrinkBy', 'MainScaleHi', 'MainScaleLo', 'DotSize', 'DotDist', 'Mode']
LECT = dict(
    job='20_corr1_lecturas', out_dir=O,
    graphs={HM: ['HeartZoneFx', 'ReadBPM', 'CacheBio', 'BeatBackup', 'SenseHeart'], REC: ['SRePrep', 'SReMech'], HALL: ['SHaTick', 'SHaMech'],
            PANEL: ['DemoTick'], SURR: ['StageIntro', 'SSuMech'], LF: ['EventGraph', 'LfStep'], ATT: ['SAtMech'], DIR: ['V6Run']},
    cdos={'cdo_obra': (OBRA, ['AmbClips', 'AmbVolumes', 'AmbFadeIn', 'AmbFadeOut']), 'cdo_tb': (TBD, ['SlotColorA', 'SlotColorB']),
          'cdo_hm': (HM, HMP), 'cdo_aw': (AW, AWP)},
    bpvars=[HM, BIOHUB, AW, FLUID, DEMOAMB, CELL],
    verif=verif, ops=ALL_OPS,
    niveles={
     LV['bdw']: {'actores': [{'cls': 'BP_BioHub_C', 'props': '@vars:' + BIOHUB}, {'cls': 'BP_HeartManager_SC_C', 'props': HMP}]},
     LV['rec']: {'actores': [{'cls': 'BP_HeartManager_SC_C', 'props': HMP}, {'cls': 'BP_BioHub_C', 'props': []},
                             {'cls': 'BP_DemoAmb_SC_C', 'props': ['Clip', 'Volume']},
                             {'cls': 'BP_StageRecognizing_V6_SC_C', 'props': ['ZoneHold', 'HeartForceAt', 'bYes', 'GatePh']}]},
     LV['hall']: {'actores': [{'cls': 'BP_StageHall_V6_SC_C', 'props': ['RingFrom', 'RingForce', 'RingUntil', 'RingNearCm']},
                              {'cls': 'BP_ProtoSoul_SC_C', 'props': ['Size'], 'xform': True}], 'tags': ['hall_soul_present']},
     LV['surr']: {'actores': [{'cls': 'BP_TBDirector_NC_C', 'props': ['SlotColorA', 'SlotColorB']}, {'cls': 'BP_ICTutor_IC_C', 'props': []},
                              {'cls': 'BP_ICFlow_IC_C', 'props': []}, {'cls': 'BP_DemoAmb_SC_C', 'props': ['Clip', 'Volume']}]},
     LV['lov']: {'actores': [{'cls': 'BP_LovingCell_SC_C', 'props': [], 'xform': True, 'bounds': True},
                             {'cls': 'BP_FluidMedium_SC_C', 'props': ['FarCellCount', 'MidCellCount']}, {'cls': 'BP_LovingFocus_V6_SC_C', 'props': LFP}]},
     LV['att']: {'actores': [{'cls': 'BP_AttractWorld_SC_C', 'props': AWP}, {'cls': 'BP_Harp_SC_C', 'props': [], 'comps': True},
                             {'cls': 'BP_StageAttracting_V6_SC_C', 'props': ['HangLeaveSpan', 'HomeBlend', 'SfxVol']}], 'tags': ['v6_start', 'sc3_melody']},
     LV['ent']: {'actores': [{'cls': 'BP_DemoAmb_SC_C', 'props': ['Clip', 'Volume']}]},
     LV['per']: {'actores': [{'cls': 'BP_ObraV6_SC_C', 'props': ['DebugStage', 'Speed', 'bAuto', 'SfxVol', 'AmbFadeIn']},
                             {'cls': 'BP_SoulV6_SC_C', 'props': ['BodyBig', 'BigScale', 'HallRingFit']}]},
     LV['obra']: {'actores': [{'cls': 'BP_Obra_SC_C', 'props': ['AmbClips', 'AmbVolumes', 'AmbFadeIn', 'AmbFadeOut']}]},
     LV['test']: {'actores': [{'cls': 'BP_SoulV6_SC_C', 'props': ['BodyBig', 'HallRingFit']}]},
    })

# ------------------------------------------------------------------------------------------------ niveles (valores de instancia)
LFV = CDO('BP_LovingFocus_V6_SC')
LFV.pop('MergeGap')
NIV = {
 '23c_corr1_heart_nivel': dict(nivel=LV['rec'], delta=1, pasos=[
     dict(do='place', que='el BioHub que T10 quito (bHeartZone = bBioOk && ...)', asset='/Game/SoulCharger/Core/Signals/BP_BioHub', name='BioHub_V6',
          cls='BP_BioHub_C', loc=[0.0, 0.0, 0.0]),
     dict(do='set_file', que='los valores del BioHub de BDW', cls='BP_BioHub_C', file=O + '20_corr1_lect_L_Demo_Heart.json', key='BP_BioHub_C',
          desde='L_Demo_Heart', skip=[]),
     dict(do='set', que='respaldo a 12 s y sin las voces de la Obra', cls='BP_HeartManager_SC_C',
          values={'BackupAfter': 12.0, 'VO16': None, 'VO16h': None, 'VO17a': None, 'VO17c': None}),
     dict(do='set', que='las variables nuevas del guion en la instancia', cls='BP_StageRecognizing_V6_SC_C', values=CDO('BP_StageRecognizing_V6_SC'))]),
 '24c_corr1_hall_nivel_V6_Hall': dict(nivel=LV['hall'], delta=0, pasos=[
     dict(do='set', que='las perillas nuevas del guion en la instancia', cls='BP_StageHall_V6_SC_C', values=CDO('BP_StageHall_V6_SC'))]),
 '24d_corr1_hall_nivel_persistente': dict(nivel=LV['per'], delta=0, pasos=[
     dict(do='set', que='HallRingFit en Soul_V6', cls='BP_SoulV6_SC_C', values=CDO('BP_SoulV6_SC'))]),
 '24e_corr1_hall_nivel_Test_SoulV6': dict(nivel=LV['test'], delta=0, pasos=[
     dict(do='set', que='HallRingFit en SoulV6_Test', cls='BP_SoulV6_SC_C', values=CDO('BP_SoulV6_SC'))]),
 '25c_corr1_dibujo_nivel': dict(nivel=LV['surr'], delta=0, pasos=[
     dict(do='set', que='las perillas nuevas del guion en la instancia', cls='BP_StageSurrounding_V6_SC_C', values=CDO('BP_StageSurrounding_V6_SC'))]),
 '26c_corr1_loving_nivel': dict(nivel=LV['lov'], delta=0, pasos=[
     dict(do='set', que='8c: sin siluetas lejanas ni amebas medias (como Drift)', cls='BP_FluidMedium_SC_C', values={'FarCellCount': 0, 'MidCellCount': 0}),
     dict(do='set', que='8a 8b 8d: valores de la instancia (los mismos del CDO)', cls='BP_LovingFocus_V6_SC_C', values=LFV),
     dict(do='merge_gap', que='8d: MergeGap = radio de la ameba cargada + 60', cell_cls='BP_LovingCell_SC_C', lf_cls='BP_LovingFocus_V6_SC_C',
          add=60.0, fallback=110.0)]),
 '27c_corr1_attracting_nivel': dict(nivel=LV['att'], delta=1, pasos=[
     dict(do='melody_tp', que='el TP de la melodia: 90 cm al frente de v6_start, a EyePos.z - 5', tag='sc3_melody', from_tag='v6_start', fwd=90.0,
          dz=-5.0, aw_cls='BP_AttractWorld_SC_C', name='TP_sc3_melody'),
     dict(do='set', que='las perillas nuevas del guion en la instancia', cls='BP_StageAttracting_V6_SC_C', values=CDO('BP_StageAttracting_V6_SC')),
     dict(do='hang_span', que='HangLeaveSpan medido en el mundo', aw_cls='BP_AttractWorld_SC_C', guion_cls='BP_StageAttracting_V6_SC_C')]),
 '28e_corr1_audio_nivel': dict(nivel=LV['per'], delta=0, pasos=[
     dict(do='amb_comun', que='las camas y los efectos en la instancia del director', cls='BP_ObraV6_SC_C', bp=DIR, file=O + '20_corr1_lect_comun.json',
          values={k: v for k, v in CDO('BP_ObraV6_SC').items() if k != 'AmbClips'})], guardar_bp=['/Game/SoulCharger/ObraV6/Blueprints/BP_ObraV6_SC']),
}

PART = dict(job='22b_corr1_partitura', out=O + '22b_corr1_partitura.json', da='/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6.DA_Partitura_V6',
            da_pkg='/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6',
            valores={'Attr_HangSeVa': 1.5, 'Attr_HangSaleA': 0.5, 'Attr_HangSaleTope': 20.0, 'Attr_CodaCola': 2.5}, indices={'Instr_Tope': (1, 20.0)})

# ------------------------------------------------------------------------------------------------ armado
tpl = open(os.path.join(SRC, 't14', 'build_obrav6.py'), encoding='utf-8').read()
rd = lambda n: open(os.path.join(HERE, n), encoding='utf-8').read()
LIB, CIR, NIVB, LECB, PARB = rd('tpl_lib.py'), rd('tpl_cirugia.py'), rd('tpl_nivel.py'), rd('tpl_lecturas.py'), rd('tpl_partitura.py')
os.makedirs(JOBS, exist_ok=True)
ALLBUT = [b for b in gen2.NEW if b != 'BP_ObraV6_SC']
BUILD = [('21_corr1_estructura', 'estructura', ALLBUT), ('22_corr1_cdo', 'cdo', ALLBUT),
         ('23a_corr1_heart_grafos', 'grafos', ['BP_StageRecognizing_V6_SC']),
         ('24a_corr1_hall_grafos', 'grafos', ['BP_SoulV6_SC', 'BP_StageHall_V6_SC']),
         ('25a_corr1_dibujo_grafos', 'grafos', ['BP_InstrPanel_V6_SC', 'BP_StageSurrounding_V6_SC']),
         ('26a_corr1_loving_grafos', 'grafos', ['BP_LovingFocus_V6_SC']),
         ('27a_corr1_attracting_grafos', 'grafos', ['BP_StageAttracting_V6_SC']),
         ('28a_corr1_audio_estructura', 'estructura', ['BP_ObraV6_SC']), ('28b_corr1_audio_cdo', 'cdo', ['BP_ObraV6_SC']),
         ('28c_corr1_audio_grafos', 'grafos', ['BP_ObraV6_SC'])]
made = []


def emit(name, s):
    ast.parse(s)
    open(os.path.join(JOBS, name + '.py'), 'w', encoding='utf-8').write(s)
    made.append(name)


for name, mode, only in BUILD:
    s = (tpl.replace("'__SPEC__'", repr(SPEC)).replace("'__DSL__'", repr(DSL)).replace("'__MODE__'", repr(mode))
         .replace("'__OUT__'", repr(O + name + '.json')).replace('ONLY = __ONLY__', 'ONLY = ' + repr(only)))
    for m in ("= '__SPEC__'", "= '__DSL__'", "= '__MODE__'", "= '__OUT__'", '= __ONLY__'):
        assert m not in s, m
    emit(name, s)
hdr = lambda name, cfg: '%s\n# ======== job %s (armado por src/corr1/b/make_jobs_corr1.py: no editar a mano)\nCFG = %s\n' % (LIB, name, repr(cfg))
emit('20_corr1_lecturas', hdr('20_corr1_lecturas', LECT) + CIR.replace('\ndef run():', '\ndef run_cirugia_job():') + LECB)
emit('22b_corr1_partitura', hdr('22b_corr1_partitura', PART) + PARB)
for key, nm in (('heart', '23b_corr1_heart_cirugias'), ('hall', '24b_corr1_hall_cirugias'), ('dibujo', '25b_corr1_dibujo_cirugias'),
                ('loving', '26b_corr1_loving_cirugias'), ('attracting', '27b_corr1_attracting_cirugias'), ('audio', '28d_corr1_audio_cirugia')):
    emit(nm, hdr(nm, dict(job=nm, out=O + nm + '.json', ops=OPS[key])) + CIR)
for nm, cfg in NIV.items():
    c = dict(cfg)
    c.update(job=nm, out=O + nm + '.json')
    emit(nm, hdr(nm, c) + NIVB)
json.dump({'ops': OPS, 'niveles': NIV, 'partitura': PART}, open(os.path.join(HERE, 'cirugias_niveles_corr1b.json'), 'w', encoding='utf-8'), indent=1,
          ensure_ascii=False, default=str)
for n in sorted(made):
    print('jobs/%s.py  %d bytes' % (n, os.path.getsize(os.path.join(JOBS, n + '.py'))))
