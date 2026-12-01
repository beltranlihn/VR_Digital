import json
# cap_v2.py - capturas v2 desde el ojo (0, 0, 520) en el viewport del editor. Marcadores: __NAME__, __PALS__ (lista o []: no
# toca la paleta), __HIDE__ (lista de refPath de componentes a ocultar durante la captura y devolver despues), __VIEWS__
# ([[sufijo, x, y, z, yaw, pitch], ...]). Escribe <NAME>_<sufijo>[_P<p>].txt en Saved/ClaudeScripts/EntornoLomas/cap/.
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
L = '/Game/SoulCharger/EntornoLomas/Maps/Test_EntornoLomas.Test_EntornoLomas:PersistentLevel.'
NAME = '__NAME__'
PALS = __PALS__
HIDE = __HIDE__
VIEWS = __VIEWS__
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/cap/'
def canary():
    try:
        return len(execute_tool('editor_toolset.toolsets.scene.SceneTools.find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue'] or [])
    except BaseException:
        return -1
def vis(v):
    for c in HIDE:
        try:
            execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + c}, 'values': json.dumps({'bVisible': v})}))
        except BaseException:
            pass
def shoot(suf):
    for nm, x, y, z, yaw, pitch in VIEWS:
        xf = {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
        execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
        r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
        execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + NAME + '_' + nm + suf + '.txt', 'content': json.dumps(r)}))
def run():
    out = {'c0': canary()}
    try:
        vis(False)
        if PALS:
            for p in PALS:
                execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_EntornoLomas_SC_C_0'}, 'values': json.dumps({'Palette': p})}))
                shoot('_P%d' % (p + 1))
        else:
            shoot('')
        out['ok'] = 1
    except BaseException as e:
        out['err'] = str(e)[:300]
    try:
        vis(True)
        if PALS:
            execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_EntornoLomas_SC_C_0'}, 'values': json.dumps({'Palette': 0})}))
    except BaseException:
        pass
    out['c1'] = canary()
    return out
