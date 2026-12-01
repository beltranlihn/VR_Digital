import json
# cap_pie.py - captura en PIE desde el asiento (cap_lomas.py + canario + valores en el actor del mundo de PIE antes de capturar).
# Marcadores: __NAME__, __VIEWS__ ([[x,y,z,yaw,pitch],...]). Escribe <NAME>_<k>.txt en Saved/ClaudeScripts/EntornoLomas/cap/.
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
NAME = '__NAME__'
VIEWS = __VIEWS__
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/cap/'
def canary():
    try:
        return len(execute_tool('editor_toolset.toolsets.scene.SceneTools.find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue'] or [])
    except BaseException:
        return -1
def run():
    out = {'c0': canary(), 'ok': []}
    try:
        k = 0
        for x, y, z, yaw, pitch in VIEWS:
            xf = {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
            execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
            r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
            execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + NAME + '_' + str(k) + '.txt', 'content': json.dumps(r)}))
            out['ok'].append(k)
            k += 1
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['c1'] = canary()
    return out
