# build_tk10.py (INT, 2026-11-23): genera los scripts MCP de TK-10 (uno por fase) en ./jobs/. Correr: python build_tk10.py
import json, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
spec = importlib.util.spec_from_file_location('p', os.path.join(ROOT, 'tools', 'unreal', 'partitura_v7_def.py'))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
PV7 = [e for e in m.P_V7 if e[0] != 'Hall2_LuzDur']          # REV F-2
VARS = [[n, ('a' if t != 'f' else 'f'), c] for (n, t, v, c, d) in PV7]
VALS = {n: v for (n, t, v, c, d) in PV7}
os.makedirs(os.path.join(HERE, 'jobs'), exist_ok=True)
O = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/'

HDR = open(os.path.join(HERE, 'job_header.txt'), encoding='utf-8').read().replace('__O__', O)


def job(name, body, **subs):
    src = HDR + body
    for k, v in subs.items():
        src = src.replace('__' + k + '__', v)
    compile(src, name, 'exec')
    open(os.path.join(HERE, 'jobs', name + '.py'), 'w', encoding='utf-8').write(src)


BODIES = {}
for f in ['V7EnterIntro', 'V7EnterReturn', 'V7EnterExit', 'V7Door', 'V7TickDoors', 'V7HallTick', 'V7Boot', 'V7PortalFinal']:
    BODIES[f] = open(os.path.join(HERE, 'hija_%s.dsl' % f), encoding='utf-8').read()
FUNCS = [('V7EnterIntro', []), ('V7EnterReturn', []), ('V7EnterExit', []), ('V7Boot', []), ('V7PortalFinal', []), ('V7PortalOcultar', []),
         ('V7Door', [('East', 'bool'), ('Open', 'float')]), ('V7TickDoors', [('DT', 'float')]), ('V7HallTick', [('DT', 'float')]),
         ('V7Hall2Puerta', [('A', 'float')]), ('V7Hall2Ola', [('T0', 'float')]), ('V7PortalArmar', [('TP', 'obj')])]
OBJV = [('PartituraV7', '/Game/SoulCharger/ObraV7/Partitura/BP_PartituraV7_SC.BP_PartituraV7_SC_C')] + \
       [(n, '/Script/Engine.Actor') for n in ['Hall2', 'Portal', 'TpPortal', 'TpPortalWalk', 'TpPortalFinal', 'TpPortalFinalWalk']]
PRIMV = [('bV7Booted', 'bool'), ('bOlaHecha', 'bool'), ('bPortalArmado', 'bool'), ('bV7SalidaLibre', 'bool'), ('PuertaMundo', 'Vector'), ('AdentroDir', 'Vector')]
OVR = [('HallEnterIntro', 'V7EnterIntro', []), ('HallEnterReturn', 'V7EnterReturn', []), ('HallEnterExit', 'V7EnterExit', []),
       ('HallDoor', 'V7Door', ['East', 'Open']), ('HallTickDoors', 'V7TickDoors', ['DT'])]
SETS = {'JourneyTime': 23.0, 'OutTime': 8.0, 'ExitTime': 7.0, 'BrakeTime': 1.0, 'TileLiftCm': 15.0, 'TileGlowMax': 0.662, 'TestFromStep': 6, 'IntroHold': 17.0}
ARROWS = {'StopInside': '(X=-450.527946,Y=0.000000,Z=76.970000)', 'StopCard': '(X=396.451366,Y=0.000000,Z=76.970000)'}
TPS = [('hall_portal', 350.0, 180.0), ('hall_portal_walk', 200.0, 180.0), ('hall_portal_final', -350.0, 0.0), ('hall_portal_final_walk', -250.0, 0.0)]

for name in ['p1a', 'p1b', 'p2', 'p3', 'p4']:
    body = open(os.path.join(HERE, 'job_%s.txt' % name), encoding='utf-8').read()
    job(name, body, VARS=json.dumps(VARS), VALS=json.dumps(VALS), FUNCS=json.dumps(FUNCS), BODIES=json.dumps(BODIES),
        OBJV=json.dumps(OBJV), PRIMV=json.dumps(PRIMV), OVR=json.dumps(OVR), SETS=json.dumps(SETS), ARROWS=json.dumps(ARROWS),
        TPS=json.dumps(TPS))
print('ok', len(VARS), 'perillas; jobs:', sorted(os.listdir(os.path.join(HERE, 'jobs'))))
