import json
# tk51_rt.py (MAT, TK-51c) · crea RT_AmebaSkeleton_SC (LEEME de MindClaro §9.1): 89 x 15, RTF_RGBA32f, sin mips, Clamp, Nearest,
# sRGB no. El MCP no tiene "crear render target": se DUPLICA un TextureRenderTarget2D que ya este en el proyecto (el primero que
# aparezca bajo /Game/SoulCharger) y se le ponen las propiedades; despues se releen. Idempotente: si ya existe, solo ajusta.
# Correr ANTES de tk51_claro_aplicar.py MODE='masters' (M_Ameba_SC / M_AmebaMotes_SC lo referencian). Guardar con save_assets.
DST = '/Game/SoulCharger/ObraV7/Materials/MindClaro/RT_AmebaSkeleton_SC'
PROPS = {'SizeX': 89, 'SizeY': 15, 'RenderTargetFormat': 'RTF_RGBA32f', 'bAutoGenerateMips': False, 'AddressX': 'TA_Clamp',
         'AddressY': 'TA_Clamp', 'Filter': 'TF_Nearest', 'ClearColor': {'r': 0.0, 'g': 0.0, 'b': 0.0, 'a': 1.0}}
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return False, None
def run():
    out = {}
    try:
        if T('EditorToolset.EditorAppToolset.IsPIERunning', {})[1] is not False:
            return {'err': 'PIE'}
        if not T(AS + 'exists', {'path': DST})[1]:
            ok, found = T(AS + 'find_assets', {'folder_path': '/Game/SoulCharger', 'name': '', 'asset_type': 'TextureRenderTarget2D', 'recursive': True})
            found = found if isinstance(found, list) else []
            out['fuente'] = found[0] if found else None
            if not found:
                return {'err': 'no hay ningun TextureRenderTarget2D para duplicar', 'log': json.dumps(LOG[:4])}
            out['dup'] = T(AS + 'duplicate', {'path': found[0], 'new_path': DST})[0]
        R = DST + '.' + DST.rsplit('/', 1)[1]
        for k, v in PROPS.items():
            T(OT + 'set_properties', {'instance': {'refPath': R}, 'values': json.dumps({k: v})})
        ok, g = T(OT + 'get_properties', {'instance': {'refPath': R}, 'properties': list(PROPS.keys()) + ['SRGB']})
        out['leido'] = g
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = json.dumps(LOG[:6])
    return {k: (v if isinstance(v, (str, int, float, bool)) or v is None else json.dumps(v)[:900]) for k, v in out.items()}
