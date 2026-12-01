# soul_spec.py (T12, 2026-11-21) - estructura de BP_SoulV6_SC (el alma de la V6, PLAN-DESARROLLO-V6 §1.5) -> soul_spec.json
# Formato del constructor build_v6.py (copia de tools/bp_fuentes/InnerCanvas/build_ic.py con tipo y padre de componente).
# Dos cuerpos (BodyN normal / BodyH sin prueba de profundidad, el material del HUD) y dos anillos (RingN / RingH): cada uno crea
# su MID UNA vez (SetScalarParameterValueOnMaterials) y el relevo de material es un cambio de visibilidad en el mismo cuadro.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
F, I, B, VEC, LCL, ROT, XF = 'float', 'int', 'bool', 'Vector', 'LinearColor', 'Rotator', 'Transform'
O = lambda c: 'obj:' + c
SND = O('/Script/Engine.SoundBase')
ACT = O('/Script/Engine.Actor')
HUD = O('/Game/SoulCharger/Shared/HUD/Blueprints/BP_SoulHUD3D_SC.BP_SoulHUD3D_SC_C')
PART = O('/Game/SoulCharger/ObraV6/Partitura/BP_PartituraV6_SC.BP_PartituraV6_SC_C')
PLANE = '/Engine/BasicShapes/Plane.Plane'
SPH = '/SC_Base/Meshes/SM_AlmaSphere.SM_AlmaSphere'
RING = '/Game/SoulCharger/Shared/ChargeRing/SM_ChargeRing_SC.SM_ChargeRing_SC'
NS = '/Game/SoulCharger/Mechanics/Mind/VFX/NS_ThoughtMotes_SC.NS_ThoughtMotes_SC'
SMC = '/Script/Engine.StaticMeshComponent'
NC = '/Script/Niagara.NiagaraComponent'
P90 = '(Pitch=-90.000000,Yaw=0.000000,Roll=0.000000)'
Z = '(Pitch=0.000000,Yaw=0.000000,Roll=0.000000)'


def v(n, t, cat, ed=False, arr=False):
    return [n, t, cat, ed, arr]


def ks(cat, names, t=F, ed=True):
    return [v(n, t, cat, ed) for n in names.split()]


VARS = ([v('Partitura', PART, '1-Partitura', True)]
        + ks('2-Perillas', 'BigScale Speed ArcCm BodyBig RestS FollowK FollowMin CamFwd CamUp CamSway TrembleCm')
        + ks('2-Perillas', 'LookFresnel LookEdge LookRimSat LookBright HaloSat HaloGlow HaloOpacity')
        + ks('2-Perillas', 'EssRate EssLife EssSize EssPush EssNoise EssRadius EssAlpha EssFrom EssLoop')
        + [v('bMuteFeel', B, '2-Perillas', True)]
        + ks('3-Sonido', 'SndOut SndFill SndSet SndBack SndFinal SndBurst SndRelease SndBorn SndHud FinalVoice', SND)
        + [v('AutoTest', I, '4-Prueba', True), v('TestTP', ACT, '4-Prueba', True), v('TestCols', LCL, '4-Prueba', True, True)]
        + ks('4-Prueba', 'TestStart TestGap')
        + [v('Mode', I, 'Z-Estado'), v('bBusy', B, 'Z-Estado'), v('K', I, 'Z-Estado'), v('BlinkK', I, 'Z-Estado'),
           v('TestStep', I, 'Z-Estado'), v('Col', LCL, 'Z-Estado'), v('TP', ACT, 'Z-Estado'), v('Tgt', ACT, 'Z-Estado'),
           v('P0', XF, 'Z-Estado'), v('HudRest', XF, 'Z-Estado'), v('HudSoulRest', VEC, 'Z-Estado'), v('Hud', HUD, 'Z-Estado'),
           v('CavOn', F, 'Z-Estado', False, True), v('bAway', B, 'Z-Estado'), v('bHudLook', B, 'Z-Estado'),
           v('CoreC', LCL, 'Z-Estado'), v('EdgeC', LCL, 'Z-Estado'), v('GradA', LCL, 'Z-Estado'), v('GradB', LCL, 'Z-Estado'),
           v('bLookSet', B, 'Z-Estado'), v('bP0Set', B, 'Z-Estado'), v('Vel', VEC, 'Z-Estado'), v('CamXf', XF, 'Z-Estado')]
        + ks('Z-Estado', 'OT Fill BlinkT Spin SpinV RingS HudRatio PopT PopK LastDt Clock TestT CurS CurB B0 Haptic HapticLast HaloAmt EssOn TrailOn', F, False))

FUNCS = [('SoulBoot', []),
         ('Born', [('Chosen', ACT, True)]), ('SoulLook', [('Chosen', ACT, True)]), ('Blink', [('Cav', I, True)]), ('GoHud', []),
         ('Charge', [('Stage', I, True), ('Target', ACT, True), ('Color', LCL, True)]), ('FinalCharge', [('Target', ACT, True)]),
         ('Depart', []), ('Follow', [('Target', ACT, True)]), ('RestAt', [('Target', ACT, True)]), ('ToConst', [('Target', ACT, True)]),
         ('KeepTo', [('Camera', ACT, True)]),
         ('SoulStep', [('Dt', F, True)]), ('RingStep', []), ('FxStep', [('Dt', F, True)]), ('SoulPush', []),
         ('HudXf', [('ReturnValue', XF, False)]), ('BigXf', [('Target', ACT, True), ('ReturnValue', XF, False)]),
         ('HudOut', []), ('HudIn', []),
         ('Place', [('Loc', VEC, True), ('Rot', ROT, True), ('S', F, True), ('Bd', F, True)]),
         ('Fly', [('A', XF, True), ('Bx', XF, True), ('U', F, True), ('BA', F, True), ('BB', F, True)]),
         ('Crossed', [('At', F, True), ('ReturnValue', B, False)]), ('EaseT', [('A', F, True), ('Dur', F, True), ('ReturnValue', F, False)]),
         ('Snd', [('Sound', SND, True)]),
         ('ChargeStep', []), ('BackStep', [('T', F, True), ('T3', F, True), ('T4', F, True), ('T5', F, True), ('T6', F, True), ('Bp', XF, True), ('Hp', XF, True)]),
         ('FinalStep', [('T', F, True), ('T3', F, True), ('F4', F, True), ('F5', F, True), ('F6', F, True), ('F7', F, True), ('Bp', XF, True)]), ('MoveStep', [('Dt', F, True)]), ('TestTick', [('Dt', F, True)])]


def c(name, mesh, mats, loc=(0, 0, 0), rot=Z, scale=(1, 1, 1), hidden=False, sort=None, typ=SMC):
    return dict(name=name, type=typ, mesh=mesh, mats=mats, loc=loc, rot=rot, scale=scale, hidden=hidden, sort=sort)


COMPS = [c('BodyN', SPH, ['/Game/SoulCharger/Shared/HUD/Materials/MI_ChargeSoul_SC.MI_ChargeSoul_SC'], scale=(0.15, 0.15, 0.15)),
         c('BodyH', SPH, ['/Game/SoulCharger/Shared/HUD/Materials/MI_HUDRingSoul_SC.MI_HUDRingSoul_SC'], scale=(0.15, 0.15, 0.15), hidden=True),
         c('RingN', RING, ['/Game/SoulCharger/Shared/ChargeRing/MI_ChargeRing_Frame_SC.MI_ChargeRing_Frame_SC',
                           '/Game/SoulCharger/Shared/ChargeRing/MI_ChargeRing_Light_SC.MI_ChargeRing_Light_SC']),
         c('RingH', RING, ['/Game/SoulCharger/Shared/HUD/Materials/MI_ChargeRing_FrameHUD_SC.MI_ChargeRing_FrameHUD_SC',
                           '/Game/SoulCharger/Shared/HUD/Materials/MI_ChargeRing_LightHUD_SC.MI_ChargeRing_LightHUD_SC'], hidden=True),
         c('Halo', PLANE, ['/Game/SoulCharger/Shared/HUD/Materials/M_ChargeHaloTint_SC.M_ChargeHaloTint_SC'], loc=(-15, 0, 0), rot=P90, scale=(1.1, 1.1, 1.1)),
         c('PopCore', PLANE, ['/Game/SoulCharger/Shared/HUD/Materials/M_ChargeHalo_SC.M_ChargeHalo_SC'], loc=(1, 0, 0), rot=P90, sort=210),
         c('PopWave', PLANE, ['/Game/SoulCharger/Shared/HUD/Materials/M_ChargeHalo_SC.M_ChargeHalo_SC'], loc=(1.2, 0, 0), rot=P90, sort=211),
         c('Essence', NS, None, typ=NC), c('Trail', NS, None, typ=NC)]

S6 = lambda n: '/Game/SoulCharger/ObraV6/Audio/VO/%s.%s' % (n, n)
BA = lambda n: '/SC_Base/Audio/%s.%s' % (n, n)
STAGECOLS = [(0.1095, 0.2122, 0.7454), (0.7454, 0.0931, 0.147), (0.3231, 0.1559, 0.7913), (0.807, 0.3515, 0.0762), (0.0782, 0.5395, 0.2747)]
CDO = {'Partitura': '/Game/SoulCharger/ObraV6/Partitura/DA_Partitura_V6.DA_Partitura_V6',
       'BigScale': 1.0, 'Speed': 1.0, 'ArcCm': 8.0, 'BodyBig': 0.15, 'RestS': 1.07, 'FollowK': 60.0, 'FollowMin': 30.0,
       'CamFwd': 600.0, 'CamUp': 60.0, 'CamSway': 40.0, 'TrembleCm': 0.3,
       'LookFresnel': 0.0, 'LookEdge': 0.0, 'LookRimSat': 0.0, 'LookBright': 0.0, 'HaloSat': 0.0, 'HaloGlow': 0.0, 'HaloOpacity': 0.0,
       'EssRate': 160.0, 'EssLife': 0.7, 'EssSize': 0.6, 'EssPush': 40.0, 'EssNoise': 8.0, 'EssRadius': 3.0, 'EssAlpha': 0.9,
       'EssFrom': 250.0, 'EssLoop': 0.8,
       'SndOut': BA('SBubbleHoverOut'), 'SndFill': BA('Charge1'), 'SndSet': BA('ProtoSelect'), 'SndBack': BA('SBubbleHoverOn'),
       'SndFinal': BA('Charge1'), 'SndBurst': BA('ProtoSelect'), 'SndRelease': BA('SBubbleHoverOut'), 'SndBorn': BA('ProtoSelect'),
       'SndHud': BA('SBubbleHoverOn'), 'FinalVoice': S6('V6_61'),
       'AutoTest': 0, 'TestStart': 7.0, 'TestGap': 2.0,
       'TestCols': [{'r': r, 'g': g, 'b': b, 'a': 1.0} for r, g, b in STAGECOLS],
       'BlinkT': -1.0, 'PopT': -1.0, 'RingS': 1.0, 'CurS': 1.0, 'CurB': 0.15}

if __name__ == '__main__':
    spec = {'bps': [dict(name='BP_SoulV6_SC', path='/Game/SoulCharger/ObraV6/Blueprints/BP_SoulV6_SC', create=True,
                         vars=VARS, funcs=FUNCS, comps=COMPS, cdo=CDO)]}
    json.dump(spec, open(os.path.join(HERE, 'soul_spec.json'), 'w', encoding='utf-8'), indent=1)
    print(len(VARS), 'vars', len(FUNCS), 'funcs', len(COMPS), 'comps')
