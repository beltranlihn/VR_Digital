# spec_b3.py (2026-11-21, pista paralela de la noche V6) - la ESTRUCTURA de la Fase B3, prioridades 1 y 2:
#   T23b  BP_LovingFocus_V6_SC: DUPLICADO de BP_MindDirector_SC (hereda sus ~200 variables, componentes y valores del CDO)
#         al que se le quitan TODAS sus funciones Md* y se le escriben las Lf* (copia recortada de mind_src.dsl, solo Aguas
#         quietas, con el foco) + el contrato. Y BP_StageLoving_V6_SC completo (reemplaza al minimo de b1).
#   T24b  BP_StageAttracting_V6_SC completo (reemplaza al minimo de b1) + BP_Harp_SC.Release() (funcion NUEVA, unica
#         excepcion del plan a "no tocar assets compartidos"; respaldo en _Deprecated/respaldo-v6-2026-11-21/).
#   T20b  solo los valores de instancia del Hall (hall_instancia_t20b.json, aparte); el guion del Hall completo queda pendiente.
#   python spec_b3.py -> spec_b3.json (lo leen ../t14/build_obrav6.py y b3_dsl.py)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(SRC, '..', '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(SRC, 't14'))
sys.path.insert(0, os.path.join(SRC, 'b1'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'bp_fuentes', 'MindVersions'))
import spec_obrav6 as T14
import spec_b1 as B1
import build_mind as BM          # VARS y FUNCS de BP_MindDirector_SC (fuente que compilo)

V6 = T14.V6
F, I, B, S, N, VEC, LC = 'float', 'int', 'bool', 'string', 'name', 'Vector', 'LinearColor'
O = lambda c: 'obj:' + c
SND, MI, SM, SMC = T14.SND, T14.MI, T14.SM, T14.SMC
R, VO = T14.R, T14.VO
v = T14.v
C_LF = V6 + 'Blueprints/BP_LovingFocus_V6_SC.BP_LovingFocus_V6_SC_C'

# ---------------------------------------------------------------- BP_LovingFocus_V6_SC
MD_FUNCS = [f for f, _ in BM.FUNCS] + ['MdCam', 'MdTravel']          # se quitan todas (las de la duplicada)
KEEP = ['MdBoot', 'MdBootMain', 'MdEye', 'MdCam', 'MdStill', 'MdDeliver', 'MdDone', 'MdMote', 'MdMoteWord', 'MdLaunch', 'MdPackets',
        'MdMain', 'MdLook', 'MdMix', 'MdSS', 'MdWord', 'MdSound', 'MdTake', 'MdHaptic', 'MdPulseHaptic', 'MdHands']
RENAME = lambda n: 'LfPlay' if n == 'MdSound' else 'Lf' + n[2:]
PARAMS = dict(BM.FUNCS)
PARAMS.update({'MdCam': [], 'MdTravel': [('On', B, True)]})
LF_FUNCS = ([[RENAME(f), [list(p) for p in PARAMS.get(f, [])]] for f in KEEP]
            + [['LfStep', [['Dt', F, True]]], ['LfGaze', []], ['LfFocus', [['Dt', F, True]]], ['LfDot', []], ['LfDotBoot', []],
               ['LfSound', []], ['LfFluid', []], ['LfCount', []],
               ['StageIntro', []], ['StageBegin', []], ['StageRequestEnd', []], ['StageOutro', []]])
LF_NEW_VARS = ([v(n, F, 'F-Foco', True) for n in ('FocusNeed FocusRise FocusFallMul FocusLight NoiseStir GraceDeg GraceOut AutoCycle AutoOn '
                                                  'DotDist DotSize StirVol HapFocus FocusHi FocusLo').split()]
               + [v('bAutoFocus', B, 'F-Foco', True), v('DotMat', MI, 'F-Foco', True), v('DotMesh', SM, 'F-Foco', True),
                  v('StirSound', SND, 'F-Foco', True), v('FocusOnSound', SND, 'F-Foco', True)]
               + [v(n, F, 'Z-Foco') for n in 'Focus FocusP FocusSec FocusTotal FocusHighT FocusLowT'.split()]
               + [v(n, I, 'Z-Foco') for n in 'FocusGainN FocusLostN Merged'.split()]
               + [v(n, B, 'Z-Foco') for n in 'bGrace bLooking bBegun bEndAsk'.split()]
               + [v('StirComp', O('/Script/Engine.AudioComponent'), 'Z-Foco'), v('DotComp', SMC, 'Z-Foco')])
LF_VARS = [list(x) for x in BM.VARS] + LF_NEW_VARS          # las de MindDirector ya vienen en el duplicado: el builder las salta
LF_CDO = dict(Mode=1, FocusNeed=0.6, FocusRise=1.5, FocusFallMul=4.0, FocusLight=0.6, NoiseStir=1.0, GazeDeg=10.0, GazeOut=14.0,
              GraceDeg=14.0, GraceOut=20.0, AutoCycle=14.0, AutoOn=0.7, DotDist=180.0, DotSize=0.03, StirVol=0.5, HapFocus=0.15,
              FocusHi=0.8, FocusLo=0.3, bAutoFocus=False, StartDelay=99999.0,
              # PLAN T23b: valores del 11-20 (RecvScale 0, PulseScale 0) y el punto guia
              RecvScale=0.0, PulseScale=0.0, WordOffset={'x': 0.0, 'y': 0.0, 'z': 0.0},
              DotMat=R('/Game/SoulCharger/Mechanics/Mind/Materials/M_FocusDot_SC.M_FocusDot_SC'),
              DotMesh=R('/Engine/BasicShapes/Sphere.Sphere'),
              StirSound=R(V6 + 'Audio/SFX/SFX_V6_FocusStir.SFX_V6_FocusStir'), FocusOnSound=R(V6 + 'Audio/SFX/SFX_V6_FocusOn.SFX_V6_FocusOn'))

# ---------------------------------------------------------------- BP_StageLoving_V6_SC (completo)
LOV_PART = ['Loving_Tut', 'Loving_InicioTope', 'Loving_Gracia', 'Loving_Voz36A', 'Loving_Voz37A', 'Loving_CierreQuieto',
            'Loving_DistraeA', 'Loving_DistraeEntre']
ATT_PART = ['Instr_AyudaA', 'Attr_HangSube', 'Attr_PoemaA', 'Attr_PoemaTope', 'Attr_AyudaInactivo', 'Attr_FraseSola', 'Attr_Voz45A',
            'Attr_HangSeVa']
PV = lambda rows: [v(T14.DN(r), F, 'C-Partitura', False, T14.PDEF[r][1] != 'f') for r in rows]
PC = lambda rows: {T14.DN(r): T14.PDEF[r][2] for r in rows}
LOV_VARS = (PV(LOV_PART)
            + [v(n, SND, 'A-Autor', True) for n in 'Vo32 Vo33 Vo34 Vo35a Vo35b Vo36 Vo37'.split()]
            + [v('Line2S', S, 'A-Autor', True), v('DemoId', I, 'A-Autor', True), v('FocusHold', F, 'A-Autor', True), v('LF', O(C_LF), 'Z-Estado')]
            + [v(n, F, 'Z-Estado') for n in 'BeginT LastHelpT'.split()]
            + [v(n, I, 'Z-Estado') for n in 'Step HelpN'.split()]
            + [v(n, B, 'Z-Estado') for n in 'bLfBegun bSaid34 bSaid36 bSaid37 bLine2'.split()])
LOV_CDO = dict(Vo32=VO('V6_32'), Vo33=VO('V6_33'), Vo34=VO('V6_34'), Vo35a=VO('V6_35a'), Vo35b=VO('V6_35b'), Vo36=VO('V6_36'),
               Vo37=VO('V6_37'), Line2S='l_drift', Steps=2, DemoId=5, FocusHold=1.5)
LOV_CDO.update(PC(LOV_PART))
LOV_FUNCS = [['SLoLoadP', []], ['SLoVoices', []], ['SLoTut', []], ['SLoHelp', []], ['SLoLine2', []]]

# ---------------------------------------------------------------- BP_StageAttracting_V6_SC (completo)
ATT_VARS = (PV(ATT_PART)
            + [v(n, SND, 'A-Autor', True) for n in 'Vo41h Vo42 Vo43 Vo44 Vo45'.split()]
            + [v('DemoId', I, 'A-Autor', True), v('HangDrop', F, 'A-Autor', True), v('InstrNotes', I, 'A-Autor', True), v('PoemNotes', I, 'A-Autor', True),
               v('HelpMax', I, 'A-Autor', True)]
            + [v(n, F, 'Z-Estado') for n in 'HangZ0 HangK LastNoteT CodaT DisT'.split()]
            + [v(n, I, 'Z-Estado') for n in 'NotesN HelpN'.split()]
            + [v(n, B, 'Z-Estado') for n in 'bRising bInstrHelp bSaid44 bSaid45 bDisOn bWorldPlays bHangSeen'.split()]
            + [v('SeenP', F, 'Z-Estado', False, True)])
ATT_CDO = dict(DemoId=6, Vo41h=VO('V6_41h'), Vo42=VO('V6_42'), Vo43=VO('V6_43'), Vo44=VO('V6_44'), Vo45=VO('V6_45'), HangDrop=90.0, InstrNotes=3,
               PoemNotes=8, HelpMax=2)
ATT_CDO.update(PC(ATT_PART))
ATT_FUNCS = [['SAtLoadP', []], ['SAtRise', [['Dt', F, True]]], ['SAtNotes', []], ['SAtCoda', [['Dt', F, True]]], ['SAtIdle', []], ['SAtStepOk', []], ['SAtWorld', []], ['SAtAutoNotes', []]]

# ---------------------------------------------------------------- BP_Harp_SC.Release (funcion NUEVA)
HARP = dict(name='BP_Harp_SC', path='/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC', create=False, vars=[], funcs=[['Release', []]],
            comps=[], cdo={})

BPS = [dict(name='BP_LovingFocus_V6_SC', path=V6 + 'Blueprints/BP_LovingFocus_V6_SC', create=False,
            dup_from='/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC', remove_funcs=MD_FUNCS,
            vars=LF_VARS, funcs=LF_FUNCS, comps=[], cdo=LF_CDO),
       dict(name='BP_StageLoving_V6_SC', path=V6 + 'Blueprints/BP_StageLoving_V6_SC', create=False, vars=LOV_VARS, funcs=LOV_FUNCS,
            comps=[], cdo=LOV_CDO),
       dict(name='BP_StageAttracting_V6_SC', path=V6 + 'Blueprints/BP_StageAttracting_V6_SC', create=False, vars=ATT_VARS, funcs=ATT_FUNCS,
            comps=[], cdo=ATT_CDO),
       HARP]

if __name__ == '__main__':
    for b in BPS:
        names = [x[0] for x in b['vars']]
        keys = [n[1:] if (n.startswith('b') and n[1:2].isupper()) else n for n in names]
        dup = sorted(set(k for k in keys if keys.count(k) > 1))
        assert not dup, '%s: getters repetidos %s' % (b['name'], dup)
    json.dump({'bps': BPS}, open(os.path.join(HERE, 'spec_b3.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('spec_b3.json:', ', '.join('%s (%d vars, %d funcs)' % (b['name'], len(b['vars']), len(b['funcs'])) for b in BPS))
