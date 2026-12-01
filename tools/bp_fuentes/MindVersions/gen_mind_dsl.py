import re, json, sys, os
# gen_mind_dsl.py (2026-11-16) - copia de Feed/gen_feed_dsl.py para BP_MindDirector_SC. Expande (G X) (S X v) y, para
# arreglos, (AR X i) = elemento i, (WR X i v) = escribe el elemento i. Escribe mind_dsl.json.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')
from build_mind import VARS
CAT = {}
for n, t, c, ed, arr in VARS:
    key = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
    if key in CAT: sys.exit('collision ' + key)
    CAT[key] = c
src = open('mind_src.dsl', encoding='utf-8').read()
blocks, cur = {}, None
for line in src.splitlines():
    m = re.match(r';;@\s*(\S+)', line)
    if m:
        cur = m.group(1); blocks[cur] = []; continue
    if line.strip().startswith(';;') or cur is None: continue
    blocks[cur].append(line)
def var(n):
    if n not in CAT: raise SystemExit('unknown var ' + n)
    return '(Variables|%s|Get%s)' % (CAT[n], n)
def expand(code):
    code = re.sub(r'\(AR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|Get(acopy) ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(WR ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|SetArrayElem ' + var(m.group(1)) + ' ', code)
    code = re.sub(r'\(G ([A-Za-z0-9]+)\)', lambda m: var(m.group(1)), code)
    def s(m):
        n = m.group(1)
        if n not in CAT: raise SystemExit('unknown var ' + n)
        return '(Variables|%s|Set%s ' % (CAT[n], n)
    code = re.sub(r'\(S ([A-Za-z0-9]+) ', s, code)
    return code
out = {k: expand('\n'.join(v).strip()) for k, v in blocks.items()}
for k, v in out.items():
    if v.count('(') != v.count(')'): sys.exit('paren mismatch in %s: %d vs %d' % (k, v.count('('), v.count(')')))
    for bad in ('(G ', '(S ', '(AR ', '(WR '):
        if bad in v: sys.exit('unexpanded %s in %s' % (bad, k))
json.dump(out, open('mind_dsl.json', 'w', encoding='utf-8'), indent=1)
for k, v in out.items(): open('g_' + k + '.dsl', 'w', encoding='utf-8').write(v)
print(len(out), 'graphs:', ', '.join('%s %d' % (k, len(v)) for k, v in out.items()))
