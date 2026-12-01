# cap_editor.py - plantilla para execute_tool_script: fija la SIMULACION de respiracion (defaults del material, solo
# para capturas), captura el viewport desde el ojo del usuario y de cerca, y escribe los PNG en base64 a Saved/.
# (1.0, 0.0, 0.0, 0.25, 6.0, "reposo", 1, 0) = (SimEnable, SimSigned, SimOn, Motion, GradPhase, nombre, nframes, dt)
import json, time
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
EA = 'EditorToolset.EditorAppToolset.'
M = '/Game/SoulCharger/MetaballMesh/Materials/M_BreathBlobMesh_SC.M_BreathBlobMesh_SC'
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/metaball_opt/cap/'
ST = (1.0, 0.0, 0.0, 0.25, 6.0, "reposo", 1, 0)
def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        return 'ERR ' + str(e)[:200]
def run():
    o = {}
    try:
        if T(EA + 'IsPIERunning', {}):
            return {'err': 'PIE'}
        ex = T(MT + 'get_expressions', {'material_or_function': {'refPath': M}})
        byn = {}
        for e in ex:
            r = e['refPath']
            if 'ScalarParameter' in r:
                v = T(OT + 'get_properties', {'instance': {'refPath': r}, 'properties': ['ParameterName']})
                try:
                    byn[json.loads(v)['ParameterName']] = r
                except BaseException:
                    pass
        for n, val in zip(['SimEnable', 'SimSigned', 'SimOn', 'Motion', 'GradPhase'], ST[:5]):
            T(OT + 'set_properties', {'instance': {'refPath': byn[n]}, 'values': json.dumps({'DefaultValue': val})})
        T(MT + 'recompile', {'material_or_function': {'refPath': M}})
        time.sleep(3)
        views = [('ojo', {'location': {'x': 0, 'y': 0, 'z': 157.18}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}),
                 ('cerca', {'location': {'x': 170, 'y': 0, 'z': 157.18}, 'rotation': {'pitch': 0, 'yaw': 0, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}})]
        for vn, xf in views:
            for s in range(3):
                T(EA + 'CaptureViewport', {'captureTransform': xf, 'annotations': [], 'bShowUI': False})
            for k in range(ST[6]):
                r = T(EA + 'CaptureViewport', {'captureTransform': xf, 'annotations': [], 'bShowUI': False})
                T(AS + 'write_file', {'file_path': D + ST[5] + '_' + vn + '_' + str(k) + '.txt', 'content': json.dumps(r) if not isinstance(r, str) else r})
                if ST[7] > 0:
                    time.sleep(ST[7])
        o['ok'] = 1
        return o
    except BaseException as e:
        o['err'] = str(e)[:300]
        return o
