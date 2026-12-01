import json
# cap_editor.py - capturas del viewport del EDITOR desde el asiento (en PIE, CaptureViewport tambien dibuja el mundo del editor:
# probado 2026-11-21, las lomas seguian visibles con DbgCut 1). Por cada paleta de PALS: Palette en el director (su Construction
# Script escribe la MPC) y una captura por vista. HIDE = ocultar Real y Mirror de las 10 lomas (cielo y agua solos) y devolverlas.
# Marcadores: __NAME__, __PALS__, __HIDE__, __VIEWS__. Escribe <NAME>_P<p>_<k>.txt en Saved/ClaudeScripts/EntornoLomas/cap/.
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
    for i in range(10):
        for c in ('Real', 'Mirror'):
            try:
                execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_Loma_SC_C_%d.%s' % (i, c)}, 'values': json.dumps({'bVisible': v})}))
            except BaseException:
                pass
def run():
    out = {'c0': canary(), 'ok': []}
    try:
        if HIDE:
            vis(False)
        for p in PALS:
            execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_EntornoLomas_SC_C_0'}, 'values': json.dumps({'Palette': p})}))
            for k, (x, y, z, yaw, pitch) in enumerate(VIEWS):
                xf = {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
                execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
                r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
                execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + '%s_P%d_%d.txt' % (NAME, p + 1, k), 'content': json.dumps(r)}))
                out['ok'].append([p, k])
    except BaseException as e:
        out['err'] = str(e)[:300]
    try:
        if HIDE:
            vis(True)
        execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_EntornoLomas_SC_C_0'}, 'values': json.dumps({'Palette': 0})}))
    except BaseException:
        pass
    out['c1'] = canary()
    return out
