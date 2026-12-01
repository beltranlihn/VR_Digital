# gen2.py (CORRECCIONES-1, agente B, 2026-11-21, sin Unreal) - items 3 Heart, 4 Hall, 5 Dibujo, 8 Loving, 7 Attracting, 2 Audio.
#   python gen2.py  ->  spec_corr1b_build.json (formato de t14/build_obrav6.py) + dsl_corr1b.json + dsl/<BP>/<Fn>.dsl (expandidos)
#                       + verificar_corr1b.json (todos los ids que no aparecen en fuentes que compilaron, con su alternativa)
# Fuentes: dsl/<BP>.dsl (secciones ";;@ Nombre"), escritas a partir de los borradores de Fable (corr1/heart, hall, dibujo, loving,
# attracting, audio) con las decisiones de la tanda. Macros como b3_etapas.py: (G X) getter de la variable X de ESTE BP con su
# categoria, (S X v) setter, (AR X i) elemento i del arreglo X. Las variables bool pierden la b (bForced -> (G Forced)).
# Los ids se validan contra catalogo.py (out/*types*.json + fuentes que compilaron + skill). Nada de esto toca Unreal.
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CORR1 = os.path.dirname(HERE)
SRC = os.path.dirname(CORR1)
sys.path.insert(0, HERE)
import catalogo

V6B = '/Game/SoulCharger/ObraV6/Blueprints/'
SND = 'obj:/Script/Engine.SoundBase'
AC = 'obj:/Script/Engine.AudioComponent'
ACT = 'obj:/Script/Engine.Actor'
SFX = lambda n: {'refPath': '/Game/SoulCharger/ObraV6/Audio/SFX/%s.%s' % (n, n)}
AMB_NAMES = ['Ambient_Clip_1_-_Intro', 'Ambient_Clip_2_-_Start', 'Ambient_Clip_3_-_Hall', 'Ambient_Clip_4_-_Breath', 'Ambient_Clip_5_-_Heart',
             'Ambient_Clip_6_-_Mind', 'Ambient_Clip_7_-_Surrounding', 'Ambient_Clip_8_-_Salida', 'Ambient_Clip_9_-_Credits']
AMB_FALLBACK = [{'refPath': '/Game/SoulCharger/Core/Audio/AmbientClips/%s.%s' % (n, n)} for n in AMB_NAMES]
F, I, B, S, V = 'float', 'int', 'bool', 'string', 'Vector'


def v(n, t, cat, ed=False, arr=False):
    return [n, t, cat, ed, arr]


# ------------------------------------------------------------------------------------------------ lo que AGREGA esta tanda
NEW = {
 'BP_StageRecognizing_V6_SC': dict(item=3, path=V6B + 'BP_StageRecognizing_V6_SC',
   vars=[v('ZoneT', F, 'Z-Estado'), v('NoZoneT', F, 'Z-Estado'), v('bForced', B, 'Z-Estado'), v('GatePh', I, 'Z-Estado'),
         v('ZoneHold', F, 'A-Autor', True), v('HeartForceAt', F, 'A-Autor', True), v('bYes', B, 'A-Autor', True)],
   funcs=[['SReGate', []], ['SReGatePh', []], ['SReGateStep', [['Dt', F, True]]], ['SReUnforce', []], ['SReUnforceHM', []]],
   # HeartForceAt 14 (el borrador decia 18): con Instr_Tope[1] 20 s el peor caso (respaldo del guion + zona sostenida) cierra a
   # 14 + 0,35 + 1,5 = 15,9 s, antes del tope. El respaldo propio del manager (BackupAfter 12, instancia) llega antes.
   cdo=dict(GatePh=-1, ZoneHold=1.5, HeartForceAt=14.0, bYes=True)),
 'BP_SoulV6_SC': dict(item=4, path=V6B + 'BP_SoulV6_SC',
   vars=[v('HallRingFit', F, '2-Perillas', True), v('BornSz', F, 'Z-Estado')],
   funcs=[['BornObraSize', [['Chosen', ACT, True]]], ['BornObra', [['Chosen', ACT, True]]]],
   cdo=dict(HallRingFit=1.0)),
 'BP_StageHall_V6_SC': dict(item=4, path=V6B + 'BP_StageHall_V6_SC',
   vars=[v('bRingDone', B, 'Z-Estado'), v('bRingNear', B, 'Z-Estado'), v('RingFrom', I, 'A-Autor', True), v('RingForce', I, 'A-Autor', True),
         v('RingUntil', I, 'A-Autor', True), v('RingNearCm', F, 'A-Autor', True)],
   funcs=[['SHaRing', []], ['SHaRingNear', []], ['SHaRingFire', []], ['SHaRingGo', []]],
   cdo=dict(RingFrom=15, RingForce=17, RingUntil=24, RingNearCm=5.0)),
 'BP_InstrPanel_V6_SC': dict(item=5, path=V6B + 'BP_InstrPanel_V6_SC',
   vars=[v('bDemo7Done', B, 'Default')],
   funcs=[['Demo7Tick', []], ['Demo7Out', []], ['Demo7OutPed', []], ['Demo7Play', []]],
   cdo={}),
 'BP_StageSurrounding_V6_SC': dict(item=5, path=V6B + 'BP_StageSurrounding_V6_SC',
   vars=[v('LabN', I, 'Z-Estado'), v('bYes', B, 'A-Autor', True), v('LabGap', F, 'A-Autor', True)],
   funcs=[['SSuPanelUpC1', []], ['SSuSlots', []], ['SSuTutC1', []], ['SSuLab', []], ['SSuLine', [['Key', S, True]]], ['SSuDemo', []]],
   cdo=dict(bYes=True, LabGap=0.8)),
 'BP_LovingFocus_V6_SC': dict(item=8, path=V6B + 'BP_LovingFocus_V6_SC',
   vars=[v('FocusFloor', F, 'F-Foco', True), v('FocusScale', F, 'F-Foco', True), v('FocusTol', F, 'F-Foco', True), v('DotNear', F, 'F-Foco', True),
         v('LightF', F, 'Z-Foco'), v('DotFix', V, 'Z-Foco'), v('bDotSet', B, 'Z-Foco')],
   funcs=[['LfFocusFx', []], ['LfDotC1', []], ['LfDotC1Show', []]],
   cdo=dict(FocusFloor=0.15, FocusScale=0.08, FocusTol=0.01, DotNear=60.0, LightF=-1.0,
            # valores.loving de spec_corr1b.json (CDO Y instancia): 8a, 8b, 8d
            bWords=False, FocusLight=0.9, LightTol=9999.0, NoiseStir=2.5, AgitActive=1.4, AgitCalm=0.15, SleepDim=0.35, FocusRise=3.0,
            FocusFallMul=2.5, GazeDeg=13.0, GazeOut=18.0, StirVol=0.8, HapFocus=0.25, MergeGap=110.0, MergeTime=3.0, ShrinkBy=0.85)),
 'BP_StageAttracting_V6_SC': dict(item=7, path=V6B + 'BP_StageAttracting_V6_SC',
   vars=[v('HomeFrom', V, 'Z-Estado'), v('bHomeOn', B, 'Z-Estado'), v('bMelodyIn', B, 'Z-Estado'), v('MelodyAt', F, 'Z-Estado'),
         v('Clock0', F, 'Z-Estado'), v('MelHits', I, 'Z-Estado'), v('bHangGone', B, 'Z-Estado'), v('HangGoneAt', F, 'Z-Estado'),
         v('bRiseSnd', B, 'Z-Estado'), v('LeaveAC', AC, 'Z-Estado'),
         v('AttrHangSaleA', F, 'C-Partitura'), v('AttrHangSaleTope', F, 'C-Partitura'), v('AttrCodaCola', F, 'C-Partitura'),
         v('HomeBlend', F, 'A-Autor', True), v('HangLeaveLead', F, 'A-Autor', True), v('HangLeaveSpan', F, 'A-Autor', True),
         v('SfxHangRise', SND, 'A-Autor', True), v('SfxHangLeave', SND, 'A-Autor', True), v('SfxVol', F, 'A-Autor', True)],
   funcs=[['SAtCodaC1', [['Dt', F, True]]], ['SAtCodaStart', []], ['SAtLoadPC1', []], ['SAtMelodyCheck', []], ['SAtHome', []],
          ['SAtHomeTo', [['To', V, True], ['K', F, True]]], ['SAtLeaveStart', []], ['SAtLeaveVol', []], ['SAtCodaEnd', []],
          ['SAtRiseC1', [['Dt', F, True]]]],
   cdo=dict(HomeBlend=1.5, HangLeaveLead=0.6, HangLeaveSpan=5.4, SfxVol=0.6, SfxHangRise=SFX('SFX_V6_HangRise'), SfxHangLeave=SFX('SFX_V6_HangLeave'),
            AttrHangSaleA=0.5, AttrHangSaleTope=20.0, AttrCodaCola=2.5, MelodyAt=-1.0, HangGoneAt=-1.0)),
 'BP_PartituraV6_SC': dict(item=7, path='/Game/SoulCharger/ObraV6/Partitura/BP_PartituraV6_SC',
   vars=[v('Attr_HangSaleA', F, '9 Attracting', True), v('Attr_HangSaleTope', F, '9 Attracting', True), v('Attr_CodaCola', F, '9 Attracting', True)],
   funcs=[], cdo=dict(Attr_HangSaleA=0.5, Attr_HangSaleTope=20.0, Attr_CodaCola=2.5), nodsl=True),
 'BP_ObraV6_SC': dict(item=2, path=V6B + 'BP_ObraV6_SC',
   vars=[v('AmbClips', SND, 'A-Autor', True, True), v('AmbVol', F, 'A-Autor', True, True), v('AmbFadeIn', F, 'A-Autor', True), v('AmbFadeOut', F, 'A-Autor', True),
         v('SfxVeilClose', SND, 'A-Autor', True), v('SfxVeilOpen', SND, 'A-Autor', True), v('SfxTitleS', SND, 'A-Autor', True),
         v('SfxComet', SND, 'A-Autor', True), v('SfxArrive', SND, 'A-Autor', True), v('SfxCometVol', F, 'A-Autor', True), v('SfxCometOut', F, 'A-Autor', True),
         v('AmbCur', AC, 'Z-Estado'), v('AmbOld', AC, 'Z-Estado'), v('bAmbCurOn', B, 'Z-Estado'), v('AmbAge', F, 'Z-Estado'), v('AmbOldAge', F, 'Z-Estado'),
         v('AmbLen', F, 'Z-Estado'), v('AmbCurVol', F, 'Z-Estado'), v('AmbOldVol', F, 'Z-Estado'), v('AmbNow', I, 'Z-Estado'), v('AmbHallK', I, 'Z-Estado'),
         v('SfxFaseP', I, 'Z-Estado'), v('bSfxTitle', B, 'Z-Estado'), v('bSfxTrav', B, 'Z-Estado'), v('bSfxArr', B, 'Z-Estado'),
         v('CometAC', AC, 'Z-Estado'), v('CometAge', F, 'Z-Estado')],
   funcs=[['V6AmbHall', []], ['V6AmbPick', []], ['V6AmbTo', [['K', I, True]]], ['V6AmbHandOver', []], ['V6AmbKillOld', []], ['V6AmbStart', [['K', I, True]]],
          ['V6AmbTick', []], ['V6AmbVolCur', []], ['V6AmbVolOld', []], ['V6AcVol', [['AC', AC, True], ['V', F, True]]], ['V6SfxTick', []],
          ['V6SfxEdge', []], ['V6SfxComet', []], ['V6SfxFollow', []], ['V6SfxCometAt', []], ['V6SfxCometAt2', []]],
   cdo=dict(AmbNow=-1, SfxFaseP=-1, AmbFadeIn=3.0, AmbFadeOut=3.0, AmbClips='@AMBCLIPS', AmbVol=[0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.8, 0.6, 0.8],
            SfxVeilClose=SFX('SFX_V6_VeilClose'), SfxVeilOpen=SFX('SFX_V6_VeilOpen'), SfxTitleS=SFX('SFX_V6_Title'), SfxComet=SFX('SFX_V6_Comet'),
            SfxArrive=SFX('SFX_V6_Arrive'), SfxCometVol=0.4, SfxCometOut=1.0)),
}
CLASS2BP = {'BPStageRecognizingV6SC': 'BP_StageRecognizing_V6_SC', 'BPSoulV6SC': 'BP_SoulV6_SC', 'BPStageHallV6SC': 'BP_StageHall_V6_SC',
            'BPInstrPanelV6SC': 'BP_InstrPanel_V6_SC', 'BPStageSurroundingV6SC': 'BP_StageSurrounding_V6_SC', 'BPLovingFocusV6SC': 'BP_LovingFocus_V6_SC',
            'BPStageAttractingV6SC': 'BP_StageAttracting_V6_SC', 'BPPartituraV6SC': 'BP_PartituraV6_SC', 'BPObraV6SC': 'BP_ObraV6_SC'}
# variables de BP COMPARTIDOS que se leen/escriben desde otro BP (Class|<BP>|Get/Set<Var>): su existencia sale de las fuentes
SHARED_VARS = {
 'BPAttractWorldSC': ('tools/bp_fuentes/AttractWorlds/aw_spec.json + build_aw.py', ['AirComps', 'EyePos', 'HangDrop', 'LoopLen', 'EvLast', 'Clock', 'EvCount']),
}
DSL_KW = {'fn', 'event', 'bind', 'if', 'elif', 'else', 'for', 'while', 'switch', 'select', 'and', 'or', 'not', 'xor', 'neg', 'range', 'return',
          '+', '-', '*', '/', '%', '==', '!=', '<', '<=', '>', '>=', '.x', '.y', '.z', '.pitch', '.yaw', '.roll', '.location', '.rotation', '.scale'}
MULTI = ('Utilities|IsValid', 'Utilities|Casting|CastTo')
BAD = {'Audio|Components|Audio|FadeIn': 'duplicado (SynthComponent): gotchas 40/102/233/647',
       'Audio|Components|Audio|FadeOut': 'duplicado (SynthComponent): gotchas 40/102/233/647',
       'Audio|Components|Audio|SetVolumeMultiplier': 'cae en SynthComponent: usar Class|AudioComponent|SetVolumeMultiplier (informe B3)',
       'Audio|Components|Audio|AdjustVolume': 'duplicado: gotcha 423'}
# alternativa propuesta para cada id que no esta en el catalogo (lo que A prueba si find_node_types no lo da)
ALT = {
 'Class|BPAttractWorldSC|GetAirComps': 'Actor|GetComponentsByClass (G AW) "/Script/Engine.StaticMeshComponent" (el parametro inexistente se ignora en los demas materiales)',
 'Class|BPAttractWorldSC|GetEyePos': 'leer EyePos de la instancia en el job 27c y guardarla en una perilla del guion (AwEyePos, Vector)',
 'Class|BPAttractWorldSC|GetHangDrop': 'leer HangDrop (D-Valle) de la instancia en el job 27c a una perilla del guion (AwHangDrop)',
 'Class|BPAttractWorldSC|GetClock': 'SAtMelodyCheck por TIEMPO: la melodia llego cuando CodaT >= LoopLen + 0,5 (un ciclo del bucle del mundo), con LoopLen leida de la instancia (job 20) como perilla del guion',
 'Class|BPAttractWorldSC|GetEvLast': 'idem GetClock (SAtMelodyCheck por tiempo)',
 'Class|BPAttractWorldSC|GetLoopLen': 'leer LoopLen de la instancia en el job 27c a una perilla del guion',
 'Class|BPInstrPanelV6SC|SetSlotA': 'funcion SetSlots(A, B) en el panel con parametros LinearColor[] (add_struct_function_param + container Array) como pedia el borrador',
 'Class|BPInstrPanelV6SC|SetSlotB': 'idem SetSlotA',
 'Class|BPInstrPanelV6SC|Demo7Play': '(funcion nueva de esta tanda: existe despues de jobs/21)',
 'Class|BPInstrPanelV6SC|PanelLabel': 'mismo patron que PanelLine / PanelStepOk / SetLive del panel, que ya compilaron llamados desde los guiones; si no aparece, compilar BP_InstrPanel_V6_SC y reintentar (gotcha 415)',
 'Audio|SpawnSoundatLocation :VolumeMultiplier': 'el job 20 lee los pines con get_node_type_pins; si no hay VolumeMultiplier, quitar el :VolumeMultiplier y fijar el volumen con V6AcVol en el mismo cuadro',
 'Class|BPSoulV6SC|BornObra': '(funcion nueva de esta tanda: existe despues de jobs/21)',
 'Class|BPPartituraV6SC|GetAttrHangSaleA': '(variable nueva de la Partitura: existe despues de jobs/21; si no aparece en find_node_types, compilar BP_PartituraV6_SC y reintentar, gotcha 415)',
 'Class|BPPartituraV6SC|GetAttrHangSaleTope': 'idem GetAttrHangSaleA',
 'Class|BPPartituraV6SC|GetAttrCodaCola': 'idem GetAttrHangSaleA',
}


def load_catalog():
    """VARS[bp][nombre sin b] = categoria; FUNCS[bp][fn] = [params]; EXIST[bp] = funciones que ya existen (no se reescriben)."""
    VARS, FUNCS, EXIST = {}, {}, {}
    specs = ['t12/soul_spec.json', 't13/panel_spec.json', 't14/spec_obrav6.json', 'b1/spec_b1.json', 'b2/spec_b2.json', 'b3/spec_b3.json',
             'b3/spec_b3e.json', 'b3/spec_panel_b3.json', 'parches_b1/spec_parche_b1.json', 'corr1/spec_corr1.json']
    for s in specs:
        for b in json.load(open(os.path.join(SRC, s), encoding='utf-8'))['bps']:
            for n, t, c, ed, arr in b['vars']:
                VARS.setdefault(b['name'], {})[nob(n)] = c
            for f in b['funcs']:
                FUNCS.setdefault(b['name'], {})[f[0]] = [p[0] for p in f[1]]
                EXIST.setdefault(b['name'], set()).add(f[0])
    # variables heredadas de un duplicado o creadas por fuera de los specs: las que usan los grafos que compilaron
    for s in ['t12/soul_dsl.json', 't13/panel_dsl.json', 'b3/b3_dsl.json', 'b3/b3e_dsl.json', 'b3/panel_b3_dsl.json', 'corr1/dsl_corr1_dir.json',
              't14/obrav6_dsl.json', 'b1/b1_dsl.json', 'b2/b2_dsl.json']:
        d = json.load(open(os.path.join(SRC, s), encoding='utf-8'))
        for b in (d['bps'] if 'bps' in d else [d]):
            bn = b['bp'].split('.')[-1]
            for k, c in list(b['codes'].items()) + [('EventGraph', b.get('evg') or '')]:
                EXIST.setdefault(bn, set()).add(k)
                for m in re.finditer(r'Variables\|([\w\-]+)\|[GS]et(\w+)', c):
                    VARS.setdefault(bn, {}).setdefault(m.group(2), m.group(1))
    return VARS, FUNCS, EXIST


def nob(n):
    return n[1:] if (n.startswith('b') and n[1:2].isupper()) else n


def tok(s):
    out, i = [], 0
    while i < len(s):
        c = s[i]
        if c in '()':
            out.append(c); i += 1
        elif c.isspace():
            i += 1
        elif c == '"':
            j = s.index('"', i + 1); out.append(s[i:j + 1]); i = j + 1
        else:
            j = i
            while j < len(s) and not s[j].isspace() and s[j] not in '()"':
                j += 1
            if j < len(s) and s[j] == '(' and '|' in s[i:j]:
                k = s.index(')', j); out.append(s[i:k + 1]); i = k + 1; continue
            out.append(s[i:j]); i = j
    return out


def parse(ts):
    st = [[]]
    for t in ts:
        if t == '(':
            st.append([])
        elif t == ')':
            x = st.pop(); st[-1].append(x)
        else:
            st[-1].append(t)
    assert len(st) == 1, 'parentesis'
    return st[0]


def expand(code, bp, VARS):
    def var(n):
        if n not in VARS.get(bp, {}):
            raise SystemExit('variable desconocida %s en %s' % (n, bp))
        return '(Variables|%s|Get%s)' % (VARS[bp][n], n)

    def setter(m):
        n = m.group(1)
        if n not in VARS.get(bp, {}):
            raise SystemExit('variable desconocida %s en %s' % (n, bp))
        return '(Variables|%s|Set%s ' % (VARS[bp][n], n)
    code = re.sub(r'\(AR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|Get(acopy) ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(G ([A-Za-z0-9]+)\)', lambda m: var(m.group(1)), code)
    code = re.sub(r'\(S ([A-Za-z0-9]+) ', setter, code)
    assert not re.search(r'\((G|S|AR) ', code), bp
    return code


def sections(path):
    txt = open(path, encoding='utf-8').read()
    out, name, buf = {}, None, []
    for line in txt.splitlines():
        m = re.match(r';;@ (\w+)\s*$', line)
        if m:
            if name:
                out[name] = '\n'.join(buf).strip() + '\n'
            name, buf = m.group(1), []
        elif name:
            buf.append(line)
    if name:
        out[name] = '\n'.join(buf).strip() + '\n'
    return out


def strip(c):
    return '\n'.join(l for l in c.splitlines() if not l.strip().startswith(';;')) + '\n'


def check_lists(node, where, errs):
    """la regla del parser (dsl.md trampa 1 + SReInstr de B3): en una misma lista de statements, nada de bind despues de un if,
    y un IsValid / Cast solo como ULTIMO statement."""
    if not isinstance(node, list) or not node:
        return
    h = node[0]
    body = None
    if h == 'fn':
        body = node[3:]
    elif h in ('if', 'elif', 'else'):
        body = node[2:] if h != 'else' else node[1:]
    elif h == 'for':
        body = node[3:]
    elif isinstance(h, str) and h.startswith(':'):
        body = node[1:]
    if body is not None:
        stm = [x for x in body if isinstance(x, list) and x and not (isinstance(x[0], str) and x[0] in ('elif', 'else'))]
        seen_if = False
        for k, s in enumerate(stm):
            hh = s[0] if isinstance(s[0], str) else ''
            if hh == 'if':
                seen_if = True
            elif hh == 'bind' and seen_if:
                errs.append('%s: bind despues de un if en la misma lista (Unreachable)' % where)
            if hh.startswith(MULTI) and k != len(stm) - 1:
                errs.append('%s: %s no es el ultimo statement de su lista' % (where, hh))
    for x in node:
        check_lists(x, where, errs)


def walk(node, bp, fn, VARS, FUNCS, cat, rep):
    if not isinstance(node, list) or not node:
        return
    h = node[0]
    if isinstance(h, str) and '|' in h:
        kws = [x[1:] for x in node[1:] if isinstance(x, str) and x.startswith(':') and not x.startswith(':"')]
        where = '%s.%s' % (bp, fn)
        if h.startswith('Variables|'):
            _, c, gs = h.split('|', 2)
            n = gs[3:]
            if VARS.get(bp, {}).get(n) != c:
                rep['err'].append('%s: %s (la variable %s es %s)' % (where, h, n, VARS.get(bp, {}).get(n)))
        elif h.startswith('CallFunction|'):
            f = h.split('|', 1)[1]
            if f not in FUNCS.get(bp, {}):
                rep['err'].append('%s: %s no existe en %s' % (where, h, bp))
            else:
                bad = [k for k in kws if k not in FUNCS[bp][f]]
                if bad:
                    rep['err'].append('%s: %s sin los parametros %s (tiene %s)' % (where, h, bad, FUNCS[bp][f]))
        else:
            if h in BAD:
                rep['err'].append('%s: %s prohibido: %s' % (where, h, BAD[h]))
            st, real, src = catalogo.lookup(cat, h)
            if st == 'ok':
                rep['ok'].setdefault(h, src)
                seen = cat['pins'].get(h, set())
                for k in kws:
                    if k != 'self' and seen and k not in seen:
                        rep['pin'].setdefault('%s :%s' % (h, k), {'donde': [], 'pines_vistos': sorted(seen), 'alternativa': ALT.get('%s :%s' % (h, k), '')})['donde'].append(where)
            elif st == 'case':
                rep['case'].setdefault(h, real)
            else:
                cls = h.split('|')[1] if h.startswith('Class|') else None
                mem = h.split('|')[2] if cls else None
                kind = 'VERIFICAR'
                nota = ''
                if cls in CLASS2BP:
                    obp = CLASS2BP[cls]
                    newf = [f[0] for f in NEW.get(obp, {}).get('funcs', [])]
                    newv = [nob(x[0]).replace('_', '') for x in NEW.get(obp, {}).get('vars', [])]
                    if mem in newf or (mem[:3] in ('Get', 'Set') and mem[3:] in newv):
                        kind, nota = 'nuevo', 'creado por jobs/21 (o 28a); confirmarlo con find_node_types despues de compilar'
                    elif mem in FUNCS.get(obp, {}):
                        nota = 'la funcion %s existe en %s; es la primera llamada desde otra clase' % (mem, obp)
                    elif mem[:3] in ('Get', 'Set') and mem[3:] in VARS.get(obp, {}):
                        nota = 'la variable %s existe en %s; el getter/setter de otra clase no se uso nunca (mismo patron: SetGiveTarget)' % (mem[3:], obp)
                elif cls in SHARED_VARS and mem[:3] in ('Get', 'Set') and mem[3:] in SHARED_VARS[cls][1]:
                    nota = 'la variable %s existe en %s (%s); el getter de otra clase no se uso nunca' % (mem[3:], cls, SHARED_VARS[cls][0])
                e = rep['verificar'].setdefault(h, {'tipo': kind, 'donde': [], 'nota': nota, 'alternativa': ALT.get(h, '')})
                e['donde'].append(where)
    for x in node:
        walk(x, bp, fn, VARS, FUNCS, cat, rep)


def main():
    VARS, FUNCS, EXIST = load_catalog()
    for bp, d in NEW.items():
        for x in d['vars']:
            VARS.setdefault(bp, {})[nob(x[0])] = x[2]
        for f, ps in d['funcs']:
            if f in EXIST.get(bp, set()):
                raise SystemExit('%s.%s YA EXISTE: un grafo existente no se reescribe (regla 10)' % (bp, f))
            FUNCS.setdefault(bp, {})[f] = [p[0] for p in ps]
    cat = catalogo.build()
    rep = {'ok': {}, 'case': {}, 'verificar': {}, 'pin': {}, 'err': []}
    out_dsl, out_spec = [], []
    for bp, d in NEW.items():
        if d.get('nodsl'):
            continue
        secs = sections(os.path.join(HERE, 'dsl', bp + '.dsl'))
        want = [f for f, _ in d['funcs']]
        assert sorted(secs) == sorted(want), '%s: secciones %s != funcs %s' % (bp, sorted(secs), sorted(want))
        codes = {}
        os.makedirs(os.path.join(HERE, 'dsl', bp), exist_ok=True)
        for f in want:
            c = expand(secs[f], bp, VARS)
            body = strip(c)
            assert body.count('(') == body.count(')'), '%s.%s parentesis' % (bp, f)
            assert body.startswith('(fn %s ' % f), '%s.%s cabecera' % (bp, f)
            tree = parse(tok(body))
            assert len(tree) == 1 and tree[0][1] == f
            params = tree[0][2]
            assert params == [p[0] for p in dict(d['funcs'])[f]], '%s.%s parametros %s' % (bp, f, params)
            errs = []
            check_lists(tree[0], '%s.%s' % (bp, f), errs)
            rep['err'] += errs
            walk(tree[0], bp, f, VARS, FUNCS, cat, rep)
            for h, real in list(rep['case'].items()):
                body = body.replace('(' + h + ' ', '(' + real + ' ').replace('(' + h + ')', '(' + real + ')')
                c = c.replace('(' + h + ' ', '(' + real + ' ').replace('(' + h + ')', '(' + real + ')')
            codes[f] = body
            open(os.path.join(HERE, 'dsl', bp, f + '.dsl'), 'w', encoding='utf-8').write(c)
        out_dsl.append({'bp': d['path'] + '.' + bp, 'order': want, 'codes': codes})
    for bp, d in NEW.items():
        cdo = dict(d['cdo'])
        if cdo.get('AmbClips') == '@AMBCLIPS':
            cdo['AmbClips'] = AMB_FALLBACK   # jobs/28b los reemplaza por los de BP_Obra_SC si la lectura (job 20) los trajo
        out_spec.append(dict(name=bp, path=d['path'], create=False, item=d['item'], vars=d['vars'], funcs=d['funcs'], comps=[], cdo=cdo))
    json.dump({'bps': out_spec}, open(os.path.join(HERE, 'spec_corr1b_build.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump({'bps': out_dsl}, open(os.path.join(HERE, 'dsl_corr1b.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    json.dump(rep, open(os.path.join(HERE, 'verificar_corr1b.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('BPs %d · funciones %d · ids ok %d · mayusculas %d · VERIFICAR %d (nuevos %d) · pines raros %d · ERRORES %d' % (
        len(out_spec), sum(len(o['order']) for o in out_dsl), len(rep['ok']), len(rep['case']), len(rep['verificar']),
        sum(1 for x in rep['verificar'].values() if x['tipo'] == 'nuevo'), len(rep['pin']), len(rep['err'])))
    for e in rep['err']:
        print('  ERROR', e)
    for k, x in rep['verificar'].items():
        print('  %s %s  <- %s | %s' % (x['tipo'], k, ', '.join(sorted(set(x['donde'])))[:110], x['nota'][:110]))
    for k, x in rep['pin'].items():
        print('  pin? %s  vistos %s' % (k, x['pines_vistos'][:8]))
    for k, x in rep['case'].items():
        print('  mayusculas %s -> %s' % (k, x))
    return 1 if rep['err'] else 0


if __name__ == '__main__':
    sys.exit(main())
