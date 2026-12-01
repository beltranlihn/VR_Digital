import json
# tex_paleta_m.py - MAT: lee y (MODE='corregir') pone T_PaletteTerr4_M en LINEAL conservando el ALFA (el canal del tamano).
# LEEME de PaletaDibujo: "_M: sRGB NO y una compresion que conserve el canal alfa" -> SRGB false + TC_Default (BC3/ASTC con
# alfa). NO TC_Masks: el LEEME pide conservar el alfa y Masks no lo garantiza en todas las plataformas.
# Nota: M_PaletteTerr4_SC muestrea MTex con SAMPLERTYPE_LinearColor y compilo sin errores en TK-04: si la textura estuviera
# en sRGB el compilador da "sampler type" como error -> lo mas probable es que YA sea lineal. Este script lo dice con el dato.
# Se pega entero en execute_tool_script (< 60 s, sin PIE). Nunca levanta.
MODE = 'leer'
T_ = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/T_PaletteTerr4_M.T_PaletteTerr4_M'
PROPS = ['SRGB', 'CompressionSettings', 'MipGenSettings', 'Filter']
def G(ref, props):
    try:
        v = execute_tool('editor_toolset.toolsets.object.ObjectTools.get_properties', json.dumps({'instance': {'refPath': ref}, 'properties': props}))['returnValue']
        return json.loads(v) if isinstance(v, str) else json.loads(json.dumps(v))
    except BaseException as e:
        return {'err': str(e)[:200]}
def run():
    out = {'antes': G(T_, PROPS)}
    if MODE == 'corregir':
        a = out['antes']
        cambios = {}
        if 'SRGB' in a and a['SRGB'] is not False:
            cambios['SRGB'] = False
        if 'CompressionSettings' in a and a['CompressionSettings'] != 'TC_Default':
            cambios['CompressionSettings'] = 'TC_Default'
        out['cambios'] = cambios
        if cambios:
            try:
                execute_tool('editor_toolset.toolsets.object.ObjectTools.set_properties', json.dumps({'instance': {'refPath': T_}, 'values': json.dumps(cambios)}))
                out['despues'] = G(T_, PROPS)
            except BaseException as e:
                out['err'] = str(e)[:200]
    return out
