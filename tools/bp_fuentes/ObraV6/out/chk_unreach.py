import json,re,sys
def tok(s):
    s=re.sub(r';;[^\n]*','',s)
    return re.findall(r'"[^"]*"|\(|\)|[^\s()]+',s)
def parse(t,i=0):
    out=[]
    while i<len(t):
        x=t[i]
        if x=='(':
            sub,i=parse(t,i+1); out.append(sub)
        elif x==')': return out,i+1
        else: out.append(x); i+=1
    return out,i
MULTI=('Utilities|IsValid','switch')
def ismulti(st): return isinstance(st,list) and st and isinstance(st[0],str) and (st[0] in MULTI or st[0].startswith('Utilities|Casting|CastTo'))
bad=[]
def walk(lst,where):
    # lst is list of statements
    for j,st in enumerate(lst):
        if ismulti(st) and j<len(lst)-1 and not (isinstance(lst[j+1],list) and lst[j+1] and str(lst[j+1][0]).startswith(':')):
            bad.append((where,st[0]))
        if isinstance(st,list):
            for sub in st:
                if isinstance(sub,list): walk(sub,where)
for f in sys.argv[1:]:
    for b in json.load(open(f,encoding='utf-8'))['bps']:
        for n,c in list(b['codes'].items())+[('EventGraph',b.get('evg') or '')]:
            tree,_=parse(tok(c))
            for top in tree: walk(top,b['bp'].split('.')[-1]+':'+n)
print(bad)
