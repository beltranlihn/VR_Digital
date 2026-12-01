# capcfg.py NAME PALS(json) HIDE(json o "v1") POSES(json o "std") [SHOW(json)] -> escribe Saved/ClaudeScripts/EntornoLomas/capcfg.json, que lee
# el script de captura generico (cap_v2_file.py, pegado igual en cada execute_tool_script)
import json, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'VR_Test', 'Saved', 'ClaudeScripts', 'EntornoLomas')
STD = [["frente", 0, 0, 520, 0, -4], ["izquierda", 0, 0, 520, -70, -4], ["derecha", 0, 0, 520, 70, -4], ["atras", 0, 0, 520, 180, -4], ["abajo", 0, 0, 520, 0, -25]]
name, pals, hide, poses = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3], sys.argv[4]
if hide == "v1":
    hide = ['BP_Loma_SC_C_%d.%s' % (i, c) for i in range(10) for c in ('Real', 'Mirror', 'Tufts')] + ['BP_EntornoLomas_SC_C_0.Sky']
else:
    hide = json.loads(hide)
poses = STD if poses == "std" else json.loads(poses)
show = json.loads(sys.argv[5]) if len(sys.argv) > 5 else []
# los botones del panel quedan en el editor a z -500 m (PanelStart los ubica al dar Play): no salen en las fotos
json.dump({"name": name, "pals": pals, "hide": hide, "show": show, "views": poses}, open(os.path.join(D, 'capcfg.json'), 'w'))
print(name, len(hide), len(poses))
