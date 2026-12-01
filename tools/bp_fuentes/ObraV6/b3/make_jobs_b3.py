# make_jobs_b3.py - los jobs de la B3 (mismo constructor: ../t14/build_obrav6.py). Fuera de Unreal: python make_jobs_b3.py
# ANTES (llamada directa): AssetTools.duplicate de /Game/SoulCharger/Mechanics/Mind/Blueprints/BP_MindDirector_SC a
# /Game/SoulCharger/ObraV6/Blueprints/BP_LovingFocus_V6_SC (Test_QuestCtrl abierto) + save_assets.
# Plan B de Loving: jobs/16_b3_planB_loving.py (en vez de los grafos del guion de Loving de 14, si LovingFocus no queda).
import ast, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
OUTD = os.path.join(os.path.dirname(SRC), 'out')
JOBS = os.path.join(SRC, 'jobs')
fwd = lambda p: os.path.abspath(p).replace('\\', '/')
for s in ['spec_b3.py', 'b3_dsl.py', 'gen_niveles_b3.py', 'panel_b3.py', 'b3_etapas.py']:
    subprocess.check_call([sys.executable, os.path.join(HERE, s)], cwd=HERE)
SPEC, DSL = fwd(os.path.join(HERE, 'spec_b3.json')), fwd(os.path.join(HERE, 'b3_dsl.json'))
PB = fwd(os.path.join(HERE, 'planB_loving', 'planB_dsl.json'))
STEPS = [('13_b3_estructura', SPEC, DSL, 'estructura', []), ('13b_b3_cdo', SPEC, DSL, 'cdo', []),
         ('14_b3_grafos_lovingfocus', SPEC, DSL, 'grafos', ['BP_LovingFocus_V6_SC']),
         ('14b_b3_grafos_guiones', SPEC, DSL, 'grafos', ['BP_StageLoving_V6_SC', 'BP_StageAttracting_V6_SC']),
         ('15_b3_grafos_harp_release', SPEC, DSL, 'grafos', ['BP_Harp_SC']),
         ('16_b3_planB_loving', SPEC, PB, 'grafos', ['BP_StageLoving_V6_SC']),
         ('17_b3_panel_estructura', fwd(os.path.join(HERE, 'spec_panel_b3.json')), fwd(os.path.join(HERE, 'panel_b3_dsl.json')), 'estructura', []),
         ('17b_b3_panel_grafos', fwd(os.path.join(HERE, 'spec_panel_b3.json')), fwd(os.path.join(HERE, 'panel_b3_dsl.json')), 'grafos', []),
         ('18_b3e_estructura', fwd(os.path.join(HERE, 'spec_b3e.json')), fwd(os.path.join(HERE, 'b3e_dsl.json')), 'estructura', []),
         ('18b_b3e_cdo', fwd(os.path.join(HERE, 'spec_b3e.json')), fwd(os.path.join(HERE, 'b3e_dsl.json')), 'cdo', []),
         ('18c_b3e_grafos', fwd(os.path.join(HERE, 'spec_b3e.json')), fwd(os.path.join(HERE, 'b3e_dsl.json')), 'grafos', [])]
tpl = open(os.path.join(SRC, 't14', 'build_obrav6.py'), encoding='utf-8').read()
os.makedirs(JOBS, exist_ok=True)
for name, spec, dsl, mode, only in STEPS:
    s = (tpl.replace("'__SPEC__'", repr(spec)).replace("'__DSL__'", repr(dsl)).replace("'__MODE__'", repr(mode))
         .replace("'__OUT__'", repr(fwd(os.path.join(OUTD, name + '.json')))).replace('ONLY = __ONLY__', 'ONLY = ' + repr(only)))
    for m in ("= '__SPEC__'", "= '__DSL__'", "= '__MODE__'", "= '__OUT__'", '= __ONLY__'):
        assert m not in s, m
    ast.parse(s)
    open(os.path.join(JOBS, name + '.py'), 'w', encoding='utf-8').write(s)
    print('jobs/%s.py (%s, %s)' % (name, mode, ', '.join(only) if only else 'todos'))
