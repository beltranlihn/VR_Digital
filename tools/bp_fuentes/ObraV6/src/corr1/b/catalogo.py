# catalogo.py (CORRECCIONES-1, agente B, sin Unreal) - arma el catalogo de ids de nodo YA USADOS en fuentes que compilaron, para
# validar los .dsl de la tanda sin el MCP. Lo importa gen2.py; corrido solo, escribe catalogo_ids.json (diagnostico).
#
# Fuentes (en este orden de confianza):
#   1. out/*types*.json: las listas que el agente de Unreal ya paso por find_node_types (t14/b1, b2, b3), menos sus "missing";
#      sus "case" dan la grafia real (el DSL no distingue mayusculas, pero se normaliza a la del catalogo).
#   2. los dsl json de las fases que compilaron (t12, t13, t14, b1, b2, b3, b3e, panel, parche) y las lecturas read_graph_dsl
#      (src/harvest, src/corr1/cur): ids reales de grafos vivos.
#   3. tools/bp_fuentes/**: las fuentes de los BP escritos por script en todo el proyecto (Obra, demo, IC, AttractWorlds...).
#   4. la skill (.claude/skills/unreal-vr/references/*.md): ids citados en backticks.
# Un id que no esta en ninguna -> VERIFICAR (gen2.py lo lista con la alternativa).
import glob, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(os.path.dirname(HERE))
V6 = os.path.dirname(SRC)
OUTD = os.path.join(V6, 'out')
REPO = os.path.abspath(os.path.join(V6, '..', '..', '..', '..'))
TOK = re.compile(r'\(([A-Za-z][\w\-]*(?:\|[\w\-]*(?:\([\w ,]+\))?)+)')
TOKMD = re.compile(r'`\(?([A-Z][\w\-]*(?:\|[\w\-]+(?:\([\w ,]+\))?)+)')
KW = re.compile(r'\(([A-Za-z][\w\-]*(?:\|[\w\-]*(?:\([\w ,]+\))?)+)((?:\s+[^()\s]+|\s+\([^()]*\))*?)\s*(?=[\)\(]|\s:)')


def _scan_text(txt, ids, src, pat=TOK):
    for m in pat.finditer(txt):
        t = m.group(1)
        if t.startswith('Variables|') or t.startswith('CallFunction|'):
            continue
        ids.setdefault(t, src)


def _pins(txt, pins):
    # :Pin usados con cada id (aproximado: los :Nombre que aparecen en la misma forma antes de su primer hijo con parentesis
    # que abra otra forma no cuenta; basta para avisar pines nunca vistos)
    for m in re.finditer(r'\(([A-Za-z][\w\-]*(?:\|[\w\-]*(?:\([\w ,]+\))?)+)([^\n]*)', txt):
        head, rest = m.group(1), m.group(2)
        depth = 0
        for k in re.finditer(r'[()]|:([A-Za-z_]\w*)', rest):
            s = k.group(0)
            if s == '(':
                depth += 1
            elif s == ')':
                depth -= 1
                if depth < 0:
                    break
            elif depth == 0 and k.group(1):
                pins.setdefault(head, set()).add(k.group(1))


def build():
    ids, pins, missing, case = {}, {}, set(), {}
    for f in sorted(glob.glob(os.path.join(OUTD, '*types*.json'))):
        try:
            d = json.load(open(f, encoding='utf-8'))
        except Exception:
            continue
        nm = os.path.basename(f)
        if 'missing' in d:
            for k in d.get('missing', {}):
                missing.add(k.split(' :: ')[-1])
            for k, v in d.get('case', {}).items():
                if v:
                    case[k.lower()] = v[0]
            continue
        for bp, lst in d.items():
            if isinstance(lst, list):
                for t in lst:
                    ids.setdefault(t, 'out/' + nm)
    for t in list(ids):
        if t in missing:
            del ids[t]
    for k, v in case.items():
        ids.setdefault(v, 'out/*types_check (case)')
    files = []
    for pat in ['t12/*.json', 't12/*.dsl', 't13/*.json', 't13/*.dsl', 't14/*.json', 'b1/*.json', 'b2/*.json', 'b3/*.json', 'parches_b1/*.json',
                'harvest/*.dsl', 'corr1/cur/*.dsl', 'b2u/dsl_*.json']:
        files += glob.glob(os.path.join(SRC, pat))
    for f in files:
        txt = open(f, encoding='utf-8', errors='replace').read()
        rel = os.path.relpath(f, SRC).replace('\\', '/')
        if 'spec' in os.path.basename(f):
            continue
        txt = txt.replace('\\n', '\n').replace('\\"', '"')
        _scan_text(txt, ids, 'src/' + rel)
        _pins(txt, pins)
    for f in glob.glob(os.path.join(REPO, 'tools', 'bp_fuentes', '**', '*'), recursive=True):
        if not os.path.isfile(f) or os.path.splitext(f)[1] not in ('.dsl', '.py', '.json', '.txt'):
            continue
        if os.path.getsize(f) > 3_000_000:
            continue
        txt = open(f, encoding='utf-8', errors='replace').read().replace('\\n', '\n').replace('\\"', '"')
        rel = os.path.relpath(f, REPO).replace('\\', '/')
        _scan_text(txt, ids, rel)
        _pins(txt, pins)
    for f in glob.glob(os.path.join(REPO, '.claude', 'skills', 'unreal-vr', 'references', '*.md')):
        txt = open(f, encoding='utf-8', errors='replace').read()
        _scan_text(txt, ids, 'skill/' + os.path.basename(f), TOKMD)
    low = {}
    for t in ids:
        low.setdefault(t.lower(), t)
    return {'ids': ids, 'low': low, 'missing': missing, 'case': case, 'pins': pins}


def lookup(cat, t):
    """('ok', id, fuente) | ('case', id_real, fuente) | ('missing', alternativa, '') | ('no', '', '')"""
    if t in cat['missing']:
        return 'missing', '', ''
    if t in cat['ids']:
        real = cat['case'].get(t.lower(), t)
        return ('ok' if real == t else 'case'), real, cat['ids'][t]
    r = cat['low'].get(t.lower())
    if r:
        return 'case', cat['case'].get(t.lower(), r), cat['ids'][r]
    return 'no', '', ''


if __name__ == '__main__':
    c = build()
    json.dump({'n': len(c['ids']), 'missing': sorted(c['missing']), 'ids': c['ids']}, open(os.path.join(HERE, 'catalogo_ids.json'), 'w', encoding='utf-8'), indent=0)
    print('ids', len(c['ids']), 'missing', len(c['missing']), 'pins', len(c['pins']))
