"""gen_campo.py - specs of the bush FIELD (TK-71, Test_ArbustosCampo) in ClaudeScripts/Arbustos:
  spec_M_ArbCampo_SC.json   new parent material (M_Arbusto_SC is NOT touched: Test_Arbustos stays exactly as it is)
  mi_values.json            + MI_ArbCampo{Monticulo,Ola,Abanico}_SC
  mpc_campo.json            MPC_ArbCampo_SC scalars (the live knobs of the field)
  plan_campo.json           the instances of the 9 HISM (3 forms x 3 distance tiers), seated user at the world origin
Usage: python gen_campo.py [seed]
"""
import os, sys, json, math, copy, uuid
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_specs as GS                      # rewrites its own (unchanged) specs; gives the bush spec + form values
OUT = GS.OUT; FOLDER = GS.FOLDER
MPC = FOLDER + '/Materials/MPC_ArbCampo_SC.MPC_ArbCampo_SC'
SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7

# ---- MPC knobs (name, default, what)
KNOBS = [('WaveSpeed', 1.5, 'm/s of the wave'), ('WaveMode', 0.0, '0 radial from the user, 1 sweep along +X'),
         ('ExitDir', 1.0, 'exit wave: 1 outwards, -1 back to the user'), ('WaveJitter', 1.5, 's of random delay per plant'),
         ('EntryDur', 10.0, 's'), ('HoldDur', 6.0, 's open (after the whole field has grown)'), ('ExitDur', 12.0, 's'),
         ('RestDur', 4.0, 's closed'), ('Density', 1.0, '0..1 share of the plants shown'), ('Radius', 30.0, 'm'),
         ('PetalMode', 0.0, '0 = v2 growth (today), 1 = v3 petals (lab, not approved)'), ('PetalBirth', 0.55, 'v3'),
         ('PetalStagger', 0.65, 'v3')]
ids = {k: str(uuid.uuid5(uuid.NAMESPACE_DNS, 'arbcampo.' + k)).upper() for k, _, _ in KNOBS}
json.dump({'path': MPC, 'scalars': [{'parameterName': k, 'defaultValue': d, 'id': ids[k]} for k, d, _ in KNOBS]},
          open(os.path.join(OUT, 'mpc_campo.json'), 'w'), indent=1)

# ---- material: the bush spec with ArbCampoVS + instance pivot + MPC inputs
sp = copy.deepcopy(GS.bush)
sp['name'] = 'M_ArbCampo_SC'
sp['params'].append(('PetA', 'vector', [56.0, 16.0, 4.0, 9.0]))
sp['vec4'].append('PetA')
sp['helpers'] += [('H_Zero', 'MaterialExpressionConstant3Vector', None),
                  ('TR_IP', 'MaterialExpressionTransformPosition', {'TransformSourceType': 'TRANSFORMPOSSOURCE_Local', 'TransformType': 'TRANSFORMPOSSOURCE_World'})]
MP = {'Spd': 'WaveSpeed', 'Mode': 'WaveMode', 'XDir': 'ExitDir', 'Jit': 'WaveJitter', 'Ent': 'EntryDur', 'Hld': 'HoldDur',
      'Ext': 'ExitDur', 'Rst': 'RestDur', 'Den': 'Density', 'Rad': 'Radius', 'PM': 'PetalMode', 'Brt': 'PetalBirth', 'Stg': 'PetalStagger'}
for inp, k in MP.items():
    sp['helpers'].append((k, 'MaterialExpressionCollectionParameter', [{'Collection': MPC}, {'ParameterName': k}]))   # ParameterId is not settable: UE resolves it from the name
    sp['map'][inp] = k
vs = sp['customs'][0]
vs['desc'] = 'ArbCampoVS'; vs['code'] = GS.code('ArbCampoVS.hlsl')
vs['inputs'] = ['TP', 'TN', 'Tx', 'Rest', 'Ar', 'IP', 'A', 'G2', 'B', 'Cc', 'PG'] + list(MP)
sp['map'].update({'IP': 'TR_IP', 'PG': 'PetA'})
sp['wires'] = [['ArbCampoVS', '', 'TR_WPO', 'None'], ['ArbCampoVS', 'NOut', 'VI_N', 'VS'], ['H_Zero', '', 'TR_IP', 'None']] + sp['wires'][2:]
json.dump(sp, open(os.path.join(OUT, 'spec_M_ArbCampo_SC.json'), 'w', encoding='utf-8'))

# ---- instances
GRID = {'Monticulo': [56.0, 16.0, 4.0, 9.0], 'Ola': [56.0, 16.0, 4.0, 6.0], 'Abanico': [56.0, 16.0, 3.0, 12.0]}
mi = json.load(open(os.path.join(OUT, 'mi_values.json')))
for t in GRID:
    base = mi['MI_Arb%s_SC' % t]
    v = copy.deepcopy(base); v['parent'] = FOLDER + '/Materials/M_ArbCampo_SC.M_ArbCampo_SC'
    v['vec']['PetA'] = GRID[t]
    mi['MI_ArbCampo%s_SC' % t] = v
json.dump(mi, open(os.path.join(OUT, 'mi_values.json'), 'w', encoding='utf-8'), indent=1)

RINGS = [  # (tier, r0 m, r1 m, spacing m, scale)
    ('T1', 2.5, 6.0, 1.3, 1.0), ('T2', 6.0, 14.0, 2.2, 1.6), ('T3', 14.0, 30.0, 4.0, 2.8)]
rng = np.random.default_rng(SEED)
forms = list(GRID)
plan = {}
tris = {'Monticulo': {'T1': 8064, 'T2': 2016, 'T3': 504}, 'Ola': {'T1': 5376, 'T2': 1344, 'T3': 336},
        'Abanico': {'T1': 8064, 'T2': 2688, 'T3': 672}}
tot = 0; ntot = 0
for tier, r0, r1, sp_m, scl in RINGS:
    g = np.arange(-r1, r1 + sp_m, sp_m)
    X, Y = np.meshgrid(g, g); P = np.stack([X.ravel(), Y.ravel()], 1)
    P = P + rng.uniform(-0.42, 0.42, P.shape) * sp_m
    rr = np.linalg.norm(P, axis=1)
    P = P[(rr >= r0) & (rr < r1)]
    for x, y in P:
        f = forms[rng.integers(0, 3)]
        s = scl * rng.uniform(0.82, 1.18) * (1.0 + 0.25 * (math.hypot(x, y) - r0) / (r1 - r0))
        yaw = rng.uniform(0, 360)
        piv = mi['MI_Arb%s_SC' % f]['pivot_cm']
        key = 'Arb%s%s' % (f, tier)
        plan.setdefault(key, []).append([round(x * 100, 1), round(y * 100, 1), round(-piv * s, 2), round(yaw, 1), round(s, 4)])
        tot += tris[f][tier]; ntot += 1
for k in plan:
    plan[k] = {'mesh': FOLDER + '/Meshes/SM_%s_SC.SM_%s_SC' % (k, k),
               'mat': FOLDER + '/Materials/MI_ArbCampo%s_SC.MI_ArbCampo%s_SC' % (k[3:-2], k[3:-2]), 'inst': plan[k]}
json.dump(plan, open(os.path.join(OUT, 'plan_campo.json'), 'w'), indent=0)
print('plants', ntot, {k: len(v['inst']) for k, v in plan.items()}, 'tris 360', tot, 'in view ~', tot // 3)
