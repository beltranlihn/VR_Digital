import json
# build_mind.py (2026-11-16) - crea BP_MindDirector_SC: el director de las TRES versiones de Mind (pedido de Beltran 11-16,
# tras la revision con Fable): Mode 0 La corriente (Test_Mind_Drift) · 1 Aguas quietas (Test_Mind_Still) · 2 La linterna
# (Test_Mind_Lantern). Variables con categoria, instance-editable, funciones y sus parametros. Copia de Feed/build_feed.py.
# Idempotente (salta lo que ya existe). Nunca levanta. Sin `result = run()`. Los grafos van aparte (write_graph_dsl directo).
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
FOLDER = '/Game/SoulCharger/Mechanics/Mind/Blueprints'
NAME = 'BP_MindDirector_SC'
BPR = FOLDER + '/' + NAME + '.' + NAME
BPo = {'refPath': BPR}
CELL = '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_LovingCell_SC.BP_LovingCell_SC_C'
FLUID = '/Game/SoulCharger/Mechanics/Mind/Blueprints/BP_FluidMedium_SC.BP_FluidMedium_SC_C'
F = 'float'
LC = 'LinearColor'
MI = 'obj:/Script/Engine.MaterialInterface'
SM = 'obj:/Script/Engine.StaticMesh'
SND = 'obj:/Script/Engine.SoundBase'
SMC = 'obj:/Script/Engine.StaticMeshComponent'
def k(cat, names, t=F):
    return [(n, t, cat, True, False) for n in names.split()]
def z(names, t, arr):
    return [(n, t, 'Z-Estado', False, arr) for n in names.split()]
VARS = ([('Mode', 'int', '1-Modo', True, False)]
        + k('1-Modo', 'StageTime StartDelay RevealTime EndHold FillMotes FloorCharge')
        + [('MoteCount', 'int', '2-Amebitas', True, False), ('MoteMesh', SM, '2-Amebitas', True, False),
           ('MoteMat', MI, '2-Amebitas', True, False)]
        + k('2-Amebitas', 'BodyA BodyB RimCol GlowCol', LC)
        + k('2-Amebitas', 'MoteSize MoteSizeVar MoteWob AppearTime LitBase LitSpeed MoteDark ShrinkBy')
        + k('3-Mirada', 'GazeDeg GazeOut DeliverTime') + [('Packets', 'int', '3-Mirada', True, False)]
        + k('4-Corriente', 'TravelSpeed SpawnDist SpawnGap LaneWide PassMin LaneLo LaneHi Swim SwayAmp')
        + [('EyePos', 'Vector', '4-Corriente', True, False)]
        + k('5-Quietud', 'StillRadius StillYaw CalmNeed ApproachTime ScatterTime JoltCm MergeTime MergeGap')
        + k('6-Linterna', 'LanternDeg LanternYaw LitHold DripGap LanternDark')
        + k('7-Carga', 'SpringW PulseKick PulseDecay MainScaleLo MainScaleHi PulseScale PulseLight WarmMix SleepMix SleepDim '
                       'AwakeLife AwakeCurl LifeSteps StateCalm AgitActive AgitCalm PulseAgit DriftAmp DriftHz WanderRot')
        + k('7-Carga', 'WarmCol SleepTint', LC)
        + [('PacketSystem', 'obj:/Script/Niagara.NiagaraSystem', '8-Particulas', True, False),
           ('PacketPool', 'int', '8-Particulas', True, False)]
        + k('8-Particulas', 'FlyTime FlyArc FlyRate FlyLife FlySize FlyPush FlyNoise FlyRadius FlyAlpha')
        + [('BeadSound', SND, '9-Sonido', True, False), ('NoteSound', SND, '9-Sonido', True, False),
           ('FinaleSound', SND, '9-Sonido', True, False),
           ('HapticEffect', 'obj:/Script/Engine.HapticFeedbackEffect_Base', '9-Sonido', True, False),
           ('Notes', F, '9-Sonido', True, True)]
        + k('9-Sonido', 'BeadVol NoteVol SfxVol HapticScale')
        + [('bWords', 'bool', 'A-Palabras', True, False), ('WordMats', MI, 'A-Palabras', True, True),
           ('WordMesh', SM, 'A-Palabras', True, False), ('WordOffset', 'Vector', 'A-Palabras', True, False)]
        + k('A-Palabras', 'WordScale WordIn WordHold WordOut')
        + k('B-Calma', 'CalmLoDeg CalmHiDeg HandLo HandHi CalmSmooth EEGIn EEGWeight')
        + [('Main', 'obj:' + CELL, 'C-Mundo', True, False), ('Fluid', 'obj:' + FLUID, 'C-Mundo', True, False),
           ('bDebugAuto', 'bool', 'D-Prueba', True, False)]
        + z('MPos MVel MHome', 'Vector', True) + z('MState MLaunched', 'int', True)
        + z('MEnergy MBorn MEndAt MLit MSize MSeed MApproach MNoteAt MNextDrip', F, True)
        + z('MComp', SMC, True) + z('PComp', 'obj:/Script/Niagara.NiagaraComponent', True)
        + z('PState', 'int', True) + z('PFrom', 'Vector', True) + z('PAt', F, True) + z('OrigCol', LC, True)
        + z('MainHome MainSc WF WP EyeL EyeF EyeFP', 'Vector', False) + z('MainRot', 'Rotator', False)
        + z('BaseLife', LC, False)
        + z('BasePulse Charge ChargeV ChargeT Pulse LightP Clock PhaseT MainRevealAt GBestDot Calm NextSpawn WordAt GlowBase '
            'LitSum Jolt HandV', F, False)
        + z('Phase Target GBest Spawned SpawnSlot WordI StillNext StillLeft', 'int', False)
        + z('WordComp', SMC, False) + z('bStageDone', 'bool', False)
        # 2026-11-20, La corriente: palabras por amebita, punto de mira, palabras fijas, recibir, vibracion continua
        + k('E-Corriente', 'SelDist ReticleDist ReticleSize MoteWordScale MoteWordUp CollScale CollDown CollColW CollRowH '
                           'RecvRise RecvFall RecvScale RecvNoise RecvLight HapAmp HapFreq LightTol')
        + [('CollPerRow', 'int', 'E-Corriente', True, False), ('bShowReticle', 'bool', 'E-Corriente', True, False)]
        + z('MWComp CollComp', SMC, True) + z('MWord CollW', 'int', True) + z('MWTaken MWVis CollAt', F, True)
        + z('CollPos', 'Vector', True) + z('Reticle', SMC, False)
        + z('Recv PulseS HapLast HapNext RetLit LastDt', F, False) + z('InFlight WordNext PickW', 'int', False)
        # 2026-11-20 b: crecimiento por particula de la amebita en curso
        + k('E-Corriente', 'RecvHold') + z('MArrived PSrc', 'int', True) + z('RecvI', 'int', False) + z('LastArr', F, False))
FUNCS = [
    ('MdBoot', []), ('MdBootMain', []), ('MdStep', [('Dt', F, True)]), ('MdEye', [('Dt', F, True)]), ('MdGaze', []),
    ('MdSpawn', [('I', 'int', True), ('First', 'bool', True)]), ('MdDrift', [('Dt', F, True)]),
    ('MdStill', [('Dt', F, True)]), ('MdLantern', [('Dt', F, True)]),
    ('MdDeliver', [('I', 'int', True), ('Dt', F, True), ('Rate', F, True)]), ('MdDone', [('I', 'int', True)]),
    ('MdMote', [('I', 'int', True)]), ('MdLaunch', [('I', 'int', True)]), ('MdPackets', [('Dt', F, True)]),
    ('MdMain', [('Dt', F, True)]), ('MdLook', [('L', F, True)]),
    ('MdMix', [('C', LC, True), ('L', F, True), ('ReturnValue', LC, False)]),
    ('MdSS', [('A', F, True), ('B', F, True), ('X', F, True), ('ReturnValue', F, False)]),
    ('MdWord', []), ('MdSound', [('Snd', SND, True), ('Vol', F, True), ('Pitch', F, True)]),
    ('MdPick', [('ReturnValue', 'int', False)]), ('MdTake', [('I', 'int', True)]),
    ('MdMoteWord', [('I', 'int', True), ('P', 'Vector', True), ('Sz', F, True)]), ('MdCollect', [('Dt', F, True)]),
    ('MdHaptic', [('A', F, True)]), ('MdPulseHaptic', []), ('MdHands', []),
]
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:180])
        return False, None


def run():
    try:
        out = {}
        ok, ex = T(AS + 'exists', {'path': FOLDER + '/' + NAME})
        if not ex:
            ok, r = T(BT + 'create', {'folder_path': FOLDER, 'asset_name': NAME, 'asset_type': {'refPath': '/Script/Engine.Actor'}})
            out['creado'] = ok
        ok, have = T(BT + 'list_variables', {'blueprint': BPo})
        have = set([(h['name'] if isinstance(h, dict) else str(h)) for h in (have or [])])
        added = 0
        for n, t, cat, ed, arr in VARS:
            if n not in have:
                args = {'blueprint': BPo, 'name': n}
                if arr:
                    args['container_type'] = 'Array'
                if t.startswith('obj:'):
                    args['object_class'] = {'refPath': t[4:]}
                    ok, _ = T(BT + 'add_object_variable', args)
                else:
                    args['type_name'] = t
                    ok, _ = T(BT + 'add_variable', args)
                added += 1 if ok else 0
            T(BT + 'set_variable_category', {'blueprint': BPo, 'variable_name': n, 'category': cat})
            if ed:
                T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': n, 'instance_editable': True})
        out['vars_nuevas'] = added
        out['vars_total'] = len(VARS)
        ok, gr = T(BT + 'list_graphs', {'blueprint': BPo})
        gnames = set([(g['refPath'] if isinstance(g, dict) else str(g)).split(':')[-1] for g in (gr or [])])
        fadded = 0
        for fn, params in FUNCS:
            if fn in gnames:
                continue
            ok, _ = T(BT + 'add_function_graph', {'blueprint': BPo, 'graph_name': fn})
            if not ok:
                continue
            fadded += 1
            g = {'refPath': BPR + ':' + fn}
            for pn, pt, inp in params:
                if pt.startswith('obj:'):
                    T(BT + 'add_object_function_param', {'graph': g, 'param_name': pn, 'object_class': {'refPath': pt[4:]}, 'input_param': inp})
                elif pt == 'LinearColor':
                    T(BT + 'add_struct_function_param', {'graph': g, 'param_name': pn, 'struct_type': {'refPath': '/Script/CoreUObject.LinearColor'}, 'input_param': inp})
                else:
                    T(BT + 'add_function_param', {'graph': g, 'param_name': pn, 'param_type': pt, 'input_param': inp})
        out['funcs_nuevas'] = fadded
        ok, c = T(BT + 'compile_blueprint', {'blueprint': BPo})
        out['compile'] = c
        out['log'] = LOG[:25]
        return out
    except BaseException as e:
        return {'err': 'run :: ' + str(e)[:300], 'log': LOG[:25]}
