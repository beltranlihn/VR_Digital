import json
# upd_customs.py - actualiza SOLO el codigo de los Custom de un material desde su spec (sin tocar parametros ni conexiones).
WHICH = '__WHICH__'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
D = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/AttractWorlds/'
def run():
    try:
        sp = json.loads(execute_tool(AS + 'read_file', json.dumps({'file_path': D + 'spec_' + WHICH + '.json'}))['returnValue'])
        M = {'refPath': '/Game/SoulCharger/Mechanics/Harp/Materials/' + WHICH + '.' + WHICH}
        code = dict((c['desc'], c['code']) for c in sp['customs'])
        n = 0
        for e in execute_tool(MT + 'get_expressions', json.dumps({'material_or_function': M}))['returnValue']:
            r = e['refPath']
            if 'Custom' in r.split(':')[-1]:
                v = json.loads(execute_tool(OT + 'get_properties', json.dumps({'instance': {'refPath': r}, 'properties': ['Description']}))['returnValue'])
                if v['Description'] in code:
                    execute_tool(OT + 'set_properties', json.dumps({'instance': {'refPath': r}, 'values': json.dumps({'Code': code[v['Description']]})}))
                    n += 1
        execute_tool(MT + 'recompile', json.dumps({'material_or_function': M}))
        execute_tool(AS + 'save_assets', json.dumps({'asset_paths': ['/Game/SoulCharger/Mechanics/Harp/Materials/' + WHICH]}))
        return {'actualizados': n}
    except BaseException as e:
        return {'err': str(e)[:300]}
