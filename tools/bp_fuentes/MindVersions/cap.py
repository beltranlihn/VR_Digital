import json
# cap.py - captura el viewport (Simulate) desde los ojos y escribe el base64 en Saved/ClaudeScripts/MindVersions/<NAME>_k.txt.
# Cada CaptureViewport avanza el mundo ~0,12 s: SKIP capturas descartadas entre las que se guardan (gotcha 631).
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
NAME = '__NAME__'
KEEP = __KEEP__
SKIP = __SKIP__
PITCH = __PITCH__
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/MindVersions/'
def run():
    out = []
    try:
        xf = {'location': {'x': -20, 'y': 0, 'z': 122}, 'rotation': {'pitch': PITCH, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
        for k in range(KEEP):
            for s in range(SKIP):
                execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
            r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
            execute_tool(AS + 'write_file', json.dumps({'path': DIR + NAME + '_' + str(k) + '.txt', 'content': json.dumps(r)}))
            out.append(k)
        return {'ok': out}
    except BaseException as e:
        return {'err': str(e)[:300], 'ok': out}
