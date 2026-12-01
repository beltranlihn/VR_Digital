# spec_b2.py (2026-11-21, pista paralela de la noche V6) - la ESTRUCTURA que agrega la Fase B2 (T26 + T27):
#   - BP_ObraV6_SC: variables, componentes (Dust, EndText) y funciones NUEVAS del final (el builder agrega solo lo que falta);
#   - BP_ResultsV6_SC: nace como DUPLICADO de BP_DemoResults_SC (AssetTools.duplicate en llamada directa, ver LEEME) y aca se
#     le quitan las funciones de la demo y se le agregan las suyas;
#   - los seis guiones: las variables de resultados Res* (las lee el director en la fase 7) y su funcion <p>Res.
#   python spec_b2.py -> spec_b2.json (lo leen ../t14/build_obrav6.py, modos estructura y cdo, y b2_dsl.py)
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 't14'))
sys.path.insert(0, os.path.join(HERE, '..', 'b1'))
import spec_obrav6 as T14
import spec_b1 as B1

V6 = T14.V6
F, I, B, S, N, VEC, LC = 'float', 'int', 'bool', 'string', 'name', 'Vector', 'LinearColor'
O = lambda c: 'obj:' + c
SND, MI, SM, SMC = T14.SND, T14.MI, T14.SM, T14.SMC
R, VO, C = T14.R, T14.VO, T14.C
v = T14.v
C_RES = V6 + 'Blueprints/BP_ResultsV6_SC.BP_ResultsV6_SC_C'
C_RIG = '/SC_Sequencer/Blueprints/BP_SeqRig_SC.BP_SeqRig_SC_C'
C_BTN = '/Game/SoulCharger/Shared/Results/Blueprints/BP_ShareButton_SC.BP_ShareButton_SC_C'
C_CRED = '/Game/SoulCharger/Obra/Blueprints/BP_Credits_SC.BP_Credits_SC_C'
C_TB = '/SC_Draw/Blueprints/BP_TBDirector_NC.BP_TBDirector_NC_C'
PANE = '/Game/SoulCharger/Demo/Materials/M_DemoResPane_SC.M_DemoResPane_SC'
STRIP_MI = '/Game/SoulCharger/ObraV6/Materials/MI_V6Text_Res_SC.MI_V6Text_Res_SC'   # (fase C) la franja con el atlas T_V6TextsRes
RT2D = O('/Script/Engine.TextureRenderTarget2D')
MID = O('/Script/Engine.MaterialInstanceDynamic')

# ---------------------------------------------------------------- Partitura: filas nuevas que copia el director
PART_ROWS_B2 = ['Res_Voz63_Cues', 'Res_AyudaA', 'Salida_HallA', 'Const_AlmaLlega', 'Const_Voz', 'Const_TrasVoz', 'Alma_AlLadoDur']
for r in PART_ROWS_B2:
    assert r in T14.PDEF, r
PART_VARS_B2 = [v(T14.DN(r), F, 'C-Partitura', False, T14.PDEF[r][1] != 'f') for r in PART_ROWS_B2]
PART_CDO_B2 = {T14.DN(r): T14.PDEF[r][2] for r in PART_ROWS_B2}
ALL_PART_ROWS = T14.PART_ROWS + PART_ROWS_B2

# ---------------------------------------------------------------- BP_ObraV6_SC (lo que agrega B2)
DIR_VARS_B2 = (
    [v(n, SND, 'A-Autor', True) for n in 'VoFinal61 VoRes63 VoRes64 VoRes65 VoRes66 VoShare67 VoKeep68 VoConst69 VoConst69k VoConst70 VoEnd71'.split()]
    + [v('SoulRestTag', N, 'A-Autor', True), v('SketchTag', N, 'A-Autor', True), v('AlmaExitTag', N, 'A-Autor', True),
       v('ShareYesTag', N, 'A-Autor', True), v('ShareNoTag', N, 'A-Autor', True), v('KeepMI', MI, 'A-Autor', True),
       v('DustMat', MI, 'A-Autor', True)]
    + [v(n, F, 'A-Autor', True) for n in ('SketchSize AlmaResDeg AlmaResDist AlmaResScl BtnDist BtnDown BtnSide BtnTilt DustSpeed '
                                          'EndTextDist ResV64Retardo ResTrasVerTodo').split()]
    + [v('SoulFreeMode', I, 'A-Autor', True), v('DebugShare', I, 'B-Debug', True)]
    + PART_VARS_B2
    + [v(n, F, 'Z-Estado') for n in 'VoStartT AllSeenAt DustA DustTgt AsideAt'.split()]
    + [v('AlmaTint', F, 'A-Autor', True), v('TintK', I, 'Z-Estado')]
    + [v(n, I, 'Z-Estado') for n in 'BuildStep LightN SeenN LastPressN'.split()]
    + [v(n, B, 'Z-Estado') for n in 'bShare bPicked bFree bTpEyed bResBuilt'.split()]
    + [v('Seen', B, 'Z-Estado', False, True), v('LeadHome', VEC, 'Z-Estado'), v('Known', O('/Script/Engine.Actor'), 'Z-Estado', False, True),
       v('Results', O(C_RES), 'Z-Estado'), v('Rig', O(C_RIG), 'Z-Estado'), v('BtnYes', O(C_BTN), 'Z-Estado'), v('BtnNo', O(C_BTN), 'Z-Estado')]
    # los resultados de cada etapa, leidos del guion en la fase 7 (V6ResRead) y empujados a BP_ResultsV6_SC en la 11 (V6ResPush)
    + [v('ResScores', F, 'Y-Resultados', False, True), v('ResBeats', I, 'Y-Resultados'), v('ResFocusSec', F, 'Y-Resultados'),
       v('ResFocusTotal', F, 'Y-Resultados'), v('ResMerged', I, 'Y-Resultados'), v('ResNotesV', I, 'Y-Resultados', False, True),
       v('ResNotesPh', F, 'Y-Resultados', False, True), v('ResNotesVel', F, 'Y-Resultados', False, True), v('ResInk', F, 'Y-Resultados'),
       v('ResStrokes', I, 'Y-Resultados')])
DIR_COMPS_B2 = [
    # el polvo de viaje pegado a la camara (SM_DrawDust_SC: 1.200 quads). BoundsScale grande: el VS mueve los vertices lejos.
    dict(name='Dust', mesh='/Game/SoulCharger/Mechanics/Draw/Meshes/SM_DrawDust_SC.SM_DrawDust_SC',
         mat=V6 + 'Materials/M_V6TravelDust_SC.M_V6TravelDust_SC', loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)',
         scale=(1, 1, 1), coll=False, hidden=False, vis=False, bounds=200.0, sort=32650),
    # el texto final "You can take off your headset now." sobre el velo (sort sobre el titulo)
    dict(name='EndText', mesh='/Engine/BasicShapes/Plane.Plane', mat=V6 + 'Materials/MI_V6Text_Headset_SC.MI_V6Text_Headset_SC',
         loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)', scale=(1.336, 0.12, 1), coll=False, hidden=False, vis=False, sort=32800),
]
NEW_DIR_FUNCS = (['V6DustTick', 'V6HideCell', 'V6HudVanish', 'V6SketchVanish', 'V6SketchAppear', 'V6SketchPlace', 'V6SoulFreeCalc',
                  'V6SoulFollow', 'V6SoulRest', 'V6SoulKeep', 'V6SoulConst', 'V6ResRead', 'V6ResPush', 'V6ResBuildTick', 'V6ResShow',
                  'V6ResCues', 'V6ResLight', 'V6ResHover', 'V6ResOut', 'V6RigFind', 'V6TpEye', 'V6AlmaRes', 'V6AlmaExit',
                  'V6BtnShow', 'V6BtnYes', 'V6BtnNo', 'V6BtnArm', 'V6BtnPick', 'V6BtnChosen', 'V6ResHide', 'V6RigOff', 'V6BtnGone', 'V6CreditsShow', 'V6LeadHome', 'V6EndShow', 'V6SoulOverVeil', 'V6AlmaTint']
                 + ['V6Res%d' % k for k in range(5)])
DIR_FUNCS_B2 = [[f, [['Dt', F, True]] if f == 'V6DustTick' else []] for f in NEW_DIR_FUNCS]
DIR_CDO_B2 = dict(
    VoFinal61=VO('V6_61'), VoRes63=VO('V6_63'), VoRes64=VO('V6_64'), VoRes65=VO('V6_65'), VoRes66=VO('V6_66'), VoShare67=VO('V6_67'),
    VoKeep68=VO('V6_68'), VoConst69=VO('V6_69'), VoConst69k=VO('V6_69k'), VoConst70=VO('V6_70'), VoEnd71=VO('V6_71'),
    SoulRestTag='V6SoulRestTP', SketchTag='V6SketchTP', AlmaExitTag='hall_alma_exit', ShareYesTag='share_yes', ShareNoTag='share_no',
    KeepMI=R(V6 + 'Materials/MI_V6Btn_Keep_SC.MI_V6Btn_Keep_SC'), DustMat=R(V6 + 'Materials/M_V6TravelDust_SC.M_V6TravelDust_SC'),
    # composicion de GUION-V6 §11.1: dibujo en una esfera de 36 cm · Alma 45 grados a la izquierda, 2,2 m, escala 0,5 ·
    # botones a 1,5 m, 42 cm bajo los ojos, +-16 cm, 15 grados
    SketchSize=36.0, AlmaResDeg=-45.0, AlmaResDist=220.0, AlmaResScl=0.5, BtnDist=150.0, BtnDown=42.0, BtnSide=16.0, BtnTilt=15.0,
    DustSpeed=600.0, EndTextDist=200.0,
    # PROPUESTA de filas nuevas de la Partitura (GUION §11.2: "fin de V6_63 + 0,5" y "si ya recorrio los seis, sigue 3 s
    # despues"): mientras no esten en DA_Partitura_V6 viven aca, como perilla de instancia
    ResV64Retardo=0.5, ResTrasVerTodo=3.0,
    SoulFreeMode=7, DebugShare=-1, AsideAt=-1.0, AlmaTint=0.35, TintK=-9)
DIR_CDO_B2.update(PART_CDO_B2)

# ---------------------------------------------------------------- BP_ResultsV6_SC (duplicado de BP_DemoResults_SC)
DEMO_FUNCS = ['ResEnsure', 'ResLabelsOn', 'ResBoot', 'ResHubCalm', 'ResHub', 'ResBreath', 'ResDraw', 'ResHeart', 'ResData', 'DrawEEG',
              'DrawPulse', 'DrawBreath', 'DrawCalm', 'ResLabels', 'ResPlace', 'ResShow', 'ResHide', 'ResTick']
# lo que ya trae el duplicado (categoria Default): se declara para las macros; si faltara, el builder lo agrega
RES_DEMO_VARS = [v('RTs', RT2D, 'Default', False, True), v('MIDs', MID, 'Default', False, True), v('Dist', F, 'Default', True),
                 v('Drop', F, 'Default', True), v('BodyMat', MI, 'Default', True), v('RingMat', MI, 'Default', True),
                 v('bShown', B, 'Default')]
RES_DEMO_COMPS = ['Base', 'Sheet', 'WinEEG', 'WinPulse', 'WinBreath', 'WinCalm', 'Trace', 'AppearLuz', 'LblEEG', 'LblPulse', 'LblBreath',
                  'LblCalm', 'Big', 'Note']
RES_VARS = (RES_DEMO_VARS
            + [v('BreathScores', F, 'A-Datos', False, True), v('Beats', I, 'A-Datos'), v('FocusSec', F, 'A-Datos'), v('FocusTotal', F, 'A-Datos'),
               v('Merged', I, 'A-Datos'), v('NotesV', I, 'A-Datos', False, True), v('NotesPh', F, 'A-Datos', False, True),
               v('NotesVel', F, 'A-Datos', False, True), v('Ink', F, 'A-Datos'), v('Strokes', I, 'A-Datos')]
            + [v('Titles', S, 'B-Textos', True, True), v('Phrases', S, 'B-Textos', True, True), v('HintText', S, 'B-Textos', True),
               v('LblBreathT', S, 'B-Textos', True), v('LblHeartT', S, 'B-Textos', True), v('LblFocusT', S, 'B-Textos', True),
               v('LblMelodyT', S, 'B-Textos', True)]
            + [v('HoverLoc', VEC, 'C-Apuntar', True, True), v('HoverR', F, 'C-Apuntar', True, True), v('SoulTag', N, 'C-Apuntar', True),
               v('SketchTag', N, 'C-Apuntar', True), v('HoverBoost', F, 'C-Apuntar', True), v('LitRate', F, 'C-Apuntar', True),
               v('HoverSound', SND, 'C-Apuntar', True), v('LightSound', SND, 'C-Apuntar', True), v('Tint', LC, 'C-Apuntar', True),
               v('Voices', I, 'C-Apuntar', True)]
            + [v('StripRect', VEC, 'C-Apuntar', True, True), v('StripMeta', VEC, 'C-Apuntar', True, True)]
            + [v('BuildStepIn', I, 'Z-Estado'), v('bBuilt', B, 'Z-Estado'), v('HoverId', I, 'Z-Estado'), v('HBest', I, 'Z-Estado'),
               v('HBestD', F, 'Z-Estado'), v('Lit', F, 'Z-Estado', False, True), v('LitTgt', F, 'Z-Estado', False, True),
               v('StripMID', MID, 'Z-Estado')])
RES_COMPS = [
    # (agente Unreal) la franja va ENCIMA del marco (debajo chocaba con los botones a 42 cm) y mirando al usuario (+X del actor)
    # la franja de texto al pie del marco (80 x 9 cm, letra de 26 mm) con el vidrio de la demo (Card = RT de la frase)
    dict(name='Strip', mesh='/Engine/BasicShapes/Plane.Plane', mat=PANE, loc=(0, 0, 33), rot='(Pitch=0.000000,Yaw=-90.000000,Roll=90.000000)',
         scale=(0.8, 0.09, 1), coll=False, hidden=False),
    # lo que ve el laser: el panel (caja fina) y dos esferas invisibles en el alma y el dibujo (tag Aimable via el actor)
    dict(name='PanelHit', mesh='/Engine/BasicShapes/Cube.Cube', mat=None, loc=(0, 0, 0), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)',
         scale=(0.02, 1.0, 0.56), coll=True, hidden=True),
    dict(name='SoulHit', mesh='/Engine/BasicShapes/Sphere.Sphere', mat=None, loc=(0, 0, -500), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)',
         scale=(0.24, 0.24, 0.24), coll=True, hidden=True),
    dict(name='SketchHit', mesh='/Engine/BasicShapes/Sphere.Sphere', mat=None, loc=(0, 0, -500), rot='(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)',
         scale=(0.4, 0.4, 0.4), coll=True, hidden=True),
]
RES_FUNCS = [['Build', [['Step', I, True]]], ['Show', []], ['Hide', []], ['Light', [['K', I, True]]], ['Hover', [['Id', I, True]]],
             ['HoverAt', [['Loc', VEC, True], ['bHit', B, True]]],
             ['RVBoot', []], ['RVEnsure', []], ['RVLabelsOff', []], ['RVPlace', []], ['RVDrawBreath', []], ['RVDrawHeart', []],
             ['RVDrawFocus', []], ['RVDrawMelody', []], ['RVDrawStrip', [['I', I, True]]], ['RVHoverSet', [['Id', I, True]]],
             ['RVTick', [['Dt', F, True]]]]
_TO = os.path.join(HERE, '..', '..', '..', '..', '..', '..', 'tools', 'obra_v6', 'out')
RES_RJ = json.load(open(os.path.join(_TO, 'texts_rects_v6_res.json'), encoding='utf-8'))
RES_MJ = json.load(open(os.path.join(_TO, 'texts_meta_v6_res.json'), encoding='utf-8'))
RES_KEYS = ['res_breath_f', 'res_heart_f', 'res_focus_f', 'res_melody_f', 'res_soul_f', 'res_drawing_f']
TITLES = ['YOUR BREATH', 'YOUR HEART', 'YOUR FOCUS', 'YOUR MELODY', 'YOUR SOUL', 'YOUR DRAWING']
PHRASES = ['One circle for each cycle you breathed with the place.', 'Every beat you felt with your hand on your chest.',
           'The time your attention rested, and the light it gathered.', 'The notes you played. Pull the trigger to hear them again.',
           'Charged by your breath, heart, focus, sound and movement.', 'What you carried inside, given a shape.']
V3 = lambda x, y, z: {'x': x, 'y': y, 'z': z}
RES_CDO = dict(
    Titles=TITLES, Phrases=PHRASES, HintText='Point to look closer',
    LblBreathT='BREATH', LblHeartT='HEART', LblFocusT='FOCUS', LblMelodyT='MELODY',
    # VERIFICAR (medir en el editor): centro de cada ventana en coordenadas LOCALES del actor (el panel de la demo mide
    # ~100 x 56 cm; tres ventanas anchas apiladas a un lado y la alta al otro). Orden: BREATH (WinBreath), HEART (WinPulse),
    # FOCUS (WinEEG), MELODY (WinCalm).
    HoverLoc=[V3(0, 13.6, -17), V3(0, 13.6, 0), V3(0, 13.6, 17), V3(0, -36, 0)],
    HoverR=[16.0, 16.0, 16.0, 26.0, 14.0, 24.0],
    SoulTag='V6SoulRestTP', SketchTag='V6SketchTP', HoverBoost=0.35, LitRate=3.0,
    HoverSound=R('/Game/SoulCharger/Demo/Audio/Mix/SND_Demo_HoverOn.SND_Demo_HoverOn'),
    LightSound=R('/SC_Base/Audio/ProtoSelect.ProtoSelect'),
    Tint=C(0.6, 0.75, 0.7), Voices=17, Dist=160.95, Drop=8.0,
    StripRect=[V3(*RES_RJ[k][:3]) for k in RES_KEYS], StripMeta=[V3(RES_RJ[k][3], RES_MJ[k]['plano_ancho_cm'], RES_MJ[k]['plano_alto_cm']) for k in RES_KEYS],
    Beats=-1, FocusSec=-1.0, FocusTotal=0.0, Merged=-1, Ink=-1.0, Strokes=-1, HoverId=-1)

BPS = [dict(name='BP_ObraV6_SC', path=V6 + 'Blueprints/BP_ObraV6_SC', create=False, vars=DIR_VARS_B2, funcs=DIR_FUNCS_B2,
            comps=DIR_COMPS_B2, cdo=DIR_CDO_B2),
       dict(name='BP_ResultsV6_SC', path=V6 + 'Blueprints/BP_ResultsV6_SC', create=False, dup_from='/Game/SoulCharger/Demo/Blueprints/BP_DemoResults_SC',
            remove_funcs=DEMO_FUNCS, vars=RES_VARS, funcs=RES_FUNCS, comps=RES_COMPS, cdo=RES_CDO, comp_refs=RES_DEMO_COMPS)]

# (agente Unreal, B2) BP_SoulV6_SC: una funcion nueva OverVeil (el alma sobre el velo negro de la carga final y el viaje)
BPS.append(dict(name='BP_SoulV6_SC', path=V6 + 'Blueprints/BP_SoulV6_SC', create=False, vars=[], funcs=[['OverVeil', []]], comps=[], cdo={}))

# ---------------------------------------------------------------- los guiones: resultados de cada etapa
GUION_RES = {
    'BP_StageHall_V6_SC': [],
    'BP_StageEntering_V6_SC': [v('ResScores', F, 'Y-Resultados', False, True)],
    'BP_StageRecognizing_V6_SC': [v('ResBeats', I, 'Y-Resultados')],
    'BP_StageLoving_V6_SC': [v('ResFocusSec', F, 'Y-Resultados'), v('ResFocusTotal', F, 'Y-Resultados'), v('ResMerged', I, 'Y-Resultados')],
    'BP_StageAttracting_V6_SC': [v('ResNotesV', I, 'Y-Resultados', False, True), v('ResNotesPh', F, 'Y-Resultados', False, True),
                                 v('ResNotesVel', F, 'Y-Resultados', False, True)],
    'BP_StageSurrounding_V6_SC': [v('ResInk', F, 'Y-Resultados'), v('ResStrokes', I, 'Y-Resultados')],
}
GUION_RES_CDO = {'BP_StageRecognizing_V6_SC': dict(ResBeats=-1), 'BP_StageLoving_V6_SC': dict(ResFocusSec=-1.0, ResMerged=-1),
                 'BP_StageSurrounding_V6_SC': dict(ResInk=-1.0, ResStrokes=-1)}
for b in B1.BPS:
    BPS.append(dict(name=b['name'], path=b['path'], create=False, prefix=b['prefix'], vars=GUION_RES[b['name']],
                    funcs=[[b['prefix'] + 'Res', []]], comps=[], cdo=GUION_RES_CDO.get(b['name'], {})))

if __name__ == '__main__':
    d_all = {b['name']: [x[0] for x in b['vars']] for b in T14.BPS}
    for b in BPS:
        names = [x[0] for x in b['vars']] + d_all.get(b['name'], [])
        keys = [n[1:] if (n.startswith('b') and n[1:2].isupper()) else n for n in names]
        assert len(keys) == len(set(keys)), 'getter repetido en ' + b['name'] + ': ' + str([k for k in keys if keys.count(k) > 1])
    json.dump({'bps': BPS}, open(os.path.join(HERE, 'spec_b2.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('spec_b2.json:', ', '.join('%s (+%d vars, +%d funcs, +%d comps)' % (b['name'], len(b['vars']), len(b['funcs']), len(b['comps'])) for b in BPS))
