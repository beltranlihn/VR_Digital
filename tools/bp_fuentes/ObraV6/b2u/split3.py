import json, sys
for src, tag in [('../b3/b3_dsl.json','b3'),('../b3/b3e_dsl.json','b3e'),('../b3/panel_b3_dsl.json','panel'),('../b3/planB_loving/planB_dsl.json','planB')]:
    d=json.load(open(src,encoding='utf-8'))
    for b in d['bps']:
        n=b['bp'].split('.')[-1]; s=json.dumps({'bps':[b]},ensure_ascii=False)
        open('dsl_%s_%s.json'%(tag,n),'w',encoding='utf-8').write(s); print(tag,n,len(s.encode('utf-8')))
