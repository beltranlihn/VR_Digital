# reverso_importar.py (MAT) · BC de la paleta con el reverso lila (ART, import_cm/PaletaDibujo/reverso_lila/).
# El MCP no reimporta: se importa como textura NUEVA (T_PaletteTerr4_BC_Lila_SC) junto a la aprobada, se le copian los
# ajustes de la aprobada (sRGB, compresion, grupo, mips, filtro) y se apunta el parametro BCTex de M_PaletteTerr4_SC y de
# M_PaletteDomoV7_SC a la nueva. La aprobada queda intacta (vuelta atras = volver a apuntar BCTex). Sin recompile adentro:
# el recompile va aparte, leyendo el log.
import json
SRC = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/import_cm/PaletaDibujo/reverso_lila/T_PaletteTerr4_BC.png'
DIRT = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo'
VIEJA = DIRT + '/T_PaletteTerr4_BC.T_PaletteTerr4_BC'
NOM = 'T_PaletteTerr4_BC_Lila_SC'
MATS = ['/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteTerr4_SC.M_PaletteTerr4_SC',
        '/Game/SoulCharger/ObraV7/Materials/PaletaDibujo/M_PaletteDomoV7_SC.M_PaletteDomoV7_SC']
PROPS = ['SRGB', 'CompressionSettings', 'LODGroup', 'MipGenSettings', 'Filter', 'MaxTextureSize', 'CompressionQuality']
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
TT = 'editor_toolset.toolsets.texture.TextureTools.'
LOG = []
def T(n, p):
    try:
        return True, execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:160]); return False, None
def js(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except BaseException:
            return {}
    return v if v is not None else {}
def gp1(ref, k):
    d = js(T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': [k]})[1])
    return d[k] if k in d else None
def run():
    out = {}
    try:
        if T('EditorToolset.EditorAppToolset.IsPIERunning', {})[1] is not False:
            return {'err': 'PIE corriendo'}
        vieja = {}
        for k in PROPS:
            v = gp1(VIEJA, k)
            if v is not None:
                vieja[k] = v
        out['vieja'] = vieja
        if not T(AS + 'exists', {'path': DIRT + '/' + NOM})[1]:
            out['import'] = T(TT + 'import_file', {'folder_path': DIRT, 'asset_name': NOM, 'source_file': SRC})[0]
        NUEVA = DIRT + '/' + NOM + '.' + NOM
        for k, v in vieja.items():
            T(OT + 'set_properties', {'instance': {'refPath': NUEVA}, 'values': json.dumps({k: v})})
        nueva = {}
        for k in PROPS:
            v = gp1(NUEVA, k)
            if v is not None:
                nueva[k] = v
        out['nueva'] = nueva
        out['iguales'] = all(k in nueva and nueva[k] == vieja[k] for k in vieja)
        out['tam'] = [T(TT + 'get_size', {'texture': {'refPath': x}})[1] for x in (VIEJA, NUEVA)]
        apunto = {}
        for M in MATS:
            for e in js(T(MT + 'get_expressions', {'material_or_function': {'refPath': M}})[1]) or []:
                r = e['refPath']
                if 'TextureSampleParameter2D' not in r.split(':')[-1]:
                    continue
                if gp1(r, 'ParameterName') == 'BCTex':
                    T(OT + 'set_properties', {'instance': {'refPath': r}, 'values': json.dumps({'Texture': {'refPath': NUEVA}})})
                    apunto[M.split('.')[-1]] = str(gp1(r, 'Texture'))[-60:]
        out['BCTex'] = apunto
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:6]
    return {k: (v if isinstance(v, (str, int, float, bool)) or v is None else json.dumps(v)[:800]) for k, v in out.items()}
