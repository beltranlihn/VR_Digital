import json, re
# fullprec_sk.py (QA 00:05, TK-49b) - Full Precision UVs en una SK, en tres pasos porque el cambio se aplica al CERRAR con un modal que
# bloquea el MCP (TK-48b): 'marcar' (abrir, filtrar, marcar, releer; NO cierra) -> avisar al director -> 'cerrar' (Windows close;
# queda colgado hasta el OK) -> 'guardar' (save_assets con la ruta explicita + is_dirty). Return plano.
PASO = 'marcar'
M = '/Game/SoulCharger/ObraV7/Modelos/Portal2/SK_Portal2_SC'
OBS = ''
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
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
    out = {'paso': PASO, 'malla': M.split('/')[-1]}
    nom = M.split('/')[-1]
    try:
        if PASO == 'marcar':
            T('EditorToolset.EditorAppToolset.OpenEditorForAsset', {'assetPath': M})
            pausa(2.0)
            wref = None
            for l in snap(''):
                if l.strip().startswith('window "%s"' % nom):
                    wref = ref_de(l)
            out['ventana'] = wref
            if not wref:
                out['err'] = 'sin ventana'
                return out
            out['obs'] = str(T(SL + 'Observe', {'ref': wref, 'maxDepth': 60}))
            pausa(0.5)
            tb = None
            for l in snap(wref):
                if l.strip().startswith('textbox "Search"'):
                    tb = ref_de(l)
            T(SL + 'Type', {'ref': tb, 'text': 'full precision', 'submit': False})
            pausa(0.8)
            cb, antes = fila_fp(snap(wref))
            out['antes'] = antes
            if cb and not antes:
                T(SL + 'Click', {'ref': cb})
                pausa(0.5)
            out['marcado_ui'] = fila_fp(snap(wref))[1]
        elif PASO == 'cerrar':
            vs = T(SL + 'Windows', {'action': 'list'})
            lst = json.loads(vs) if isinstance(vs, str) else vs
            idx = [w['index'] for w in lst if w.get('title') == nom and w['index'] > 0]
            out['cerrado'] = str(T(SL + 'Windows', {'action': 'close', 'index': idx[0]})) if len(idx) == 1 else 'no %s' % idx
            if OBS:
                T(SL + 'Unobserve', {'identifier': OBS})
        elif PASO == 'guardar':
            out['sucio'] = str(T(AS + 'is_dirty', {'asset_path': M}))
            out['guardado'] = str(T(AS + 'save_assets', {'asset_paths': [M]}))
            out['sucio_despues'] = str(T(AS + 'is_dirty', {'asset_path': M}))
    except BaseException as e:
        out['err'] = str(e)[:300]
    return out
