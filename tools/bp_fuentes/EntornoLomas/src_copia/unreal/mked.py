import json, sys, os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cap_editor.py'), encoding='utf-8').read()
for k, v in zip(['__NAME__', '__PALS__', '__HIDE__', '__VIEWS__'], sys.argv[1:5]):
    s = s.replace(k, v)
print(json.dumps(s))
