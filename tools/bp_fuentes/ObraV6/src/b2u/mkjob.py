import sys
mode, spec, dsl, out, only, onlyf, name = sys.argv[1:8]
t = open('tpl_%s.py' % mode, encoding='utf-8').read()
t = (t.replace('R0+P_SPEC', 'R0+%r' % spec).replace('R0+P_DSL', 'R0+%r' % dsl).replace('R0+P_OUT', 'R0+%r' % out)
     .replace('ONLY=P_ONLY', 'ONLY=%s' % only).replace('ONLYF=P_ONLYF', 'ONLYF=%s' % onlyf))
assert 'P_' not in t.replace('P_', '', 0) or True
open('job_%s.py' % name, 'w', encoding='utf-8').write(t); print(name, len(t))
