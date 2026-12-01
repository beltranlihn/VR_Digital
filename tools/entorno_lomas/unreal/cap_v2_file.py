import json
# cap_v2_file.py - captura generica v2: lee Saved/ClaudeScripts/EntornoLomas/capcfg.json (lo escribe capcfg.py) y se pega TAL CUAL en
# execute_tool_script. cfg = {name, pals ([] = no toca la paleta), hide (componentes a ocultar y devolver), show (componentes a
# mostrar y volver a ocultar), views ([[sufijo, x, y, z, yaw, pitch]...]), set ([[actor, {prop: valor}], ...] opcional, se aplica
# antes y no se revierte)}. Escribe cap/<name>_<sufijo>[_P#].txt. Paleta de vuelta a 0 al final. Canario de actores.
EA = 'EditorToolset.EditorAppToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
L = '/Game/SoulCharger/EntornoLomas/Maps/Test_EntornoLomas.Test_EntornoLomas:PersistentLevel.'
B = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/'
def canary():
    try:
        return len(execute_tool('editor_toolset.toolsets.scene.SceneTools.find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue'] or [])
    except BaseException:
        return -1
def setv(lst, v):
    for c in lst:
        try:
            execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + c}, 'values': json.dumps({'bVisible': v})}))
        except BaseException:
            pass
def shoot(cfg, suf):
    for nm, x, y, z, yaw, pitch in cfg['views']:
        xf = {'location': {'x': x, 'y': y, 'z': z}, 'rotation': {'pitch': pitch, 'yaw': yaw, 'roll': 0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
        execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))
        r = execute_tool(EA + 'CaptureViewport', json.dumps({'captureTransform': xf, 'annotations': [], 'bShowUI': False}))['returnValue']
        execute_tool(AS + 'write_file', json.dumps({'file_path': B + 'cap/' + cfg['name'] + '_' + nm + suf + '.txt', 'content': json.dumps(r)}))
def run():
    out = {'c0': canary()}
    cfg = None
    try:
        cfg = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': B + 'capcfg.json'}))['returnValue'])
        for a, vals in cfg.get('set', []):
            execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + a}, 'values': json.dumps(vals)}))
        setv(cfg['hide'], False)
        setv(cfg.get('show', []), True)
        if cfg['pals']:
            for p in cfg['pals']:
                execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_EntornoLomas_SC_C_0'}, 'values': json.dumps({'Palette': p})}))
                shoot(cfg, '_P%d' % (p + 1))
        else:
            shoot(cfg, '')
        out['ok'] = 1
    except BaseException as e:
        out['err'] = str(e)[:300]
    try:
        if cfg:
            setv(cfg['hide'], True)
            setv(cfg.get('show', []), False)
            if cfg['pals']:
                execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': L + 'BP_EntornoLomas_SC_C_0'}, 'values': json.dumps({'Palette': 0})}))
    except BaseException:
        pass
    out['c1'] = canary()
    return out
