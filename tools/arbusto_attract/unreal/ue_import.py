import json
# ue_import.py - (execute_tool_script) imports ONE asset of the bush test level. Placeholders: __KIND__ (pos | nrm | mesh), __NAME__.
# Idempotent: if the asset exists it only re-applies the settings. Never raises; returns text keys and simple values.
KIND = '__KIND__'
NAME = '__NAME__'
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/Arbustos/'
BASE = '/Game/SoulCharger/Mechanics/Arbustos'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
TT = 'editor_toolset.toolsets.texture.TextureTools.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
LOG = []


def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:200])
        return False, None


def S(ref, vals):
    return T(OT + 'set_properties', {'instance': {'refPath': ref}, 'values': json.dumps(vals)})[0]


def run():
    out = {}
    try:
        if KIND == 'mesh':
            folder, src = BASE + '/Meshes', SRC + NAME + '.fbx'
        else:
            folder, src = BASE + '/Textures', SRC + NAME + ('.exr' if KIND == 'pos' else '.png')
        path = folder + '/' + NAME
        ref = path + '.' + NAME
        ok, ex = T(AS + 'exists', {'path': path})
        if not ex:
            if KIND == 'mesh':
                ok, r = T(SM + 'import_file', {'folder_path': folder, 'asset_name': NAME, 'source_file': src,
                                               'import_materials': False, 'import_textures': False, 'combine_meshes': True})
            else:
                ok, r = T(TT + 'import_file', {'folder_path': folder, 'asset_name': NAME, 'source_file': src})
            out['import'] = str(ok)
        if KIND == 'pos':
            out['set'] = str(S(ref, {'CompressionSettings': 'TC_HDR_F32', 'SRGB': False, 'Filter': 'TF_Nearest',
                                     'MipGenSettings': 'TMGS_NoMipmaps', 'NeverStream': True}))
        elif KIND == 'nrm':
            out['set'] = str(S(ref, {'CompressionSettings': 'TC_VectorDisplacementmap', 'SRGB': False, 'Filter': 'TF_Nearest',
                                     'MipGenSettings': 'TMGS_NoMipmaps', 'NeverStream': True}))
        else:
            ok, slots = T(SM + 'get_material_slots', {'mesh': {'refPath': ref}})
            out['slots'] = json.dumps(slots)[:120]
            mi = BASE + '/Materials/MI_' + NAME[3:] + '.MI_' + NAME[3:]          # SM_ArbX_SC -> MI_ArbX_SC
            ok2, ex2 = T(AS + 'exists', {'path': mi.split('.')[0]})
            if ok and slots and ex2:
                s0 = slots[0] if isinstance(slots, list) else slots
                sn = s0.get('slotName', s0.get('name', '')) if isinstance(s0, dict) else str(s0)
                out['mat'] = str(T(SM + 'set_material', {'mesh': {'refPath': ref}, 'slot_name': sn, 'material': {'refPath': mi}})[0])
            ok, nv = T(SM + 'get_vertex_count', {'mesh': {'refPath': ref}})
            ok, nt = T(SM + 'get_triangle_count', {'mesh': {'refPath': ref}})
            ok, bb = T(SM + 'get_bounds', {'mesh': {'refPath': ref}})
            out['verts'] = str(nv); out['tris'] = str(nt); out['bounds'] = json.dumps(bb)[:200]
        T(AS + 'save_assets', {'asset_paths': [path]})
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = ' | '.join(LOG[:10])
    return out
