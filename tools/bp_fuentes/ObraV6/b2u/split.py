import json, os
d=json.load(open('../b2/b2_dsl.json',encoding='utf-8'))
for b in d['bps']:
    n=b['bp'].split('.')[-1]
    s=json.dumps({'bps':[b]},ensure_ascii=False)
    open('dsl_%s.json'%n,'w',encoding='utf-8').write(s); print(n,len(s.encode('utf-8')))
