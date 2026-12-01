import json, os
# build_aw.py (2026-11-16) - variables y funciones de BP_AttractWorld_SC: el director de las TRES versiones de Attracting
# (revision con Fable, 11-16). Mode 0 Cordillera (Test_Attract_Ridge, arpa) · 1 El sol (Test_Attract_Sun, hang sostenido) ·
# 2 La espiral (Test_Attract_Spiral, hang golpeado). Escribe aw_spec.json para el constructor generico (bp_builder.py).
os.chdir(os.path.dirname(os.path.abspath(__file__)))
F = 'float'
LC = 'LinearColor'
V = 'Vector'
SND = 'obj:/Script/Engine.SoundBase'
SM = 'obj:/Script/Engine.StaticMesh'
MI = 'obj:/Script/Engine.MaterialInterface'
SMC = 'obj:/Script/Engine.StaticMeshComponent'
HARP = 'obj:/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_Harp_SC.BP_Harp_SC_C'
def k(cat, names, t=F):
    return [(n, t, cat, True, False) for n in names.split()]
def z(names, t, arr):
    return [(n, t, 'Z-Estado', False, arr) for n in names.split()]
VARS = ([('Mode', 'int', '1-Modo', True, False)] + k('1-Modo', 'StageTime StartDelay EndHold FillFrac FloorCharge')
        + [('Voices', 'int', '2-Notas', True, False), ('SymStep', 'int', '2-Notas', True, False), ('bDebugNotes', 'bool', '2-Notas', True, False)]
        + k('2-Notas', 'Gain HoldGain FlashDecay SpringW Sympathy Drift DebugEvery DebugSpeed')
        + [('EchoLives', 'int', '3-Eco', True, False), ('MaxEvents', 'int', '3-Eco', True, False)]
        + k('3-Eco', 'LoopLen Quant EchoSpeed EchoFlash')
        + [('DroneA', SND, '4-Bordon', True, False), ('DroneB', SND, '4-Bordon', True, False), ('DroneC', SND, '4-Bordon', True, False)]
        + k('4-Bordon', 'DroneVol')
        + [('RidgeMat', MI, '5-Cordillera', True, False), ('RidgeMesh', SM, '5-Cordillera', True, False), ('bFlipAz', 'bool', '5-Cordillera', True, False)]
        + k('5-Cordillera', 'PeakDeg PeakW AzSpan AzGain')
        + k('5-Cordillera', 'LayerR0 LayerRpk LayerR1 LayerH LayerFog LayerShift', V)
        + [('SunMat', MI, '6-Sol', True, False), ('SunMesh', SM, '6-Sol', True, False)]
        + k('6-Sol', 'SunScale SunMinDeg SunMaxDeg SunElev')
        + [('PearlMat', MI, '7-Espiral', True, False), ('PearlMesh', SM, '7-Espiral', True, False), ('AxisMesh', SM, '7-Espiral', True, False)]
        + k('7-Espiral', 'SpiralOff', V) + k('7-Espiral', 'PearlCol PearlColB PearlRim PearlGlow', LC)
        + k('7-Espiral', 'SpiralR RisePerLoop PearlSize SpiralZ0')
        + [('AirMat', MI, '9-Aire', True, False), ('AirGroundMesh', SM, '9-Aire', True, False), ('AirSkyMesh', SM, '9-Aire', True, False),
           ('VoiceAz', F, '9-Aire', True, True), ('AstroMat', MI, '9-Aire', True, False), ('AstroMesh', SM, '9-Aire', True, False), ('CocoonMat', MI, '9-Aire', True, False)]
        + k('9-Aire', 'CocoonScale AirSkyScale AstroSpread AstroR0 AstroRGain AstroRKick AstroLobe AstroDrift')
        + k('9-Aire', 'AstroOff', V)
        + k('A-Trama', 'RailOut RailBack EchoLead RevTau')
        + [('DustMesh', SM, 'B-Polvo', True, False), ('DustMatNear', MI, 'B-Polvo', True, False), ('DustMatMid', MI, 'B-Polvo', True, False), ('DustMatComet', MI, 'B-Polvo', True, False), ('DustMatFar', MI, 'B-Polvo', True, False), ('bDismantle', 'bool', 'C-Cierre', True, False)]
        + k('C-Cierre', 'PadStagger PadFlyTime BodyFrom BodySinkTime RailFarCm TorFrom TorTo TorSpeedA TorSpeedB TorGlow CodaFrom CodaTo TorPlay SpinPlay')
        + [('MsaaStage', 'int', 'C-Cierre', True, False)]
        + [('ValleyGround', SMC, 'D-Valle', True, False), ('ValleySky', SMC, 'D-Valle', True, False)] + k('D-Valle', 'WellGlowK WellFlashK WellBreathK DbgCut HangDrop')
        + [('Harp', HARP, '8-Mundo', True, False), ('Voice', HARP, '8-Mundo', True, False), ('EyePos', V, '8-Mundo', True, False)]
        + z('Seen Charge Shown ShownV Flash', F, True)
        + z('EvV EvLives', 'int', True) + z('EvPh EvBorn EvVel EvLast', F, True) + z('EvComp RidgeComps', SMC, True)
        + z('LastT', F, True) + z('AirComps', SMC, True)
        + z('LastU PulA PulB Rv PadGo', F, True) + z('PadRest', V, True) + z('LoopP2 TorAmt TorA TorB SpinEnd', F, False) + z('BodyRest', V, False)
        + z('Drones', 'obj:/Script/Engine.AudioComponent', True)
        + z('Clock PhaseT LoopP Progress NextDebug Az0 Az1 CodaT Tmp Coda', F, False)
        + z('Phase EvNext EvCount', 'int', False) + z('SunComp AxisComp AstroComp', SMC, False) + z('bStageDone', 'bool', False))
FUNCS = [('AwBoot', []), ('AwBootComps', []), ('AwStep', [('Dt', F, True)]), ('AwSense', []), ('AwNote', [('I', 'int', True), ('Vel', F, True)]),
         ('AwEcho', [('Dt', F, True)]), ('AwHit', [('E', 'int', True)]), ('AwShow', [('Dt', F, True)]),
         ('AwVal', [('I', 'int', True), ('ReturnValue', F, False)]), ('AwFl', [('I', 'int', True), ('ReturnValue', F, False)]),
         ('AwPush', [('C', SMC, True)]), ('AwRidge', []), ('AwSun', []), ('AwSpiral', []), ('AwDrone', []), ('AwDebug', []),
         ('AwSS', [('A', F, True), ('B', F, True), ('X', F, True), ('ReturnValue', F, False)]), ('AwPhase', []),
         ('AwBootAir', []), ('AwAir', []), ('AwAge', [('I', 'int', True), ('ReturnValue', F, False)]), ('AwAstro', []),
         ('AwAirComp', [('M', SM, True), ('Part', F, True), ('ReturnValue', SMC, False)]),
         ('AwBall', [('I', 'int', True), ('ReturnValue', 'LinearColor', False)]),
         ('AwV2', [('Dt', F, True)]), ('AwRailScan', []), ('AwRailLaunch', [('V', 'int', True)]), ('AwReveal', [('Dt', F, True)]),
         ('AwEta', [('V', 'int', True), ('Slot', 'int', True), ('ReturnValue', F, False)]),
         ('AwAgeU', [('I', 'int', True), ('ReturnValue', F, False)]), ('AwRvI', [('I', 'int', True), ('ReturnValue', F, False)]),
         ('AwTramaPush', []), ('AwCodaBegin', []), ('AwCodaStep', [('Dt', F, True)]), ('AwPadFly', [('J', 'int', True), ('Tc', F, True)]), ('AwCodaHang', []), ('AwDismantle', [('Tc', F, True)]), ('AwWellAmp', [('I', 'int', True), ('ReturnValue', F, False)]), ('AwWellPush', [])]
if __name__ == '__main__':
    json.dump({'bp': '/Game/SoulCharger/Mechanics/Harp/Blueprints/BP_AttractWorld_SC', 'vars': VARS, 'funcs': FUNCS},
              open('aw_spec.json', 'w', encoding='utf-8'))
    print(len(VARS), 'vars', len(FUNCS), 'funcs')
