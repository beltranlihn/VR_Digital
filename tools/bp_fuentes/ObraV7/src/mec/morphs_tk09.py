# TK-09 paso C · reimportar SK con morph targets (MEC, 2026-11-23). Para execute_tool_script; NO termina con `result = run()`.
# Correr SOLO despues de que el paso A o B (llamadas directas) dio 22 morphs en la prueba del panel.
# Un SK por corrida (SOLO = el paquete). Borra SK + Skeleton + tomas SOLO si nadie fuera de su carpeta los referencia.
# 🔴 Solo consulta assets que existen (una consulta a un asset inexistente aborta el script: trampa de TK-02).
# NO guarda: el guardado va aparte, con rutas explicitas.
import json

SOLO = 'ContenedorHUD'      # 'ContenedorHUD' (contenedor), 'ContenedorHUD2' (HUD2), 'PaletaDibujo', 'PanelInstr'
BORRAR = False              # primero en False: solo informa referencias; despues True
AT = 'editor_toolset.toolsets.asset.AssetTools.'
SK = 'editor_toolset.toolsets.skeletal_mesh.SkeletalMeshTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/'
DST = '/Game/SoulCharger/ObraV7/Modelos/'
CASOS = {   # clave: (carpeta, malla, morphs esperados)
    'ContenedorHUD': ('ContenedorHUD', 'SK_Contenedor_SC', 45),
    'ContenedorHUD2': ('ContenedorHUD', 'SK_HUD2_SC', 45),
    'PaletaDibujo': ('PaletaDibujo', 'SK_PaletteTerr4_SC', 14),
    'PanelInstr': ('PanelInstr', 'SK_PanelInstr_SC', 22),
    # sin morphs: se reimportan solo para que tomen las normales y tangentes del FBX (LEEME)
    'SensorBio': ('SensorBio', 'SK_Sensor4_SC', 0),
    'MandoR': ('MandoV2', 'SK_Mando2_R_SC', 0),
    'MandoL': ('MandoV2', 'SK_Mando2_L_SC', 0),
    'Portal': ('Portal', 'SK_Portal_SC', 0),
}
NOMBRES = {
    'SK_Contenedor_SC': ['cuerpo_%d' % i for i in range(20)] + ['gota%d_%d' % (k, i) for k in range(5) for i in range(5)],
    'SK_HUD2_SC': ['cuerpo_%d' % i for i in range(20)] + ['gota%d_%d' % (k, i) for k in range(5) for i in range(5)],
    'SK_PaletteTerr4_SC': ['plano_terrC', 'plano_terrB', 'plano_borr', 'plano_canal'] + ['plano_enc%d' % i for i in range(9)] + ['plano_rampa'],
    'SK_PanelInstr_SC': ['armado_%02d' % i for i in range(22)],
    'SK_Sensor4_SC': [], 'SK_Mando2_R_SC': [], 'SK_Mando2_L_SC': [], 'SK_Portal_SC': [],
}
ERRS = []

def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        ERRS.append(name.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None

def ref(path):
    return {'refPath': path + '.' + path.split('/')[-1]}

def take_name(asset):
    n = asset.split('/')[-1]
    take = n.split('_Rig_')[-1] if '_Rig_' in n else n.split('_Anim_')[-1]
    mesh = n.split('_Anim_')[0]
    if '_L_' in mesh + '_' and '_L_' not in take:
        parts = take.split('_')
        take = '_'.join(parts[:2] + ['L'] + parts[2:])
    return take

def run():
    try:
        pkg, mesh, esperados = CASOS[SOLO]
        folder = DST + pkg
        tomas_prefijo = 'A_' + mesh[3:-3]          # SK_Contenedor_SC -> A_Contenedor
        if mesh == 'SK_Mando2_R_SC': tomas_prefijo = 'A_Mando2'
        if mesh == 'SK_Mando2_L_SC': tomas_prefijo = 'A_Mando2_L'
        propios = [folder + '/' + mesh, folder + '/' + mesh + '_Skeleton']
        ok, lst = T(AT + 'find_assets', {'folder_path': folder, 'name': '', 'recursive': True})
        for a in (lst or []):
            nn = a.split('/')[-1]
            if nn.startswith(tomas_prefijo + '_') and not (mesh == 'SK_Mando2_R_SC' and nn.startswith('A_Mando2_L_')):
                propios.append(a)
        rep = {'propios': [], 'externos': {}}
        ok, ex = T(AT + 'exists', {'path': folder + '/' + mesh})
        if ex:   # la version de TK-02b, ANTES de borrar: slots y LOD para comparar (nota 3 de REV)
            rep['antes_slots'] = T(SK + 'get_material_slots', {'mesh': ref(folder + '/' + mesh)})[1]
            rep['antes_lod'] = T(OT + 'get_properties', {'instance': ref(folder + '/' + mesh), 'properties': ['LODInfo']})[1]
            rep['antes_mats'] = {}
            for s in (rep['antes_slots'] or []):
                rep['antes_mats'][s] = T(SK + 'get_material', {'mesh': ref(folder + '/' + mesh), 'slot_name': s})[1]
        for a in propios:
            ok, ex = T(AT + 'exists', {'path': a})
            if not ex: continue
            rep['propios'].append(a.split('/')[-1])
            ok, refs = T(AT + 'get_referencers', {'asset_path': a})
            ext = [r for r in (refs or []) if not str(r).startswith(folder + '/')]
            if ext: rep['externos'][a.split('/')[-1]] = ext
        if rep['externos'] or not BORRAR:
            rep['aviso'] = 'no se borro nada' + (' (hay referencias externas)' if rep['externos'] else ' (BORRAR=False)')
            return {'errores': ERRS[:10], 'rep': rep}
        for a in propios:
            ok, ex = T(AT + 'exists', {'path': a})
            if ex: T(AT + 'delete', {'path': a})
        ok, refs = T(SK + 'import_file', {'folder_path': folder, 'asset_name': mesh, 'source_file': SRC + pkg + '/' + mesh + '.fbx',
                                         'import_materials': False, 'import_textures': False,
                                         'import_animations': True, 'create_physics_asset': False})
        ok, lst = T(AT + 'find_assets', {'folder_path': folder, 'name': '', 'recursive': True})
        ren = []
        for a in (lst or []):
            n = a.split('/')[-1]
            if n.startswith(mesh + '_Anim_'):
                nuevo = folder + '/' + take_name(a)
                ok2, ex2 = T(AT + 'exists', {'path': nuevo})
                if not ex2:
                    ren.append([n, take_name(a), T(AT + 'move', {'path': a, 'new_path': nuevo})[0]])
        m = ref(folder + '/' + mesh)
        repuestos = []
        for s in rep.get('antes_mats') or {}:
            mat = rep['antes_mats'][s]
            if mat: repuestos.append([s, T(SK + 'set_material', {'mesh': m, 'slot_name': s, 'material': mat})[0]])
        rep['mats_repuestos'] = repuestos
        rep['despues_mats'] = {}
        for s in (T(SK + 'get_material_slots', {'mesh': m})[1] or []):
            rep['despues_mats'][s] = T(SK + 'get_material', {'mesh': m, 'slot_name': s})[1]
        morphs = T(SK + 'get_morph_target_names', {'mesh': m})[1] or []
        largos = {}
        for t in ('Armado', 'Desarmado', 'Gatillo'):
            p = folder + '/' + tomas_prefijo + '_' + t + '_SC'
            ok, ex = T(AT + 'exists', {'path': p})
            if ex:
                largos[t] = T(OT + 'get_properties', {'instance': ref(p), 'properties': ['SequenceLength']})[1]
        faltan = [x for x in NOMBRES[mesh] if x not in morphs]
        sobran = [x for x in morphs if x not in NOMBRES[mesh]]
        rep.update({'despues_slots': T(SK + 'get_material_slots', {'mesh': m})[1],
                    'despues_lod': T(OT + 'get_properties', {'instance': m, 'properties': ['LODInfo']})[1],
                    'morphs_faltan': faltan, 'morphs_sobran': sobran})
        rep.update({'import': ok, 'renombres': ren, 'morphs': len(morphs), 'esperados': esperados,
                    'bounds': T(SK + 'get_bounds', {'mesh': m})[1], 'tomas': largos,
                    'pasa': len(morphs) == esperados and not faltan and not sobran})
        T(AT + 'write_file', {'file_path': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/tk09_' + SOLO + '.json', 'content': json.dumps(rep, indent=1)})
        return {'errores': ERRS[:10], 'pasa': rep['pasa'], 'morphs': rep['morphs'], 'faltan': faltan[:5], 'sobran': sobran[:5],
                'slots_iguales': rep.get('antes_slots') == rep['despues_slots'], 'mats_iguales': rep.get('antes_mats') == rep['despues_mats'], 'lod_igual': rep.get('antes_lod') == rep['despues_lod'],
                'tomas': largos, 'renombres': len(ren), 'json': 'out/tk09_' + SOLO + '.json'}
    except BaseException as e:
        return {'errores': ERRS[:10] + ['run() :: ' + str(e)[:300]]}
