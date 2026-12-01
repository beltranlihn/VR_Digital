import json
# ref_cap.py - captura de referencia: busca el PlayerStart, captura desde ahi (ojo +EYEZ) con varios yaw/pitch.
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
NAME = 'breath'
VIEWS = [[0,0],[0,-12],[60,0],[-60,0]]
EYEZ = 40
DIR = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/AttractWorlds/ref/'
def run():
    out = {}
    try:
        acts = execute_tool(ST + 'find_actors', json.dumps({'name': 'PlayerStart', 'tag': '', 'collision_channels': []}))['returnValue']
        out['found'] = str(acts)[:200]
        a = acts[0] if isinstance(acts, list) else acts
        t = execute_tool(ST + 'get_actor_transform', json.dumps({'actor': a}))['returnValue']
        loc = t['location']
        out['loc'] = loc
        k = 0
        for yaw, pitch in VIEWS:
            xf = {'location': {'x': loc['x'], 'y': loc['y'], 'z': loc['z'] + EYEZ}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
            for s in range(3):
                execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
            r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
            execute_tool(AS + 'write_file', json.dumps({'file_path': DIR + NAME + '_' + str(k) + '.txt', 'content': json.dumps(r)}))
            k += 1
        out['n'] = k
        return out
    except BaseException as e:
        out['err'] = str(e)[:300]
        return out
