# V7-101 (2a parte) · renombra las AnimSequence importadas y mide cada malla contra el LEEME.
# Para execute_tool_script (plantilla safe_script.py). NO termina con `result = run()`. NO guarda.
# 🔴 Solo consulta assets que salen de find_assets + exists (un asset inexistente aborta el script: trampa de TK-02).
# Resultado completo a ObraV7/out/v7101_medidas_cm.json; al MCP vuelve un resumen corto.
import json

AT = 'editor_toolset.toolsets.asset.AssetTools.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
SK = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
DST = '/Game/SoulCharger/ObraV7/Modelos/'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/v7101_medidas_cm.json'
PKGS = ['SensorBio', 'MandoV2', 'PaletaDibujo', 'ContenedorHUD', 'Portal', 'PanelInstr']
RENOMBRAR = True
ERRS = []

def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        ERRS.append(name.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None

def ref(path):
    return {'refPath': path + '.' + path.split('/')[-1]}

def take_name(asset):
    # 'SK_Mando2_L_SC_Anim_SK_Mando2_L_SC_Rig_A_Mando2_Armado_SC' -> 'A_Mando2_L_Armado_SC'
    n = asset.split('/')[-1]
    take = n.split('_Rig_')[-1] if '_Rig_' in n else n.split('_Anim_')[-1]
    mesh = n.split('_Anim_')[0]
    if '_L_' in mesh + '_' and '_L_' not in take:
        parts = take.split('_')          # A, Mando2, Armado, SC -> A, Mando2, L, Armado, SC
        take = '_'.join(parts[:2] + ['L'] + parts[2:])
    return take

def run():
    try:
        rep = {'renombres': [], 'mallas': {}}
        for pkg in PKGS:
            folder = DST + pkg
            ok, lst = T(AT + 'find_assets', {'folder_path': folder, 'name': '', 'recursive': True})
            for a in (lst or []):
                ok, ex = T(AT + 'exists', {'path': a})
                if not ex: continue
                cls = T(AT + 'get_asset_class', {'asset_path': a})[1]
                cls = str(cls)
                n = a.split('/')[-1]
                if 'AnimSequence' in cls and '_Anim_' in n and RENOMBRAR:
                    nuevo = folder + '/' + take_name(a)
                    ok2, ex2 = T(AT + 'exists', {'path': nuevo})
                    if ex2:
                        rep['renombres'].append([n, 'DESTINO YA EXISTE: ' + nuevo]); continue
                    rep['renombres'].append([n, nuevo, T(AT + 'move', {'path': a, 'new_path': nuevo})[0]])
                elif 'StaticMesh' in cls and '_Piezas_SC_' in n and RENOMBRAR:
                    # 'SM_Contenedor_Piezas_SC_SM_Contenedor_Aro_Est' -> 'SM_Contenedor_Aro_Est'
                    nuevo = folder + '/' + n.split('_Piezas_SC_')[-1]
                    ok2, ex2 = T(AT + 'exists', {'path': nuevo})
                    if ex2:
                        rep['renombres'].append([n, 'DESTINO YA EXISTE: ' + nuevo]); continue
                    rep['renombres'].append([n, nuevo, T(AT + 'move', {'path': a, 'new_path': nuevo})[0]])
                elif 'SkeletalMesh' in cls:
                    m = ref(a)
                    rep['mallas'][n] = {'tipo': 'SK',
                                        'bounds': T(SK + 'get_bounds', {'mesh': m})[1],
                                        'verts': T(SK + 'get_vertex_count', {'mesh': m})[1],
                                        'secciones': T(SK + 'get_section_count', {'mesh': m})[1],
                                        'huesos': T(SK + 'get_bone_names', {'mesh': m})[1],
                                        'morphs': T(SK + 'get_morph_target_names', {'mesh': m})[1],
                                        'slots': T(SK + 'get_material_slots', {'mesh': m})[1]}
                elif 'StaticMesh' in cls:
                    m = ref(a)
                    rep['mallas'][n] = {'tipo': 'SM',
                                        'tris': T(SM + 'get_triangle_count', {'mesh': m})[1],
                                        'bounds': T(SM + 'get_bounds', {'mesh': m})[1],
                                        'slots': T(SM + 'get_material_slots', {'mesh': m})[1]}
        T(AT + 'write_file', {'file_path': OUT, 'content': json.dumps(rep, indent=1)})
        corto = {}
        for k, v in rep['mallas'].items():
            if v['tipo'] == 'SM':
                b = v['bounds'] or {}
                mn, mx = b.get('min'), b.get('max')
                size = [round(mx[c] - mn[c], 1) for c in ('x', 'y', 'z')] if mn and mx else None
                corto[k] = [v['tris'], size]
            else:
                b = v['bounds'] or {}
                e = b.get('boxExtent')
                corto[k] = [v['verts'], [round(2 * e[c], 1) for c in ('x', 'y', 'z')] if e else None,
                            len(v['morphs'] or []), len(v['huesos'] or [])]
        return {'errores': ERRS[:10], 'renombres': len(rep['renombres']), 'mallas': corto}
    except BaseException as e:
        return {'errores': ERRS[:10] + ['run() :: ' + str(e)[:300]]}
