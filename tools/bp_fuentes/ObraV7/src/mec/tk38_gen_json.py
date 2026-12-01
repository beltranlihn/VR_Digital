# genera out/tk38_dsl.json (funciones + variables de BP_ObjetosLab_SC) desde tk38_objetos_lab.py, con IDS/GAT de argumentos (json)
import importlib.util, json, sys, re
spec = importlib.util.spec_from_file_location('t', 'tk38_objetos_lab.py'); m = importlib.util.module_from_spec(spec); m.execute_tool = None; spec.loader.exec_module(m)
if len(sys.argv) > 1: m.IDS.update(json.loads(open(sys.argv[1], encoding='utf-8').read()))
if len(sys.argv) > 2: m.GAT.update(json.loads(open(sys.argv[2], encoding='utf-8').read()))
v, o = m.variables()
F = m.funciones()
# el id de nodo de una variable pierde los guiones bajos (Pose0_0L -> GetPose00L), visto en el editor 16:10
F = [(n, re.sub(r'(Variables\|Default\|(?:Get|Set))([A-Za-z0-9_]+)', lambda q: q.group(1) + q.group(2).replace('_', ''), c), ps) for n, c, ps in F]
out = {'vars': v, 'objs': o, 'funcs': [[n, c, ps] for n, c, ps in F], 'ie': [n for e in range(3) for n in (['PoseFuente%d' % e, 'Base%d' % e, 'BaseLoc%d' % e] + ['Pose%d_%dR' % (e, k) for k in range(m.NCAND[e])] + ['Pose%d_%dL' % (e, k) for k in range(m.NCAND[e])] + ['Origen%d_%d' % (e, k) for k in range(m.NCAND[e])])]}
json.dump(out, open('../../out/tk38_dsl.json', 'w', encoding='utf-8'))
print('funciones', len(F), 'vars', len(v), 'objs', len(o), 'bytes', len(json.dumps(out)), 'desbalanceadas', [n for n, c, _ in F if c.count('(') != c.count(')')])
