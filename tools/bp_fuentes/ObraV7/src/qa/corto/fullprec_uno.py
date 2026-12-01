import json, re
# fullprec_uno.py (QA 23:05, TK-48b) - una malla entera en una llamada (< 30 s): abrir -> buscar "full precision" -> leer el estado
# (antes) -> marcar -> releer -> filtrar "apply" -> Apply Changes de Build Settings -> releer (los widgets nuevos leen la malla) ->
# guardar SOLO esa ruta -> cerrar SOLO su ventana. Probado a mano paso a paso en SM_ScanPlat_SC (23:00-23:04).
M = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/SM_ScanPlatAros_SC'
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
                    return ref_de(x), ('[checked]' in x or ', checked]' in x or 'checked]' in x and 'unchecked' not in x)
    return None, None
def filtrar(tb, wref, texto):
    T(SL + 'Click', {'ref': tb})
    T(SL + 'PressKey', {'key': 'Ctrl+A'})
    T(SL + 'PressKey', {'key': 'BackSpace'})
    T(SL + 'Type', {'ref': tb, 'text': texto, 'submit': False})
    pausa(0.8)
    return snap(wref)
def run():
    out = {'malla': M.split('/')[-1]}
    nom = M.split('/')[-1]
    obs = None
    try:
        T('EditorToolset.EditorAppToolset.OpenEditorForAsset', {'assetPath': M})
        pausa(1.5)
        wref = None
        for l in snap(''):
            if l.strip().startswith('window "%s"' % nom):
                wref = ref_de(l)
        out['ventana'] = wref
        if not wref:
            out['err'] = 'no se abrio una ventana propia'
            return out
        obs = str(T(SL + 'Observe', {'ref': wref, 'maxDepth': 60}))
        pausa(0.5)
        tb = None
        for l in snap(wref):
            if l.strip().startswith('textbox "Search"') and tb is None:
                tb = ref_de(l)
        out['buscador'] = tb
        lines = filtrar(tb, wref, 'full precision')
        cb, antes = fila_fp(lines)
        out['antes'] = antes
        if cb is None:
            out['err'] = 'sin fila Use Full Precision UVs'
            out['muestra'] = json.dumps([l.strip()[:100] for l in lines if 'precision' in l.lower()][:6])
            return out
        if not antes:
            T(SL + 'Click', {'ref': cb})
            pausa(0.5)
        cb2, marcado = fila_fp(snap(wref))
        out['marcado_ui'] = marcado
        lines = filtrar(tb, wref, 'apply')
        titulo, elegido, botones = '', None, []
        for l in lines:
            s = l.strip()
            if (s.startswith('text "') or s.startswith('generic "')) and 'Apply' not in s:
                titulo = s.split('"')[1]
            if s.startswith('button "Apply Changes"'):
                botones.append([titulo[:30], 'disabled' in s, ref_de(s)])
                if elegido is None and 'Build Settings' in titulo and 'disabled' not in s:
                    elegido = ref_de(s)
        out['botones_apply'] = json.dumps(botones)[:400]
        out['apply'] = elegido
        if elegido:
            T(SL + 'Click', {'ref': elegido})
            pausa(3.0)
        cb3, despues = fila_fp(filtrar(tb, wref, 'full precision'))
        out['despues_relectura'] = despues
        if despues:
            out['guardado'] = str(T('editor_toolset.toolsets.asset.AssetTools.save_assets', {'asset_paths': [M]}))
        else:
            out['guardado'] = 'NO (no quedo marcado)'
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
    return {str(k): (v if (v is None or isinstance(v, (str, bool, int, float))) else json.dumps(v)[:1500]) for k, v in out.items()}
