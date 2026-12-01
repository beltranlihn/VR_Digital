import json
# cap_lomas.py - copia de tools/alma_lab/unreal/cap_almalab.py: capturas desde el ojo del asiento (copia de AttractWorlds/cap2.py). Script de execute_tool_script.
# Reemplazar __NAME__, __SKIP__ y __VIEWS__ ([[x,y,z,yaw,pitch], ...]); escribe <NAME>_<k>.txt en Saved/ClaudeScripts/EntornoLomas/cap/
# (decode_cap.py lo pasa a PNG). Cada CaptureViewport avanza el mundo (gotcha 631).
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
NAME = '__NAME__'
VIEWS = __VIEWS__
SKIP = __SKIP__
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/cap/'
def run():
    out = []
    try:
        k = 0
        for x, y, z, yaw, pitch in VIEWS:
            xf = {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
            for s in range(SKIP):
                execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
            r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
            execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + NAME + '_' + str(k) + '.txt', 'content': json.dumps(r)}))
            out.append(k)
            k += 1
        return {'ok': out}
    except BaseException as e:
        return {'err': str(e)[:300], 'ok': out}
