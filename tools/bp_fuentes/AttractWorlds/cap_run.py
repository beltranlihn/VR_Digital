import json
# cap2.py - capturas desde el ojo de los niveles de Attracting (EyePos fijo). VIEWS = [[yaw, pitch], ...]; SKIP descartes antes de
# cada una (cada CaptureViewport avanza el mundo, gotcha 631). Escribe <NAME>_<k>.txt en AttractWorlds2/cap/.
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
NAME = 'v4a'
VIEWS = [[0,4],[60,12],[-70,-14],[180,8]]
SKIP = 1
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/AttractWorlds2/cap/'
def run():
    out = []
    try:
        k = 0
        for yaw, pitch in VIEWS:
            xf = {'location': {'x': 362700, 'y': 100000, 'z': 125}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
            for s in range(SKIP):
                execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
            r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
            execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + NAME + '_' + str(k) + '.txt', 'content': json.dumps(r)}))
            out.append(k)
            k += 1
        return {'ok': out}
    except BaseException as e:
        return {'err': str(e)[:300], 'ok': out}
