import json
# tk43 b_bp (ANI): UNA BP de prueba por corrida (regla 3). Duplica BP_PruebaMorphV7_SC y pone en la PLANTILLA del componente SK
# la malla y una toma en SingleNode detenida: asi hay anim instance y la malla nace con su esqueleto, sin cambio de malla en
# runtime (con ese cambio, la BP3 no animo). EventTick -> SetMorphTarget(SK, Morph, Peso). Variables editables: Peso, Morph.
# Uso: 1) NOMBRE='BP_PruebaMorph4V7_SC', MALLA=<SK de _tmp43>, TOMA=<toma del mismo esqueleto>, T0=1.5
#      2) NOMBRE='BP_PruebaMorph4CV7_SC', MALLA=SK_Contenedor_SC, TOMA=A_Contenedor_Armado_SC, T0=1.6 (control positivo)
NOMBRE = 'BP_PruebaMorph4V7_SC'
MALLA = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/_tmp43/XXX.XXX'
TOMA = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/A_PaletteTerr4_Armado_SC.A_PaletteTerr4_Armado_SC'
T0 = 1.5
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
SRC = '/Game/SoulCharger/ObraV7/Blueprints/Lab/BP_PruebaMorphV7_SC'
DST = '/Game/SoulCharger/ObraV7/Blueprints/Lab/' + NOMBRE
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:250])
        return False, None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def run():
    out = {}
    try:
        ok, ex = T(AS + 'exists', {'path': DST})
        if not ex:
            ok, d = T(AS + 'duplicate', {'path': SRC, 'new_path': DST})
            out['dup'] = str(ok)
        BPo = {'refPath': DST + '.' + NOMBRE}
        ok, have = T(BT + 'list_variables', {'blueprint': BPo})
        have = [(h['name'] if isinstance(h, dict) else str(h)) for h in (have or [])]
        if 'Morph' not in have:
            T(BT + 'add_variable', {'blueprint': BPo, 'name': 'Morph', 'type_name': 'name'})
        for n in ('Peso', 'Morph'):
            T(BT + 'set_variable_instance_editable', {'blueprint': BPo, 'variable_name': n, 'instance_editable': True})
        T(BT + 'compile_blueprint', {'blueprint': BPo})
        ok, cdo = T(BT + 'get_default_object', {'blueprint': BPo})
        ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
        sk = [rp(c) for c in (cs or []) if rp(c).endswith('SK_GEN_VARIABLE') or rp(c).endswith('.SK') or rp(c).endswith(':SK')]
        out['sk_tpl'] = sk[0][-60:] if sk else 'NO ENCONTRADO: ' + json.dumps([rp(c)[-40:] for c in (cs or [])])[:200]
        if sk:
            T(OT + 'set_properties', {'instance': {'refPath': sk[0]}, 'values': json.dumps({'skeletalMeshAsset': {'refPath': MALLA}})})
            T(OT + 'set_properties', {'instance': {'refPath': sk[0]}, 'values': json.dumps({'animationMode': 'AnimationSingleNode'})})
            T(OT + 'set_properties', {'instance': {'refPath': sk[0]}, 'values': json.dumps({'animationData': {'animToPlay': {'refPath': TOMA}, 'bSavedLooping': False, 'bSavedPlaying': False, 'savedPosition': T0, 'savedPlayRate': 1.0}})})
            out['tpl'] = json.dumps(T(OT + 'get_properties', {'instance': {'refPath': sk[0]}, 'properties': ['skeletalMeshAsset', 'skinnedAsset', 'animationMode', 'animationData']})[1])[:500]
        g = DST + '.' + NOMBRE + ':EventGraph'
        ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
        for n in (ns or []):
            T(BT + 'delete_node', {'node': {'refPath': rp(n)}})
        code = ('(event EventTick (DeltaSeconds)\n'
                '  (Components|SkeletalMesh|SetMorphTarget (Variables|Default|GetSK) (Variables|Default|GetMorph) (Variables|Default|GetPeso) false)\n'
                ')')
        n0 = len(LOG)
        ok, w = T(BT + 'write_graph_dsl', {'graph': {'refPath': g}, 'code': code})
        out['write'] = str(ok) + ' ' + ' | '.join(LOG[n0:n0 + 1])
        ok, ns = T(BT + 'find_nodes', {'graph': {'refPath': g}, 'title': ''})
        out['nodos'] = str(len(ns or []))
        ok, c = T(BT + 'compile_blueprint', {'blueprint': BPo})
        out['compile'] = str(c)[:300]
        ok, s = T(AS + 'save_assets', {'asset_paths': [DST]})
        out['save'] = str(s)
    except BaseException as e:
        out['fatal'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:5])
    return out
