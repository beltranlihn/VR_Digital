# tk48_gen.py (MEC 23:10) · TK-48d: la mecanica completa "manos 3 s -> la plataforma se va -> se arma el HUD3 en su lugar".
# Genera out/tk48_dsl.json (no toca el editor). Parte del DSL vigente de TK-45/46 (out/tk45_dsl.json) y lo parchea.
#
# PLATAFORMA (BP_ScanPlatVisor_SC), un escritor por parametro, como en TK-45:
#   VisorTick = UNICO escritor de Fase, TF y la visibilidad de Plat. Fases: 0 armado (0,9) -> 1 espera -> 2 desarmado (0,72)
#     -> 4 oculta (sin Ciclo) | 3 pausa (1 s) -> 0 (con Ciclo = el bucle de TK-44, perilla Ciclo, por defecto false).
#     En la Fase 1 sin Ciclo: TF queda en 0 hasta Done; desde Done cuenta SalidaEspera (0,9 s: Destello 0,6 s y el 2.o aro a
#     los 0,18 s) y desarma. En la Fase 4: si PedidoN (lo escribe SOLO el lab) != PedidoVisto (lo escribe SOLO VisorTick) ->
#     se rearma (Fase 0, visible, toma de armado).
#   ScanEstado: TiempoEscaneo (perilla, 3 s) escala todo con k = TiempoEscaneo / 3,915 (0,7 * 0,45 + 3,6 = 3,915 s del LEEME):
#     Despierto sube en 0,45k, la barra dura 3,6k (2 pasadas), un aro cada 0,9k -> Done a TiempoEscaneo s de apoyar las manos.
#     Si se levanta una mano antes, se cancela como hoy (Visible baja en 1,2 s y se rearma el escaneo).
#   ScanMat: la barra con 3,6k; Aros ocultos en la Fase 4 (nada de la plataforma queda a la vista).
#   ScanHapR/L: sin cambios: _in pide Fase 1, asi que al desarmar se corta el sostenido (+ pulso de salida) y no vuelve.
#
# LAB (BP_ScanHUDLab_SC, nuevo, colocado en Test_V7Objetos): dueno de la secuencia plataforma -> HUD.
#   LabInit: MPC_HUD_SC.CurveR = HudCurve (+56) · Carga0..4 = 0 en Hud3 (unico escritor de ambos) · Hud3 oculto.
#   LabHudPose: UNICO escritor de la pose de Hud3, una vez al formarse: colgado de la camara del pawn como en la Obra
#     (sigue la cabeza); sin pawn, fijo en PoseSim.
#   LabTick(Dt): UNICO escritor de Est, TE, Mostrar, la visibilidad y la pose de Hud3 y del PedidoN de la plataforma.
#     Est 0 espera (Hud3 oculto) -> cuando la plataforma llega a la Fase 4: Hud3 visible + A_HUD3_Armado_SC -> Est 1 (1,2 s;
#     Mostrar = smoothstep 0,96-1,20) -> Est 2 armado (Mostrar 1) -> con DemoReinicio, a los 8 s: A_HUD3_Desarmado_SC,
#     Mostrar baja en 0,24 s -> Est 3 (0,96 s) -> Hud3 oculto, PedidoN + 1 (la plataforma se rearma) -> Est 0.
#   Pose de Hud3 (LabHudPose, una vez al formarse): camara (o PoseSim) * HudOffset(40,65; -10; 0,95 / pitch -20) * Arte (la pose de Art en BP_SoulHUD3D_SC con
#     HudScale 0,44: (-0,2; -0,29; -13,65) * 0,44 y su giro, que se LEE del BP en el turno; escala 0,44).
# Marcadores que resuelve el turno: <PLAY> (Components|Animation|PlayAnimation, verificado), <SETWXF> (SetWorldTransform), <ATTACH> (AttachComponentToComponent), <SETREL> (SetRelativeTransform),
#   <MPCSET> (SetScalarParameterValue de la coleccion), <MPC> (ruta de MPC_HUD_SC), <WXF> (verificado TK-45).
import json
from tk39_gen import V
NL = chr(10)
PLAY = 'Components|Animation|PlayAnimation'
def S(n, x): return '(Variables|Default|Set%s %s)' % (n, x)
def P(n): return '(Variables|Default|Get%s)' % n
def mat(comp, p, x): return '  (Rendering|Material|SetScalarParameterValueonMaterials %s "%s" %s)' % (P(comp), p, x)
def ss(a, b, t):
    x = '(Math|Float|MapRangeClamped %s %s %s 0.0 1.0)' % (t, a, b)
    return '(* (* %s %s) (- 3.0 (* 2.0 %s)))' % (x, x, x)

def visor_tick():
    f, t = P('Fase'), P('TF')
    dur = ('(select (== {f} 0) 0.9 (select (== {f} 1) (select {c} 3.0 {se}) (select (== {f} 2) 0.72 1.0)))'
           .format(f=f, c=P('Ciclo'), se=P('SalidaEspera')))
    teq = '(select (== %s 0) %s (select (== %s 1) 0.9 (select (== %s 2) (* 0.9 (- 1.0 (/ %s 0.72))) 0.0)))' % (f, t, f, f, t)
    return NL.join([
        '(fn VisorTick (Dt)',
        '  (if (and (== %s 1) (select %s (> %s 0.0) (== %s 0))) %s)' % (f, P('Ciclo'), P('Visible'), P('Done'), S('TF', 0.0)),
        '  ' + S('TF', '(+ %s Dt)' % t),
        '  (if (and (== %s 4) (!= %s %s))' % (f, P('PedidoN'), P('PedidoVisto')),
        '    ' + S('PedidoVisto', P('PedidoN')),
        '    ' + S('Fase', 0),
        '    ' + S('TF', 0.0),
        '    (Rendering|SetVisibility %s true)' % P('Plat'),
        '    (%s %s %s false))' % (PLAY, P('Plat'), P('AnimArmar')),
        '  (if (and (< %s 4) (>= %s %s))' % (f, t, dur),
        '    ' + S('TF', 0.0),
        '    ' + S('Fase', '(select (== {f} 3) 0 (select (and (== {f} 2) (not {c})) 4 (+ {f} 1)))'.format(f=f, c=P('Ciclo'))),
        '    (if (== %s 0) (%s %s %s false))' % (f, PLAY, P('Plat'), P('AnimArmar')),
        '    (if (== %s 2) (%s %s %s false))' % (f, PLAY, P('Plat'), P('AnimDesarmar')),
        '    (if (== %s 4) (Rendering|SetVisibility %s false)))' % (f, P('Plat')),
        '  (bind _te %s)' % teq,
        mat('Plat', 'ManosDibujadas', ss(0.63, 0.85, '_te')),
        mat('Plat', 'LuzEncendida', ss(0.66, 0.88, '_te')) + ')'])

def parche_scan(D):
    est, m = D['ScanEstado'], D['ScanMat']
    k = '(bind _k (/ %s 3.915))' % P('TiempoEscaneo')
    reps_est = [('(/ _dt 0.45)', '(/ _dt (* 0.45 _k))'),
                ('(>= (Variables|Default|GetAroT) 0.9)', '(>= (Variables|Default|GetAroT) (* 0.9 _k))'),
                ('(- (Variables|Default|GetAroT) 0.9)', '(- (Variables|Default|GetAroT) (* 0.9 _k))'),
                ('(>= (Variables|Default|GetScanT) 3.6)', '(>= (Variables|Default|GetScanT) (* 3.6 _k))'),
                ('(/ (Variables|Default|GetScanT) 3.6)', '(/ (Variables|Default|GetScanT) (* 3.6 _k))')]
    for a, b in reps_est:
        assert a in est, a
        est = est.replace(a, b)
    est = est.replace('(fn ScanEstado (Dt)' + NL, '(fn ScanEstado (Dt)' + NL + '  ' + k + NL, 1)
    a = '(/ (Variables|Default|GetScanT) 3.6)'
    assert a in m
    m = m.replace(a, '(/ (Variables|Default|GetScanT) (* 3.6 _k))')
    m = m.replace('(fn ScanMat ()' + NL, '(fn ScanMat ()' + NL + '  ' + k + NL, 1)
    vis = '(Rendering|SetVisibility (Variables|Default|GetAros) (or'
    assert vis in m
    m = m.replace(vis, '(Rendering|SetVisibility (Variables|Default|GetAros) (and (< %s 4) (or' % P('Fase'))
    m = m[:-1] + '))'          # cierra el (and ...) agregado (la ultima ')' era la del fn)
    return est, m

# ---------------------------------------------------------------- LAB
def lab_init():
    return NL.join([
        '(fn LabInit ()',
        '  (<MPCSET> :Collection "<MPC>" :ParameterName "CurveR" :ParameterValue %s)' % P('HudCurve'),
        mat('Hud3', 'Carga0', 0.0), mat('Hud3', 'Carga1', 0.0), mat('Hud3', 'Carga2', 0.0), mat('Hud3', 'Carga3', 0.0), mat('Hud3', 'Carga4', 0.0),
        mat('Hud3', 'Mostrar', 0.0),
        '  ' + S('Est', 0),
        '  ' + S('TE', 0.0),
        '  (Rendering|SetVisibility %s false))' % P('Hud3')])

def lab_hud_pose():
    # UNICO escritor de la pose de Hud3 y de HudPegado. TK-54a (APK: el HUD aparecia "en cualquier lugar"): la Obra
    # (BP_SoulHUD_SC.EnsureAttach/AttachHead) REINTENTA el attach a la camara del pawn hasta lograrlo, guardado por un bool,
    # en vez de hacerlo una sola vez. Copiado: se llama CADA cuadro mientras el HUD esta formado. Con camara (Cam, la busca
    # LabFindCam): attach una vez (Snap x3) y la relativa Arte * Offset en cada cuadro; sin camara todavia: pose fija PoseSim.
    off = '(Math|Transform|MakeTransform %s %s (Math|Vector|MakeVector 1.0 1.0 1.0))' % (P('HudOffLoc'), P('HudOffRot'))
    arte = '(Math|Transform|MakeTransform %s %s (Math|Vector|MakeVector %s %s %s))' % (P('ArteLoc'), P('ArteRot'), P('HudScale'), P('HudScale'), P('HudScale'))
    rel = '(Math|Transform|ComposeTransforms %s %s)' % (arte, off)
    return NL.join([
        '(fn LabHudPose ()',
        '  (Utilities|IsValid %s' % P('Cam'),
        '    (:"Is Valid"',
        '      (if (not %s)' % P('HudPegado'),
        '        (<ATTACH> %s %s :LocationRule "SnapToTarget" :RotationRule "SnapToTarget" :ScaleRule "SnapToTarget")' % (P('Hud3'), P('Cam')),
        '        ' + S('HudPegado', 'true') + ')',
        '      (<SETREL> %s %s))' % (P('Hud3'), rel),
        '    (:"Is Not Valid"',
        '      (<SETWXF> %s (Math|Transform|ComposeTransforms %s %s))' % (P('Hud3'), rel, P('PoseSim')),
        '      (CallFunction|LabFindCam))))'])

def lab_find_cam():
    # UNICO escritor de Cam: la CameraComponent del pawn (la misma que usa BP_SoulHUD_SC.AttachHead).
    return NL.join([
        '(fn LabFindCam ()',
        '  (Utilities|IsValid (Game|GetPlayerPawn 0)',
        '    (:"Is Valid"',
        '      (for _c (Actor|GetComponentsByClass (Game|GetPlayerPawn 0) "/Script/Engine.CameraComponent")',
        '        ' + S('Cam', '_c') + '))))'])

def lab_tick():
    e, te, pl = P('Est'), P('TE'), P('Plataforma')
    fase_pl = '(Class|BPScanPlatVisorSC|GetFase %s)' % pl
    pedido = '(Class|BPScanPlatVisorSC|SetPedidoN :self %s :PedidoN (+ (Class|BPScanPlatVisorSC|GetPedidoN %s) 1))' % (pl, pl)
    off = '(Math|Transform|MakeTransform %s %s (Math|Vector|MakeVector 1.0 1.0 1.0))' % (P('HudOffLoc'), P('HudOffRot'))
    arte = '(Math|Transform|MakeTransform %s %s (Math|Vector|MakeVector %s %s %s))' % (P('ArteLoc'), P('ArteRot'), P('HudScale'), P('HudScale'), P('HudScale'))
    return NL.join([
        '(fn LabTick (Dt)',
        '  ' + S('TE', '(+ %s Dt)' % te),
        # espera tambien a que la plataforma haya tomado el ultimo pedido (PedidoN == PedidoVisto): si no, en el cuadro del
        # pedido la plataforma sigue en la Fase 4 y el HUD se volveria a armar
        '  (if (and (== %s 0) (and (== %s 4) (== (Class|BPScanPlatVisorSC|GetPedidoN %s) (Class|BPScanPlatVisorSC|GetPedidoVisto %s))))' % (e, fase_pl, pl, pl),
        '    (Rendering|SetVisibility %s true)' % P('Hud3'),
        '    (%s %s %s false)' % (PLAY, P('Hud3'), P('AnimHudArmar')),
        '    ' + S('Est', 1),
        '    ' + S('TE', 0.0) + ')',
        '  (if (and (== %s 1) (>= %s 1.2)) %s %s)' % (e, te, S('Est', 2), S('TE', 0.0)),
        '  (if (and (== %s 2) (and %s (>= %s 8.0)))' % (e, P('DemoReinicio'), te),
        '    (%s %s %s false)' % (PLAY, P('Hud3'), P('AnimHudDesarmar')),
        '    ' + S('Est', 3),
        '    ' + S('TE', 0.0) + ')',
        '  (if (and (== %s 3) (>= %s 0.96))' % (e, te),
        '    (Rendering|SetVisibility %s false)' % P('Hud3'),
        '    ' + pedido,
        '    ' + S('Est', 0),
        '    ' + S('TE', 0.0) + ')',
        '  (if (>= %s 1) (CallFunction|LabHudPose))' % e,
        mat('Hud3', 'Mostrar', '(select (== {e} 1) {a} (select (== {e} 2) 1.0 (select (== {e} 3) (- 1.0 (Math|Float|MapRangeClamped {t} 0.0 0.24 0.0 1.0)) 0.0)))'
            .format(e=e, t=te, a=ss(0.96, 1.20, te))) + ')'])

PLAT_VARS = [['Ciclo', 'bool'], ['SalidaEspera', 'float'], ['TiempoEscaneo', 'float'], ['PedidoN', 'int'], ['PedidoVisto', 'int']]
PLAT_DEFAULTS = {'Ciclo': False, 'SalidaEspera': 0.9, 'TiempoEscaneo': 3.0}
PLAT_EDITABLES = ['Ciclo', 'SalidaEspera', 'TiempoEscaneo']
LAB_VARS = [['Est', 'int'], ['TE', 'float'], ['DemoReinicio', 'bool'], ['HudScale', 'float'], ['HudCurve', 'float'], ['HudPegado', 'bool']]
LAB_STRUCTS = [['PoseSim', '/Script/CoreUObject.Transform'],
               ['HudOffLoc', '/Script/CoreUObject.Vector'], ['HudOffRot', '/Script/CoreUObject.Rotator'],
               ['ArteLoc', '/Script/CoreUObject.Vector'], ['ArteRot', '/Script/CoreUObject.Rotator']]
LAB_OBJS = [['Cam', '/Script/Engine.CameraComponent'], ['Plataforma', '/Game/SoulCharger/ObraV7/Blueprints/BP_ScanPlatVisor_SC.BP_ScanPlatVisor_SC_C'],
            ['AnimHudArmar', '/Script/Engine.AnimSequence'], ['AnimHudDesarmar', '/Script/Engine.AnimSequence']]
LAB_EDITABLES = ['DemoReinicio', 'HudScale', 'HudCurve', 'PoseSim', 'HudOffLoc', 'HudOffRot', 'ArteLoc', 'ArteRot', 'Plataforma', 'AnimHudArmar', 'AnimHudDesarmar']
# texto de Unreal para los structs (la forma JSON de los transforms escribe solo la 1.a componente: toolsets.md)
LAB_DEFAULTS = {'DemoReinicio': False, 'HudScale': 0.44, 'HudCurve': 56.0,
                'HudOffLoc': '(X=40.650000,Y=-10.000000,Z=0.950000)', 'HudOffRot': '(Pitch=-20.000000,Yaw=0.000000,Roll=0.000000)',
                'ArteLoc': '(X=-0.088000,Y=-0.127600,Z=-6.006000)', 'ArteRot': '<ARTEROT del BP_SoulHUD3D_SC, se lee en el turno>'}

if __name__ == '__main__':
    D45 = {f[0]: f[1] for f in json.load(open('../../out/tk45_dsl.json', encoding='utf-8'))['funcs']}
    est, m = parche_scan(D45)
    F = {'VisorTick': visor_tick(), 'ScanEstado': est, 'ScanMat': m, 'LabInit': lab_init(), 'LabHudPose': lab_hud_pose(), 'LabFindCam': lab_find_cam(), 'LabTick': lab_tick()}
    bad = {n: (c.count('('), c.count(')')) for n, c in F.items() if c.count('(') != c.count(')')}
    PS = {'LabTick': [('Dt', 'float')], 'VisorTick': [('Dt', 'float')], 'ScanEstado': [('Dt', 'float')]}
    json.dump({'plat': {n: F[n] for n in ('VisorTick', 'ScanEstado', 'ScanMat')}, 'lab': {n: F[n] for n in ('LabInit', 'LabHudPose', 'LabFindCam', 'LabTick')},
               'params': PS, 'plat_vars': PLAT_VARS, 'plat_defaults': PLAT_DEFAULTS, 'plat_editables': PLAT_EDITABLES,
               'lab_vars': LAB_VARS, 'lab_structs': LAB_STRUCTS, 'lab_objs': LAB_OBJS, 'lab_editables': LAB_EDITABLES, 'lab_defaults': LAB_DEFAULTS},
              open('../../out/tk48_dsl.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('desbalanceadas', bad, {n: len(c) for n, c in F.items()})
