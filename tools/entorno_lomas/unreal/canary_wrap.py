# canary_wrap.py <script.py> <out_name> -> imprime el script con run() envuelto: canario de actores antes/despues + resultado a out/<out_name>.json
import sys
s = open(sys.argv[1], encoding="utf-8").read()
s = s.replace("def run():", "def _run():", 1)
s += '''
def _canary():
    try:
        a = execute_tool('editor_toolset.toolsets.scene.SceneTools.find_actors', json.dumps({'name': '', 'tag': '', 'collision_channels': []}))['returnValue']
        return len(a or [])
    except BaseException:
        return -1
def run():
    out = {}
    try:
        out['canary0'] = _canary()
        out['res'] = _run()
        out['canary1'] = _canary()
    except BaseException as e:
        out['err'] = str(e)[:300]
    try:
        execute_tool('editor_toolset.toolsets.asset.AssetTools.write_file', json.dumps({'file_path': 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/EntornoLomas/out/%s.json', 'content': json.dumps(out)}))
    except BaseException:
        pass
    return out
''' % sys.argv[2]
print(s)
