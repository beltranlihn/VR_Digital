import json, re
# fullprec_tangentes.py (QA 03:10, TK-53b) - por malla, en una llamada (< 30 s):
#  1) vertices LOD0 antes (StaticMeshTools.get_vertex_count) y estado de Use Full Precision UVs / Recompute Normals / Recompute Tangents;
#  2) marca Full Precision -> Apply Changes (Build Settings) -> vertices;
#  3) apaga Recompute Normals y Recompute Tangents -> Apply Changes -> vertices;
#  4) si los vertices NO bajan (> 0,98 de los del paso 2), vuelve Recompute Normals/Tangents a como estaban y aplica (Full Precision queda);
#  5) relee todo, guarda SOLO esa ruta, cierra su ventana.
M = '/Game/SoulCharger/ObraV7/Modelos/MindClaro/SM_AmebaQLite_SC'
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
SM = 'editor_toolset.toolsets.static_mesh.StaticMeshTools.'
REVERTIR = True   # TK-56b: False = Recompute Tangents queda OFF aunque el numero no cambie (pedido del director)
ETIQ = ['Use Full Precision UVs', 'Recompute Normals', 'Recompute Tangents']
LOG = []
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
def fila(lines, etiqueta):
    for i, l in enumerate(lines):
        if ('text "%s"' % etiqueta) in l:
            for x in lines[i + 1: i + 4]:
                if x.strip().startswith('checkbox'):
                    return ref_de(x), ('[checked]' in x or ', checked]' in x)
    return None, None
def filtrar(tb, wref, texto):
    T(SL + 'Click', {'ref': tb})
    T(SL + 'PressKey', {'key': 'Ctrl+A'})
    T(SL + 'PressKey', {'key': 'BackSpace'})
    T(SL + 'Type', {'ref': tb, 'text': texto, 'submit': False})
    pausa(0.8)
    return snap(wref)
def vertices():
    try:
        return int(T(SM + 'get_vertex_count', {'mesh': {'refPath': M + '.' + M.split('/')[-1]}, 'lod': 0}))
    except BaseException as e:
        LOG.append(str(e)[:120])
    return None
def estados(tb, wref):
    lines = filtrar(tb, wref, 'recompute')
    out = {}
    for e in ETIQ[1:]:
        out[e] = fila(lines, e)
    lines = filtrar(tb, wref, 'full precision')
    out[ETIQ[0]] = fila(lines, ETIQ[0])
    return out
def aplicar(tb, wref):
    titulo, elegido = '', None
    for l in filtrar(tb, wref, 'apply'):
        s = l.strip()
        if (s.startswith('text "') or s.startswith('generic "')) and 'Apply' not in s:
            titulo = s.split('"')[1]
        if s.startswith('button "Apply Changes"') and elegido is None and 'Build Settings' in titulo and 'disabled' not in s:
            elegido = ref_de(s)
    if elegido:
        T(SL + 'Click', {'ref': elegido})
        pausa(3.0)
    return elegido
def poner(tb, wref, etiqueta, valor, filtro):
    cb, v = fila(filtrar(tb, wref, filtro), etiqueta)
    if cb is not None and v != valor:
        T(SL + 'Click', {'ref': cb})
        pausa(0.4)
    return fila(snap(wref), etiqueta)[1]
def run():
    out = {'malla': M.split('/')[-1]}
    nom = M.split('/')[-1]
    obs = None
    try:
        out['v_antes'] = vertices()
        T('EditorToolset.EditorAppToolset.OpenEditorForAsset', {'assetPath': M})
        pausa(1.5)
        wref = None
        for l in snap(''):
            if l.strip().startswith('window "%s"' % nom):
                wref = ref_de(l)
        if not wref:
            out['err'] = 'sin ventana'
            return out
        obs = str(T(SL + 'Observe', {'ref': wref, 'maxDepth': 60}))
        pausa(0.5)
        tb = None
        for l in snap(wref):
            if l.strip().startswith('textbox "Search"') and tb is None:
                tb = ref_de(l)
        e0 = estados(tb, wref)
        out['antes'] = {k: v[1] for k, v in e0.items()}
        poner(tb, wref, ETIQ[0], True, 'full precision')
        out['apply1'] = aplicar(tb, wref)
        out['v_fp'] = vertices()
        rn = poner(tb, wref, 'Recompute Normals', False, 'recompute')
        rt = poner(tb, wref, 'Recompute Tangents', False, 'recompute')
        out['apply2'] = aplicar(tb, wref)
        out['v_sin_recompute'] = vertices()
        if REVERTIR and out['v_fp'] and out['v_sin_recompute'] and out['v_sin_recompute'] > 0.98 * out['v_fp']:
            poner(tb, wref, 'Recompute Normals', out['antes']['Recompute Normals'], 'recompute')
            poner(tb, wref, 'Recompute Tangents', out['antes']['Recompute Tangents'], 'recompute')
            out['apply3_revertido'] = aplicar(tb, wref)
            out['v_final'] = vertices()
        else:
            out['v_final'] = out['v_sin_recompute']
        e1 = estados(tb, wref)
        out['despues'] = {k: v[1] for k, v in e1.items()}
        out['guardado'] = str(T('editor_toolset.toolsets.asset.AssetTools.save_assets', {'asset_paths': [M]}))
    except BaseException as e:
        out['err'] = str(e)[:300]
    finally:
        try:
            vs = T(SL + 'Windows', {'action': 'list'})
            lst = json.loads(vs) if isinstance(vs, str) else vs
            idx = [w['index'] for w in lst if w.get('title') == nom and w['index'] > 0]
            if len(idx) == 1:
                out['cerrado'] = str(T(SL + 'Windows', {'action': 'close', 'index': idx[0]}))
            if obs:
                T(SL + 'Unobserve', {'identifier': obs})
        except BaseException as e:
            out['err_cierre'] = str(e)[:200]
    out['log'] = LOG[:3]
    return {str(k): (v if (v is None or isinstance(v, (str, bool, int, float))) else json.dumps(v)[:1500]) for k, v in out.items()}
