import json, sys, os
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cap_pie.py'), encoding='utf-8').read()
print(json.dumps(s.replace('__NAME__', sys.argv[1]).replace('__VIEWS__', sys.argv[2])))
