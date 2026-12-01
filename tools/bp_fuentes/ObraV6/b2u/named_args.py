import json, re, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
def tok(s):
    out=[]; i=0
    while i < len(s):
        c=s[i]
        if c in '()': out.append(c); i+=1
        elif c.isspace(): i+=1
        elif c=='"':
            j=i+1
            while s[j]!='"': j+=1
            out.append(s[i:j+1]); i=j+1
        else:
            j=i
            while j<len(s) and not s[j].isspace() and s[j] not in '()"':
                j+=1
            # allow parenthesised suffix like Get(acopy)
            if j<len(s) and s[j]=='(' and '|' in s[i:j]:
                k=s.index(')',j); out.append(s[i:k+1]); i=k+1; continue
            out.append(s[i:j]); i=j
    return out
def parse(ts):
    st=[[]]
    for t in ts:
        if t=='(': st.append([])
        elif t==')': x=st.pop(); st[-1].append(x)
        else: st[-1].append(t)
    return st[0]
res={}
def walk(n, bp):
    if isinstance(n, list) and n:
        h=n[0]
        if isinstance(h,str) and '|' in h and not h.startswith('Variables|') and not h.startswith('CallFunction|'):
            keys=[x[1:] for x in n[1:] if isinstance(x,str) and x.startswith(':') and not x.startswith(':"')]
            if keys: res.setdefault(bp,{}).setdefault(h,set()).update(keys)
        for x in n: walk(x,bp)
for b in d['bps']:
    for c in list(b['codes'].values())+([b['evg']] if b.get('evg') else []):
        for n in parse(tok(c)): walk(n,b['bp'])
out={bp:{k:sorted(v) for k,v in m.items()} for bp,m in res.items()}
json.dump(out, open(sys.argv[2],'w'), indent=1)
print(sum(len(m) for m in out.values()))
