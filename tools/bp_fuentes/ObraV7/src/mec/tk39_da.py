# tk39_da.py (MEC 17:00) · TK-39 fases 'da_clase' y 'da_asset' (nivel neutro). NO termina con result=run(). < 45 s; un asset por corrida.
#  da_clase : ObraV7/Data/BP_PosesManoV7_SC (hija de PrimaryDataAsset) con las variables de las poses; compila; guarda.
#  da_asset : ObraV7/Data/DA_PosesManoV7 (instancia de la clase) con los valores de out/tk38_poses_final.json + la punta.
#             Si el MCP no crea DataAssets -> PLAN B (aprobado por REV): los valores van al CDO de BP_PosesManoV7_SC.
# Convencion (TK-39 B): PoseMando / PoseSensor = lado DERECHO (relativo al grip); PosePaleta = su lado real, la IZQUIERDA.
#   Espejo<Obj>: 0 malla simetrica (K = I) · 1 malla L = espejo X (K = Rz 180) · 2 misma malla asimetrica (K = escala -Y).
import json, time
FASE = 'da_clase'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
DF = '/Game/SoulCharger/ObraV7/Data'
CL = DF + '/BP_PosesManoV7_SC'
DA = DF + '/DA_PosesManoV7'
VARS = [('PoseMando', 'Transform'), ('PoseSensor', 'Transform'), ('PosePaleta', 'Transform'), ('PuntaPose', 'Transform'),
        ('EspejoMando', 'int'), ('EspejoSensor', 'int'), ('EspejoPaleta', 'int'),
        ('OrigenMando', 'String'), ('OrigenSensor', 'String'), ('OrigenPaleta', 'String'), ('OrigenPunta', 'String')]
OBJV = [('PuntaMalla', '/Script/Engine.StaticMesh')]
ESPEJO = {'Mando': 1, 'Sensor': 0, 'Paleta': 2}
CLAVE = {'Mando': ('Mando|seqrig', 'R'), 'Sensor': ('Sensor|usertool', 'R'), 'Paleta': ('Paleta|tbdirector', 'L')}
# la punta: TBDirector de V7_Surrounding (out/tk18_tbdirector_viejo.json): TipOffset (2,5; 0; 0), TipScale 0,006. La malla y el marco
# (a que componente cuelga) los confirma la parte 'tip' de tk39_sondear; hasta entonces PUNTA = None y no se escribe.
PUNTA = None   # {'pose': {'location':..,'rotation':..,'scale':..}, 'malla': '/..SM_Tip..', 'origen': '...'}
LOG = []
T0 = [0.0]
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def plano(d):
    r = {}
    for k, v in (d.items() if isinstance(d, dict) else [('resultado', d)]):
        r[str(k)] = v if (v is None or isinstance(v, (str, int, float, bool))) else json.dumps(v, default=str)[:1500]
    return r
def tf(x): return {'location': x['location'], 'rotation': x['rotation'], 'scale': x['scale'] if 'scale' in x and x['scale'] else {'x': 1, 'y': 1, 'z': 1}}
def da_clase():
    out = {}
    ok, ex = T(AS + 'exists', {'path': CL})
    if not ex:
        out['create'] = T(BT + 'create', {'folder_path': DF, 'asset_name': 'BP_PosesManoV7_SC', 'asset_type': {'refPath': '/Script/Engine.PrimaryDataAsset'}})[0]
        if not out['create']: out['log'] = LOG[:3]; return out
    B = {'refPath': CL + '.BP_PosesManoV7_SC'}
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    nv = 0
    for n, t in VARS:
        if ('"' + n + '"') in sv: continue
        if t == 'Transform': T(BT + 'add_struct_variable', {'blueprint': B, 'name': n, 'struct_type': '/Script/CoreUObject.Transform'})
        elif t == 'String': T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': 'string'})
        else: T(BT + 'add_variable', {'blueprint': B, 'name': n, 'type_name': t})
        nv += 1
    for n, c in OBJV:
        if ('"' + n + '"') not in sv: T(BT + 'add_object_variable', {'blueprint': B, 'name': n, 'object_class': c}); nv += 1
    T(BT + 'compile_blueprint', {'blueprint': B})
    for n, _ in VARS + OBJV: T(BT + 'set_variable_instance_editable', {'blueprint': B, 'variable_name': n, 'instance_editable': True})
    T(BT + 'compile_blueprint', {'blueprint': B})
    out['vars_nuevas'] = nv
    ok, vs = T(BT + 'list_variables', {'blueprint': B}); sv = json.dumps(vs)
    falt = [n for n, _ in VARS + OBJV if ('"' + n + '"') not in sv]
    out['faltan'] = falt
    if not falt: out['saved'] = T(AS + 'save_assets', {'asset_paths': [CL]})[0]
    out['log'] = LOG[:6]
    return out
def valores():
    ok, s = T(AS + 'read_file', {'file_path': O + 'tk38_poses_final.json'}); poses = json.loads(s)
    v = {}
    for ob, (clave, lado) in CLAVE.items():
        p = poses[clave]
        v['Pose' + ob] = tf(p[lado]); v['Espejo' + ob] = ESPEJO[ob]; v['Origen' + ob] = str(p['origen']) + ' · lado ' + lado
    if PUNTA:
        v['PuntaPose'] = PUNTA['pose']; v['PuntaMalla'] = PUNTA['malla']; v['OrigenPunta'] = PUNTA['origen']
    return v
def da_asset():
    out = {}
    v = valores()
    ok, ex = T(AS + 'exists', {'path': DA})
    destino = None
    if ex: destino = DA + '.DA_PosesManoV7'
    else:
        # vias de creacion a probar (la que exista); si ninguna, PLAN B = CDO de la clase
        for tn, args in (('create_asset', {'folder_path': DF, 'asset_name': 'DA_PosesManoV7', 'asset_class': {'refPath': CL + '.BP_PosesManoV7_SC_C'}}),
                         ('create_data_asset', {'folder_path': DF, 'asset_name': 'DA_PosesManoV7', 'data_asset_class': {'refPath': CL + '.BP_PosesManoV7_SC_C'}})):
            ok, r = T(AS + tn, args)
            if ok: out['via'] = tn; destino = DA + '.DA_PosesManoV7'; break
    if not destino:
        ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': CL + '.BP_PosesManoV7_SC'}})
        if not ok: out['err'] = 'ni DA ni CDO'; out['log'] = LOG[:4]; return out
        destino = rp(cdo); out['via'] = 'PLAN B: CDO'
    fallas = []
    for k, val in v.items():
        ok, _ = T(OT + 'set_properties', {'instance': {'refPath': destino}, 'values': json.dumps({k: val})})
        if not ok: fallas.append(k)
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': destino}, 'properties': ['PoseMando', 'PosePaleta', 'EspejoMando', 'EspejoPaleta']})
    out['control'] = g; out['fallas'] = fallas; out['escritas'] = len(v); out['destino'] = destino
    if not fallas: out['saved'] = T(AS + 'save_assets', {'asset_paths': [DA if out.get('via', '')[:4] != 'PLAN' else CL]})[0]
    out['log'] = LOG[:6]
    return out
def run():
    return plano(_run())
def _run():
    T0[0] = time.time()
    try:
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
        r = {'da_clase': da_clase, 'da_asset': da_asset}.get(FASE, lambda: {'err': 'FASE'})()
        r['fase'] = FASE; r['seg'] = round(time.time() - T0[0], 1)
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
