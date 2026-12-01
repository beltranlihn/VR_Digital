import json, re, sys
src = sys.argv[1]; out = sys.argv[2]
d = json.load(open(src, encoding='utf-8'))
TOK = re.compile(r'\(([A-Za-z][A-Za-z0-9_]*(?:\|[A-Za-z0-9_]+(?:\([A-Za-z0-9 ]+\))?)+)')
res = {}
for b in d['bps']:
    codes = list(b['codes'].values()) + ([b['evg']] if b.get('evg') else [])
    s = set()
    for c in codes:
        for m in TOK.finditer(c):
            t = m.group(1)
            if t.startswith('Variables|') or t.startswith('CallFunction|'):
                continue
            s.add(t)
    res[b['bp']] = sorted(s)
json.dump(res, open(out, 'w'), indent=1)
print({k.split('.')[-1]: len(v) for k, v in res.items()}, sum(len(v) for v in res.values()))
