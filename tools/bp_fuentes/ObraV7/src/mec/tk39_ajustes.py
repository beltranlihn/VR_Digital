# tk39_ajustes.py (MEC 21:05) · TK-39: ajustes que dependen de lo que diga Beltran. NO termina con result=run(). Neutro, sin PIE,
# un asset por corrida, < 30 s. NO toca materiales de MAT (M_*): solo crea/edita MI hijas en ObraV7 y valores de BP de MEC.
#  'leer'      : parametros escalares/vectoriales de M_PaletteTerr4_SC, M_Mando2_SC y MI_Mando2_SC (los que ya estan en MIs; los del
#                material base con MaterialTools si existe) + AnimRate/KeyLift/HoverLift del arte V7 y armarDur de su BPC -> out/tk39_ajustes_leer.json.
#  'mi_paleta' : (saturacion de las teclas) crea MI_PaletteTerr4_V7_SC (hija de M_PaletteTerr4_SC) con PARAM = VALOR. Despues,
#                tk39_arte_fases.py fase 'apply' con MAT = la MI nueva (vaciar V7PalApply antes: tk39_escribir no sirve aqui, es otro BP).
#  'mi_perla'  : (intensidad del tinte de la perla, hoy M.r * 0,55) crea MI_Mando2Perla_SC (hija de MI_Mando2_SC) con PARAM = VALOR y
#                la pone en Punta y PrevPunta del lab. ⚠ Si el 0,55 NO es parametro del material (ver 'leer'), lo tiene que exponer MAT.
#  'valor'     : un valor de BP de MEC: CAMPO en ('AnimRate', 'KeyLift', 'HoverLift') del CDO del arte V7, o 'armarDur' del BPC Armado
#                de su plantilla (teclas +0,25 s tarde: armarDur 1,5 -> 1,25, o AnimRate 14 -> ~20 para que suban antes).
import json, time
FASE = 'leer'
PARAM = ''
VALOR = 0.0
CAMPO = 'AnimRate'
BT = 'editor_toolset.toolsets.blueprint.BlueprintTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
AC = 'editor_toolset.toolsets.actor.ActorTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SC = 'editor_toolset.toolsets.scene.SceneTools.'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'
NEUTRO = '/Game/SoulCharger/Shared/QuestController/Test_QuestCtrl'
ABP = '/Game/SoulCharger/ObraV7/Blueprints/BP_DrawPaletteV7_SC.BP_DrawPaletteV7_SC'
LBP = '/Game/SoulCharger/ObraV7/Blueprints/BP_ObjetosLab_SC.BP_ObjetosLab_SC'
MPAL = '/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteTerr4_SC.M_PaletteTerr4_SC'
MMAN = '/Game/SoulCharger/ObraV7/Materials/MandoV2/M_Mando2_SC.M_Mando2_SC'
MIMAN = '/Game/SoulCharger/ObraV7/Materials/MandoV2/MI_Mando2_SC.MI_Mando2_SC'
NUEVA_PAL = ('/Game/SoulCharger/ObraV7/Materials/PaletaDibujo', 'MI_PaletteTerr4_V7_SC')
NUEVA_PERLA = ('/Game/SoulCharger/ObraV7/Materials/MandoV2', 'MI_Mando2Perla_SC')
LOG = []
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
def leer():
    out = {}
    for m in (MPAL, MMAN):
        for tn in ('list_parameters', 'get_parameters', 'get_material_parameters'):
            ok, r = T(MT + tn, {'material': {'refPath': m}})
            if ok: out[m.split('.')[-1] + '/' + tn] = r; break
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': MIMAN}, 'properties': ['scalarParameterValues', 'vectorParameterValues']}); out['MI_Mando2_SC'] = g
    ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': ABP}})
    ok, g = T(OT + 'get_properties', {'instance': {'refPath': rp(cdo)}, 'properties': ['AnimRate', 'KeyLift', 'HoverLift']}); out['arte'] = g
    ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
    arm = [rp(c) for c in (cs or []) if 'Armado' in rp(c)]
    if arm:
        ok, g = T(OT + 'get_properties', {'instance': {'refPath': arm[0]}, 'properties': ['armarDur', 'desarmarDur']}); out['armado'] = g
    T(AS + 'write_file', {'file_path': O + 'tk39_ajustes_leer.json', 'content': json.dumps(out, indent=1, default=str)})
    return out
def mi(carpeta, nombre, padre):
    ruta = carpeta + '/' + nombre
    ok, ex = T(AS + 'exists', {'path': ruta})
    if not ex:
        for tn, args in (('create_material_instance', {'folder_path': carpeta, 'asset_name': nombre, 'parent': {'refPath': padre}}),
                         ('create_instance', {'folder_path': carpeta, 'asset_name': nombre, 'parent_material': {'refPath': padre}})):
            ok, r = T(MT + tn, args)
            if ok: break
        if not ok: return None
    return ruta + '.' + nombre
def poner(mi_ref, param, valor):
    for tn, args in (('set_scalar_parameter', {'material_instance': {'refPath': mi_ref}, 'parameter_name': param, 'value': valor}),
                     ('set_scalar_parameter_value', {'material_instance': {'refPath': mi_ref}, 'parameter_name': param, 'value': valor})):
        ok, _ = T(MT + tn, args)
        if ok: return True
    return False
def run():
    return plano(_run())
def _run():
    t0 = time.time()
    try:
        ok, cur = T(SC + 'get_current_level', {}); ok2, pie = T('EditorToolset.EditorAppToolset.IsPIERunning', {})
        if str(cur) != NEUTRO or pie is not False: return {'err': 'no neutro o PIE', 'cur': str(cur)}
        if FASE == 'leer': r = leer()
        elif FASE in ('mi_paleta', 'mi_perla'):
            if not PARAM: return {'err': 'PARAM vacio: sale de la fase leer'}
            carpeta, nombre = NUEVA_PAL if FASE == 'mi_paleta' else NUEVA_PERLA
            ref = mi(carpeta, nombre, MPAL if FASE == 'mi_paleta' else MIMAN)
            if not ref: return {'err': 'no se pudo crear la MI (herramienta de MaterialTools?)', 'log': LOG[:4]}
            r = {'mi': ref, 'puesto': poner(ref, PARAM, VALOR)}
            r['saved'] = T(AS + 'save_assets', {'asset_paths': [ref.split('.')[0]]})[0]
            if FASE == 'mi_perla':
                ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': LBP}})
                ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
                for c in [rp(x) for x in (cs or []) if 'Punta' in rp(x)]:
                    T(OT + 'set_properties', {'instance': {'refPath': c}, 'values': json.dumps({'overrideMaterials': [{'refPath': ref}]})})
                T(BT + 'compile_blueprint', {'blueprint': {'refPath': LBP}})
                r['nota'] = 'MI en Punta y PrevPunta del lab: compilar mirando el log y guardar BP_ObjetosLab_SC (otro asset: corrida aparte)'
        elif FASE == 'valor':
            ok, cdo = T(BT + 'get_default_object', {'blueprint': {'refPath': ABP}})
            if CAMPO == 'armarDur':
                ok, cs = T(AC + 'get_components', {'actor': {'refPath': rp(cdo)}})
                dest = [rp(c) for c in (cs or []) if 'Armado' in rp(c)][0]
            else: dest = rp(cdo)
            T(OT + 'set_properties', {'instance': {'refPath': dest}, 'values': json.dumps({CAMPO: VALOR})})
            ok, g = T(OT + 'get_properties', {'instance': {'refPath': dest}, 'properties': [CAMPO]}); r = {'leido': g}
            T(BT + 'compile_blueprint', {'blueprint': {'refPath': ABP}})
            r['saved'] = T(AS + 'save_assets', {'asset_paths': ['/Game/SoulCharger/ObraV7/Blueprints/BP_DrawPaletteV7_SC']})[0]
        else: r = {'err': 'FASE'}
        r['fase'] = FASE; r['seg'] = round(time.time() - t0, 1); r['log'] = LOG[:6]
        return r
    except BaseException as ex:
        return {'fatal': str(ex)[:300], 'log': LOG[:5]}
