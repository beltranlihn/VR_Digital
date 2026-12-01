# tk39_comp.py (MEC 17:25) · TK-39: componentes de VISTA PREVIA del lab (REV: mallas con bHiddenInGame, sin ChildActor). Neutro abierto.
# Idempotente (salta los que ya existen); corta a los 40 s. NO termina con result=run().
# Raices: PF<k> (flotante, la mueve LabPrev a Base<k>) · GR<k> (grip de referencia, fijo) > MH<k> (mano IC) + PO<k> (la mueve LabPrev a PoseDe(k)).
# Mallas del objeto de la ranura k colgadas de PF<k> (MF<k>_<i>) y de PO<k> (MP<k>_<i>), con la relativa que tienen en el BP de ANI.
import json, time
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
LBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
M2 = '/Game/SoulCharger/ObraV7/Modelos/MandoV2/'
MI2 = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC.MI_Mando2_SC'
SB = '/Game/SoulCharger/ObraV7/Modelos/SensorBio/'
HM = '/Game/InnerCanvas/Hands/'
MIH = '/Game/SoulCharger/Core/Pawn/Materials/MI_Hand_SC.MI_Hand_SC'
def sm(n): return n + '.' + n.split('/')[-1]
MANDO = {0: [(sm(M2 + 'SM_Mando2_Cuerpo_R_SC'), MI2, (0, 0, 0)), (sm(M2 + 'SM_Mando2_Gatillo_R_SC'), MI2, (1.565, 2.432, -0.145))],
         1: [(sm(M2 + 'SM_Mando2_Cuerpo_L_SC'), MI2, (0, 0, 0)), (sm(M2 + 'SM_Mando2_Gatillo_L_SC'), MI2, (-1.565, 2.432, -0.145))]}
SENSOR = [(sm(SB + 'SM_Sensor4_SC'), '/Game/SoulCharger/ObraV7/Materials/SensorBio/MI_Sensor4_SC.MI_Sensor4_SC', (0, 0, 0)),
          (sm(SB + 'SM_Sensor4Waves_SC'), '/Game/SoulCharger/ObraV7/Materials/SensorBio/M_Sensor4Waves_SC.M_Sensor4Waves_SC', (0, 0, 0))]
RECETA = {0: MANDO[0], 1: MANDO[1], 2: SENSOR, 3: SENSOR, 4: 'PALETA_SK'}
H = [0, 1, 0, 1, 1]
Y = [36, -36, 18, -18, 0]          # +Y = derecha del usuario (mira a +X)
BASE_Z, BANCO_Z, X0 = 95, 128, 45
MANO = {0: ((-2.98126, 3.5, 4.561753), (25, 0, 90)), 1: ((-2.98126, -3.5, 4.561753), (25, 0, -90))}   # L = espejo de la R (se verifica en PIE)
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:160]); return False, None
def rp(x): return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def tl(v): return '(X=%f,Y=%f,Z=%f)' % tuple(v)
def tr(r): return '(Pitch=%f,Yaw=%f,Roll=%f)' % tuple(r)
def run():
    t0 = time.time(); out = {}
    ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
    if str(cur) != '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl' or pie is not False: return {'err': 'no neutro o PIE'}
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': LBP}}); CDO = rp(cdo)
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': CDO}})
    ya = {rp(c).split(':')[-1].split('.')[-1].replace('_GEN_VARIABLE', ''): rp(c) for c in (cs if isinstance(cs, list) else [])}
    ok, root = T(AC + 'get_root_component', {'actor': {'refPath': CDO}}); ROOT = rp(root)
    # la malla de la paleta de ANI (SK)
    pal = None
    ok, pcdo = T(BT + 'get_default_object', {'blueprint': {'refPath': '/Game/SoulCharger/ObraV7/Blueprints/Lab/BP_ObjPaletaV7_SC.BP_ObjPaletaV7_SC'}})
    ok, pcs = T(AC + 'get_components', {'actor': {'refPath': rp(pcdo)}, 'component_type': {'refPath': '/Script/Engine.SkeletalMeshComponent'}})
    if pcs:
        ok, g = T(OT + 'get_properties', {'instance': {'refPath': rp(pcs[0])}, 'properties': ['skeletalMeshAsset', 'overrideMaterials', 'relativeLocation', 'relativeRotation', 'relativeScale3D']})
        try: pal = json.loads(g)
        except BaseException: pal = None
    out['paleta_sk'] = json.dumps(pal)[:300]
    hechos = []
    def nuevo(nombre, tipo, padre, props):
        if nombre in ya: return ya[nombre]
        ok, c = T(AC + 'add_component', {'owner': {'refPath': CDO}, 'component_type': {'refPath': tipo}, 'name': nombre})
        if not ok: return None
        c = rp(c)
        if padre: T(AC + 'set_parent_component', {'component': {'refPath': c}, 'parent': {'refPath': padre}})
        if props: T(OT + 'set_properties', {'instance': {'refPath': c}, 'values': json.dumps(props)})
        ya[nombre] = c; hechos.append(nombre); return c
    def mallas(pref, k, padre):
        r = RECETA[k]
        if r == 'PALETA_SK':
            if not pal: return
            nuevo(pref + '0', '/Script/Engine.SkeletalMeshComponent', padre, {'skeletalMeshAsset': pal['skeletalMeshAsset'], 'overrideMaterials': pal['overrideMaterials'], 'bHiddenInGame': True, 'castShadow': False})
            return
        for i, (m, mat, loc) in enumerate(r):
            nuevo('%s%d' % (pref, i), '/Script/Engine.StaticMeshComponent', padre, {'staticMesh': {'refPath': m}, 'overrideMaterials': [{'refPath': mat}], 'relativeLocation': tl(loc), 'bHiddenInGame': True, 'castShadow': False})
    for k in range(5):
        if time.time() - t0 > 40: out['corte'] = k; break
        pf = nuevo('PF%d' % k, '/Script/Engine.SceneComponent', ROOT, {'relativeLocation': tl((X0, Y[k], BASE_Z)), 'relativeRotation': tr((0, 180, 0))})
        mallas('MF%d_' % k, k, pf)
        gr = nuevo('GR%d' % k, '/Script/Engine.SceneComponent', ROOT, {'relativeLocation': tl((X0, Y[k], BANCO_Z)), 'relativeRotation': tr((0, 180, 0))})
        loc, rot = MANO[H[k]]
        nuevo('MH%d' % k, '/Script/Engine.SkeletalMeshComponent', gr, {'skeletalMeshAsset': {'refPath': sm(HM + 'SKM_ICMano8_' + 'RL'[H[k]])}, 'overrideMaterials': [{'refPath': MIH}],
              'relativeLocation': tl(loc), 'relativeRotation': tr(rot), 'relativeScale3D': tl((0.9, 0.9, 0.9)), 'bHiddenInGame': True, 'castShadow': False})
        po = nuevo('PO%d' % k, '/Script/Engine.SceneComponent', gr, None)
        mallas('MP%d_' % k, k, po)
    T(BT + 'compile_blueprint', {'blueprint': {'refPath': LBP}})
    out['nuevos'] = len(hechos); out['total'] = len(ya); out['seg'] = round(time.time() - t0, 1); out['log'] = json.dumps(LOG[:6])
    return out
