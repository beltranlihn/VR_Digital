# -*- coding: utf-8 -*-
"""dryrun_tk28.py - corre tk28_almas.py (leer -> [spawn simulado] -> copiar) contra un nivel SIMULADO con 5 almas soul_pick
(+ un actor ajeno con el tag, para el filtro). Comprueba: solo se leen las 5 viejas; las variables que difieren del CDO se
copian a la nueva emparejada; los tags y las comps se copian; 'copiar' se niega si la cuenta no coincide; el script no levanta.
Uso: python dryrun_tk28.py
"""
import json
import os
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
fallas = []


def chk(lbl, ok, info=""):
    print(("OK    " if ok else "FALLA ") + lbl + ("  " + info if info else ""))
    if not ok:
        fallas.append(lbl)


L = '/Game/SoulCharger/ObraV7/Maps/V7_Hall.V7_Hall:PersistentLevel.'
CDO = '/Game/SoulCharger/Core/ProtoSoul/BP_ProtoSoul_SC.Default__BP_ProtoSoul_SC_C'
VARS = {'Size': 0.3, 'CoreColor': {'r': 1, 'g': 1, 'b': 1, 'a': 1}, 'bStartAsleep': True, 'Mesh': None, 'FloatAmount': {'x': 4, 'y': 4, 'z': 6}}


class Mundo:
    def __init__(self):
        self.obj = {CDO: dict(VARS), CDO + '.Body': {'relativeLocation': {'x': 0, 'y': 0, 'z': 0}}}
        self.actores = []
        self.files = {}
        for i in range(5):
            r = L + 'BP_ProtoSoul_SC_C_%d' % i
            v = dict(VARS, Size=0.15, CoreColor={'r': 0.1 * i, 'g': 0.5, 'b': 1, 'a': 1}, Mesh={'refPath': '/Game/M%d' % i})
            v.update({'Tags': ['soul_pick', 'soul_idx_%d' % i], 'ActorLabel': 'HallSoul_%d' % i})
            self.obj[r] = v
            self.obj[r + '.Body'] = {'relativeLocation': {'x': 0, 'y': 0, 'z': 2.0 * i}}
            self.actores.append(r)
        r = L + 'BP_SoulPicker_SC_C_0'
        self.obj[r] = {'Tags': ['soul_pick_otro']}
        self.actores.append(r)
        self.calls = []

    def call(self, name, payload):
        p = json.loads(payload)
        t = name.split('.')[-1]
        self.calls.append(t)
        return {'returnValue': getattr(self, 't_' + t)(**p)}

    def t_find_actors(self, name, tag, collision_channels):
        return [{'refPath': a} for a in self.actores if (not tag or tag in (self.obj[a].get('Tags') or []))]

    def t_list_variables(self, blueprint):
        return [{'name': k} for k in VARS]

    def t_get_properties(self, instance, properties):
        o = self.obj.get(instance['refPath'])
        if o is None:
            raise RuntimeError('no existe ' + instance['refPath'])
        return json.dumps({k: o[k] for k in properties if k in o})

    def t_set_properties(self, instance, values):
        o = self.obj.setdefault(instance['refPath'], {})
        o.update(json.loads(values))
        return True

    def t_get_actor_transform(self, actor):
        return {'location': {'x': 1, 'y': 2, 'z': 3}}

    def t_write_file(self, file_path, content):
        self.files[file_path] = content
        return True

    def t_read_file(self, file_path):
        return self.files[file_path]

    def spawn(self, i):
        r = L + 'BP_ProtoSoulV7_SC_C_%d' % i
        self.obj[r] = dict(VARS)
        self.obj[r + '.Body'] = {'relativeLocation': {'x': 0, 'y': 0, 'z': 0}, 'overrideMaterials': [{'refPath': r + '.Body.MID_X_%d' % i}]}
        self.obj[r + '.Body.MID_X_%d' % i] = {'Parent': {'refPath': '/Game/SoulCharger/ObraV7/Materials/ProtoSoul/M_ProtoSoulV7_SC.M_ProtoSoulV7_SC'}}
        self.actores.append(r)


def corre(m, mode):
    code = open(os.path.join(AQUI, 'tk28_almas.py'), encoding='utf-8').read().replace("MODE = 'leer'", "MODE = %r" % mode)
    ns = {'execute_tool': m.call}
    exec(compile(code, 'tk28_almas.py', 'exec'), ns)
    chk('%s: define run() y no lo llama' % mode, 'run' in ns and 'result' not in ns)
    return ns['run']()


m = Mundo()
r = corre(m, 'leer')
chk('leer: 5 almas (no el actor ajeno)', r.get('n_almas') == 5, json.dumps(r)[:200])
antes = json.loads(list(m.files.values())[0])['almas']
chk('leer: copia Size, CoreColor, Mesh (difieren del CDO) y no bStartAsleep (igual)',
    all(set(a['vars']) == {'Size', 'CoreColor', 'Mesh'} for a in antes), str([sorted(a['vars']) for a in antes]))
chk('leer: comps Body solo donde difiere (4 de 5)', sum(1 for a in antes if a['comps'].get('Body')) == 4)
chk('leer: no escribio nada en los actores', all('BP_ProtoSoulV7' not in a for a in m.actores))
r = corre(m, 'copiar')
chk('copiar sin nuevas: se niega', 'err' in r, json.dumps(r)[:150])
for i in range(5):
    m.spawn(i)
r = corre(m, 'copiar')
chk('copiar: todas_ok', r.get('todas_ok') is True, json.dumps(r)[:400])
for i in range(5):
    n = m.obj[L + 'BP_ProtoSoulV7_SC_C_%d' % i]
    o = m.obj[L + 'BP_ProtoSoul_SC_C_%d' % i]
    chk('alma %d: tags, Size, CoreColor, Mesh y Body iguales a la vieja' % i,
        n['Tags'] == o['Tags'] and n['Size'] == o['Size'] and n['CoreColor'] == o['CoreColor'] and n['Mesh'] == o['Mesh']
        and m.obj[L + 'BP_ProtoSoulV7_SC_C_%d.Body' % i]['relativeLocation'] == m.obj[L + 'BP_ProtoSoul_SC_C_%d.Body' % i]['relativeLocation'])
print('\n%s' % ('TODO OK' if not fallas else '%d FALLAS: %s' % (len(fallas), fallas)))
