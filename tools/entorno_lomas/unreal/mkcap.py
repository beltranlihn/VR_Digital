# mkcap.py NAME SKIP 'VIEWS_JSON' -> imprime el script de captura (cap_lomas.py con los marcadores reemplazados y el canario de
# canary_wrap.py) como string JSON listo para execute_tool_script
import json, sys, subprocess, os, tempfile
here = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(here, 'cap_lomas.py'), encoding='utf-8').read()
s = s.replace('__NAME__', sys.argv[1]).replace('__SKIP__', sys.argv[2]).replace('__VIEWS__', sys.argv[3])
tmp = os.path.join(tempfile.gettempdir(), 'cap_tmp.py')
open(tmp, 'w', encoding='utf-8').write(s)
w = subprocess.run([sys.executable, os.path.join(here, 'canary_wrap.py'), tmp, 'cap_' + sys.argv[1]], capture_output=True, text=True).stdout
print(json.dumps(w))
