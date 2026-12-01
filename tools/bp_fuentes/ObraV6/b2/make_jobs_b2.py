# make_jobs_b2.py - los jobs de la Fase B2 (mismo constructor que T14/B1: ../t14/build_obrav6.py). Fuera de Unreal.
#   python make_jobs_b2.py  -> ../jobs/08..10_b2_*.py
# ANTES (llamada directa, no job): AssetTools.duplicate de /Game/SoulCharger/Demo/Blueprints/BP_DemoResults_SC a
# /Game/SoulCharger/ObraV6/Blueprints/BP_ResultsV6_SC, con Test_QuestCtrl abierto, y save_assets de la copia.
import ast, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
OUTD = os.path.join(os.path.dirname(SRC), 'out')
JOBS = os.path.join(SRC, 'jobs')
fwd = lambda p: os.path.abspath(p).replace('\\', '/')
for d, s in [(os.path.join(SRC, 't14'), 'spec_obrav6.py'), (os.path.join(SRC, 't14'), 'obrav6_dsl.py'), (os.path.join(SRC, 'b1'), 'spec_b1.py'),
             (os.path.join(SRC, 'b1'), 'b1_dsl.py'), (HERE, 'spec_b2.py'), (HERE, 'b2_dsl.py'), (HERE, 'gen_traveldust.py')]:
    subprocess.check_call([sys.executable, os.path.join(d, s)], cwd=d)
SPEC, DSL = fwd(os.path.join(HERE, 'spec_b2.json')), fwd(os.path.join(HERE, 'b2_dsl.json'))
STEPS = [('08_b2_estructura', 'estructura', []), ('09_b2_cdo', 'cdo', []),
         ('10_b2_grafos_resultados', 'grafos', ['BP_ResultsV6_SC']),
         ('11_b2_grafos_guiones', 'grafos', ['BP_StageHall_V6_SC', 'BP_StageEntering_V6_SC', 'BP_StageRecognizing_V6_SC',
                                             'BP_StageLoving_V6_SC', 'BP_StageAttracting_V6_SC', 'BP_StageSurrounding_V6_SC']),
         ('12_b2_grafos_director', 'grafos', ['BP_ObraV6_SC'])]
tpl = open(os.path.join(SRC, 't14', 'build_obrav6.py'), encoding='utf-8').read()
os.makedirs(JOBS, exist_ok=True)
for name, mode, only in STEPS:
    s = (tpl.replace("'__SPEC__'", repr(SPEC)).replace("'__DSL__'", repr(DSL)).replace("'__MODE__'", repr(mode))
         .replace("'__OUT__'", repr(fwd(os.path.join(OUTD, name + '.json')))).replace('ONLY = __ONLY__', 'ONLY = ' + repr(only)))
    for m in ("= '__SPEC__'", "= '__DSL__'", "= '__MODE__'", "= '__OUT__'", '= __ONLY__'):
        assert m not in s, m
    ast.parse(s)
    open(os.path.join(JOBS, name + '.py'), 'w', encoding='utf-8').write(s)
    print('jobs/%s.py (%s, %s)' % (name, mode, ', '.join(only) if only else 'todos'))
