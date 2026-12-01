import json, re
# fullprec_verificar.py (QA 01:55, TK-51b) - control DESPUES de guardar: reabre cada malla, lee la casilla "Use Full Precision UVs"
# (sin tocar nada), cierra su ventana y da is_dirty. Pocas mallas por llamada (cada una ~4 s).
MALLAS = []
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
def T(n, p):
    return execute_tool(n, json.dumps(p))['returnValue']
def pausa(s):
    import time
    t = time.time()
    while time.time() - t < s:
        pass
def snap(ref):
    return str(T(SL + 'Snapshot', {'ref': ref, 'maxDepth': 60})).splitlines()
def ref_de(l):
    m = re.search(r'\[ref=(\w+)\]', l)
    return m.group(1) if m else None
def fila_fp(lines):
    for i, l in enumerate(lines):
        if 'text "Use Full Precision UVs"' in l:
            for x in lines[i + 1: i + 4]:
                if x.strip().startswith('checkbox'):
                    return ref_de(x), ('[checked]' in x or ', checked]' in x)
    return None, None
def run():
    res = {}
    for M in MALLAS:
        nom = M.split('/')[-1]
        obs = None
        r = 'sin leer'
        try:
            T('EditorToolset.EditorAppToolset.OpenEditorForAsset', {'assetPath': M})
            pausa(1.2)
            wref = None
            for l in snap(''):
                if l.strip().startswith('window "%s"' % nom):
                    wref = ref_de(l)
            obs = str(T(SL + 'Observe', {'ref': wref, 'maxDepth': 60}))
            pausa(0.4)
            tb = None
            for l in snap(wref):
                if l.strip().startswith('textbox "Search"') and tb is None:
                    tb = ref_de(l)
            T(SL + 'Type', {'ref': tb, 'text': 'full precision', 'submit': False})
            pausa(0.7)
            r = str(fila_fp(snap(wref))[1])
        except BaseException as e:
            r = 'ERR ' + str(e)[:80]
        try:
            vs = T(SL + 'Windows', {'action': 'list'})
            lst = json.loads(vs) if isinstance(vs, str) else vs
            idx = [w['index'] for w in lst if w.get('title') == nom and w['index'] > 0]
            if len(idx) == 1:
                T(SL + 'Windows', {'action': 'close', 'index': idx[0]})
            if obs:
                T(SL + 'Unobserve', {'identifier': obs})
            d = str(T('editor_toolset.toolsets.asset.AssetTools.is_dirty', {'asset_path': M}))
        except BaseException as e:
            d = 'ERR'
        res[nom] = 'marcada=%s sucia=%s' % (r, d)
    return {'verificacion': json.dumps(res)}
