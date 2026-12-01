# tk39_sondear.py (MEC 16:55) · TK-39 fase 'sondear' (solo lectura, nivel neutro). NO termina con result=run(). < 45 s, corta por presupuesto.
# PARTE = 'tbtool' | 'tip' | 'ids' (una por corrida). Vuelca a out/ y devuelve solo claves de texto y valores simples (regla 4).
#  tbtool : grafos de BPC_TBTool_NC -> out/tk39_tbtool.dsl.txt + cuentas de lo que lo ata al director (GetOwner, casts, pawn).
#  tip    : InstallTip / UpdateTipColor / MountHands del TBDirector -> out/tk39_tip.dsl.txt (como cuelga SM_Tip del mando; TipOffset/TipScale).
#  objs   : receta de la vista previa (REV 17:00, sin ChildActor): de cada BP de objeto de ANI, sus componentes con malla
#           (clase, malla, materiales, relativa) -> out/tk39_objs.json. Solo pide propiedades que list_properties confirma (una que
#           no existe corta el script entero, visto 16:05 con HingeAxisR y 16:20 con attachParent).
#  ids    : type_id de los nodos que va a usar el lab v2 (en el contexto de BP_ObjetosLab_SC:EventGraph).
# 🔴 Leer un BP lo deja sucio: NO guardar BPC_TBTool_NC ni BP_TBDirector_NC (no son de ObraV7).
import json, time
PARTE = 'tbtool'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
TBT = '/SC_Draw/Blueprints/BPC_TBTool_NC'
TBD = '/SC_Draw/Blueprints/BP_TBDirector_NC'
LBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
IDS_BUSCAR = ['SetChildActorClass', 'SetRelativeTransform', 'SetWorldTransform', 'ComposeTransforms', 'MakeTransform', 'BreakTransform',
              'MakeRotator', 'BreakRotator', 'BreakVector', 'MakeVector', 'SetStaticMesh', 'SetSkeletalMeshAsset', 'SetHiddenInGame',
              'BPCTBToolNC|Setup', 'InverseTransformLocation', 'PrintString', 'AttachComponentToComponent', 'GetComponentTransform']
OBJS = ['BP_ObjMandoRV7_SC', 'BP_ObjMandoLV7_SC', 'BP_ObjSensorV7_SC', 'BP_ObjPaletaV7_SC']
LAB = '/Game/SoulCharger/ObraV7/Blueprints/Lab/'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
PROPS = ['staticMesh', 'skeletalMeshAsset', 'skinnedAsset', 'overrideMaterials', 'relativeLocation', 'relativeRotation', 'relativeScale3D', 'bVisible', 'bHiddenInGame', 'componentTags']
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tid(c): return c['type_id'] if isinstance(c, dict) and 'type_id' in c else str(c)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def volcar(bp, solo, archivo):
    ok, ex = T(AS + 'exists', {'path': bp})
    if not ex: return {'err': 'no existe ' + bp}
    nm = bp.split('/')[-1]
    ok, gl = T(BT + 'list_graphs', {'blueprint': {'refPath': bp + '.' + nm}})
    gs = [rp(g) for g in (gl if isinstance(gl, list) else [])]
    if solo: gs = [g for g in gs if g.split(':')[-1] in solo]
    txt = [';; GRAFOS: ' + ', '.join(g.split(':')[-1] for g in gs)]
    hechos = []
    for g in gs:
        if time.time() - T0[0] > 40: txt.append(';; CORTE en ' + g); break
        ok, d = T(BT + 'read_graph_dsl', {'graph': {'refPath': g}})
        txt.append(';; ===== ' + g.split(':')[-1] + '\n' + str(d)); hechos.append(g.split(':')[-1])
    ok, vs = T(BT + 'list_variables', {'blueprint': {'refPath': bp + '.' + nm}})
    txt.append(';; VARIABLES: ' + json.dumps(vs))
    s = '\n\n'.join(txt)
    T(AS + 'write_file', {'file_path': O + archivo, 'content': s})
    cuenta = {k: s.count(k) for k in ('GetOwner', 'CastTo', 'GetPlayerPawn', 'TBDirector', 'GetPlayerController', 'Palette', 'TipComp')}
    return {'grafos': len(gs), 'leidos': hechos, 'cuenta': cuenta, 'archivo': archivo}
def nombres(sch):
    if isinstance(sch, str):
        try: sch = json.loads(sch)
        except BaseException: return []
    if isinstance(sch, dict): return list(sch['properties'].keys()) if 'properties' in sch and isinstance(sch['properties'], dict) else list(sch.keys())
    if isinstance(sch, list): return [str(x['name']) if isinstance(x, dict) and 'name' in x else str(x) for x in sch]
    return []
def objs():
    out = {}
    for nm in OBJS:
        if time.time() - T0[0] > 40: out['corte'] = nm; break
        B = {'refPath': LAB + nm + '.' + nm}
        ok, cs = T(BT + 'list_components', {'blueprint': B})
        comps = [rp(c) for c in (cs if isinstance(cs, list) else [])]
        if not ok:
            ok, cdo = T(BT + 'get_default_object', {'blueprint': B}); comps = []
            out[nm] = {'err': 'sin list_components', 'cdo': rp(cdo)}; continue
        fila = []
        for c in comps:
            ok, sch = T(OT + 'list_properties', {'instance': {'refPath': c}})
            ns = nombres(sch); pide = [p for p in PROPS if p in ns]
            v = {}
            if pide:
                ok, g = T(OT + 'get_properties', {'instance': {'refPath': c}, 'properties': pide})
                try: v = json.loads(g) if isinstance(g, str) else {}
                except BaseException: v = {}
            if 'staticMesh' in v or 'skeletalMeshAsset' in v or 'skinnedAsset' in v: fila.append({'comp': c.split(':')[-1], 'v': v})
        out[nm] = {'n_comps': len(comps), 'mallas': fila}
    T(AS + 'write_file', {'file_path': O + 'tk39_objs.json', 'content': json.dumps(out, indent=0)})
    return {'objs': {k: (len(v['mallas']) if isinstance(v, dict) and 'mallas' in v else v) for k, v in out.items()}}
def ids():
    out = {}
    G = {'refPath': LBP + ':EventGraph'}
    for f in IDS_BUSCAR:
        if time.time() - T0[0] > 40: out['corte'] = f; break
        ok, c = T(BT + 'find_node_types', {'graph': G, 'type_id_filter': f, 'context_pins': []})
        out[f] = [tid(x) for x in (c if isinstance(c, list) else [])][:5]
    T(AS + 'write_file', {'file_path': O + 'tk39_ids.json', 'content': json.dumps(out, indent=0)})
    return out
def run():
    return plano(_run())
def _run():
    T0[0] = time.time()
    try:
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
        if PARTE == 'tbtool': r = volcar(TBT, None, 'tk39_tbtool.dsl.txt')
        elif PARTE == 'tip': r = volcar(TBD, ('InstallTip', 'UpdateTipColor', 'MountHands', 'ApplyHands'), 'tk39_tip.dsl.txt')
        elif PARTE == 'objs': r = objs()
        elif PARTE == 'ids': r = ids()
        else: r = {'err': 'PARTE'}
        r['parte'] = PARTE; r['seg'] = round(time.time() - T0[0], 1); r['log'] = LOG[:6]
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
