import re, json, sys, os
# gen_soul_dsl.py (T12) - expande soul_src.dsl -> soul_dsl.json {bp, order, codes, evg} para writer_v6.py (copia de Demo2/writer_mcp.py)
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE)
from soul_spec import VARS, FUNCS, COMPS
CAT = {}
for n, t, c, ed, arr in VARS:
    key = n[1:] if (n.startswith('b') and n[1:2].isupper()) else n
    if key in CAT: sys.exit('collision ' + key)
    CAT[key] = c
COMPN = set(c['name'] for c in COMPS)
CAVN = ['Charge_Entering', 'Charge_Recognizing', 'Charge_Loving', 'Charge_Attracting', 'Charge_Surrounding']
src = open('soul_src.dsl', encoding='utf-8').read()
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


CAM = '(Camera|GetCameraLocation (Game|GetPlayerCameraManager 0))'
CAMROT = '(Camera|GetCameraRotation (Game|GetPlayerCameraManager 0))'


def order(n):
    return ' '.join(['(Variables|Z-Estado|SetMode %s)' % n, '(Variables|Z-Estado|SetOT 0.0)',
                     '(Variables|Z-Estado|SetP0 (Transformation|GetActorTransform self))', '(Variables|Z-Estado|SetB0 (Variables|Z-Estado|GetCurB))',
                     '(Variables|Z-Estado|SetBusy true)', '(Variables|Z-Estado|SetP0Set false)', '(Rendering|SetActorHiddenInGame self false)'])


def cavexpr(i):
    bt = var('BlinkT'); bk = var('BlinkK')
    bl = ('(select (and (>= %s 0.0) (or (== %s %d) (== %s 5))) (Math|Trig|Sin(Radians) (* 3.14159 (Math|Float|Clamp(Float) (/ %s (Math|Float|Max(Float) (P HallParpadeo) 0.01)) 0.0 1.0))) 0.0)'
          % (bt, bk, i, bk, bt))
    return ('(Math|Float|Max(Float) (Math|Float|Max(Float) (Utilities|Array|Get(acopy) %s %d) (select (== %s %d) %s 0.0)) %s)'
            % (var('CavOn'), i, var('K'), i, var('Fill'), bl))


def expand(code):
    def each(m):
        names, body = m.group(1).split(), m.group(2)
        return '\n'.join(body.replace('$c', '(C %s)' % nmx) for nmx in names)
    code = re.sub(r'@EACH ([A-Za-z0-9 ]+)\n(.*?)\n\s*@END', each, code, flags=re.S)
    code = code.replace('@CAMROT', CAMROT).replace('@CAM', CAM)
    code = re.sub(r'@ORDER\((\d+)\)', lambda m: order(m.group(1)), code)
    binds = '\n  '.join('(bind _v%d %s)' % (i, cavexpr(i)) for i in range(5))
    own = '\n  '.join('(Rendering|Material|SetScalarParameterValueonMaterials (C %s) "%s" _v%d)' % (c, n, i) for i, n in enumerate(CAVN) for c in ('RingN', 'RingH'))
    hud = '\n      '.join('(Rendering|Material|SetScalarParameterValueonMaterials hr "%s" _v%d)' % (n, i) for i, n in enumerate(CAVN))
    code = code.replace('@CAVSET', binds + '\n  ' + own).replace('@CAVHUD', hud)
    code = re.sub(r'\(PA ([A-Za-z0-9]+) ', lambda m: '(Utilities|Array|Get(acopy) (Class|BPPartituraV6SC|Get%s %s) ' % (m.group(1), var('Partitura')), code)
    code = re.sub(r'\(P ([A-Za-z0-9]+)\)', lambda m: '(Class|BPPartituraV6SC|Get%s %s)' % (m.group(1), var('Partitura')), code)

    def comp(m):
        if m.group(1) not in COMPN: raise SystemExit('unknown comp ' + m.group(1))
        return '(Variables|Default|Get%s)' % m.group(1)
    code = re.sub(r'\(C ([A-Za-z0-9]+)\)', comp, code)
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
    for bad in ('(G ', '(S ', '(AR ', '(WR ', '(C ', '(P ', '(PA ', '@', '$c'):
        if bad in v: sys.exit('unexpanded %s in %s' % (bad, k))
fn = set(f for f, _ in FUNCS)
for k in out:
    if k != 'EventGraph' and k not in fn: sys.exit('block without function graph: ' + k)
evg = out.pop('EventGraph')
only = sys.argv[1:]
order_ = [k for k in out.keys() if not only or k in only]
json.dump({'bp': '/Game/SoulCharger/ObraV6/Blueprints/BP_SoulV6_SC.BP_SoulV6_SC', 'order': order_, 'codes': out, 'evg': evg if not only or 'EventGraph' in only else ''},
          open('soul_dsl.json', 'w', encoding='utf-8'), indent=1)
print(len(order_), 'graphs:', ', '.join('%s %d' % (k, len(out[k])) for k in order_))
