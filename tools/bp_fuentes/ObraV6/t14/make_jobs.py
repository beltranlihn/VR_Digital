# make_jobs.py - arma los scripts listos para ProgrammaticToolset.execute_tool_script a partir de build_obrav6.py, en el
# orden de construccion de LEEME_FUENTES.md. Corre fuera de Unreal (python make_jobs.py). Antes regenera specs y dsl.
#   -> ../jobs/NN_<paso>.py  (cada uno escribe su resultado a out/<paso>.json)
import ast, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
OUTD = os.path.join(os.path.dirname(SRC), 'out')
JOBS = os.path.join(SRC, 'jobs')
fwd = lambda p: os.path.abspath(p).replace('\\', '/')

for d, scripts in [(HERE, ['spec_obrav6.py', 'obrav6_dsl.py']), (os.path.join(SRC, 'b1'), ['spec_b1.py', 'b1_dsl.py'])]:
    for s in scripts:
        subprocess.check_call([sys.executable, os.path.join(d, s)], cwd=d)

T14S, T14D = fwd(os.path.join(HERE, 'spec_obrav6.json')), fwd(os.path.join(HERE, 'obrav6_dsl.json'))
B1S, B1D = fwd(os.path.join(SRC, 'b1', 'spec_b1.json')), fwd(os.path.join(SRC, 'b1', 'b1_dsl.json'))
GUIONES = ['BP_StageHall_V6_SC', 'BP_StageEntering_V6_SC', 'BP_StageRecognizing_V6_SC', 'BP_StageLoving_V6_SC',
           'BP_StageAttracting_V6_SC', 'BP_StageSurrounding_V6_SC']
# (archivo, spec, dsl, modo, solo)
STEPS = [
    ('01_b1_estructura', B1S, B1D, 'estructura', GUIONES),          # los guiones existen (firmas) antes que el director
    ('02_t14_estructura', T14S, T14D, 'estructura', []),           # stub + director
    ('03_t14_cdo', T14S, T14D, 'cdo', []),
    ('04_b1_cdo', B1S, B1D, 'cdo', GUIONES),
    ('05_t14_grafos_stub', T14S, T14D, 'grafos', ['BP_StageStub_V6_SC']),
    ('06_t14_grafos_director', T14S, T14D, 'grafos', ['BP_ObraV6_SC']),
    ('07_b1_grafos', B1S, B1D, 'grafos', GUIONES),
]
tpl = open(os.path.join(HERE, 'build_obrav6.py'), encoding='utf-8').read()
os.makedirs(JOBS, exist_ok=True)
for name, spec, dsl, mode, only in STEPS:
    s = (tpl.replace("'__SPEC__'", repr(spec)).replace("'__DSL__'", repr(dsl)).replace("'__MODE__'", repr(mode))
         .replace("'__OUT__'", repr(fwd(os.path.join(OUTD, name + '.json')))).replace('ONLY = __ONLY__', 'ONLY = ' + repr(only)))
    for m in ("= '__SPEC__'", "= '__DSL__'", "= '__MODE__'", "= '__OUT__'", '= __ONLY__'):
        assert m not in s, 'marcador sin reemplazar: ' + m
    ast.parse(s)
    open(os.path.join(JOBS, name + '.py'), 'w', encoding='utf-8').write(s)
    print('jobs/%s.py  (%s, %s)' % (name, mode, ', '.join(only) if only else 'todos'))
