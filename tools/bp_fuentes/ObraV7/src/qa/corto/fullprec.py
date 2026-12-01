import json, re
# fullprec.py (QA V7, 2026-11-23 22:40) - TK-48b: marcar "Use Full Precision UVs" (LOD 0, Build Settings) en 7 mallas con el
# SlateInspectorToolset, porque los clics de computer-use no le llegan al editor de mallas. Corto, return plano (regla 4), sin PIE.
# Un PASO por llamada; los refs de Slate se leen en el paso anterior (Snapshot filtrado ADENTRO del script: el arbol entero no
# vuelve al contexto).
#   PASO 'leer'    : propiedad de la malla por ObjectTools (control): SM -> SourceModels[0].BuildSettings.bUseFullPrecisionUVs ·
#                    SK -> LODInfo[0].BuildSettings.bUseFullPrecisionUVs. Se pide UNA propiedad por llamada directa (si no se puede
#                    leer, el error no se come otras lecturas).
#   PASO 'abrir'   : EditorAppToolset.OpenEditorForAsset(MALLA) -> Windows(list): devuelve las ventanas (indice y titulo) para saber si
#                    el editor salio flotante (ventana propia) o como pestaña de la principal.
#   PASO 'buscar'  : Observe + Snapshot de la ventana del editor (VENTANA_REF) y devuelve SOLO las lineas que contienen las PALABRAS
#                    (search, full precision, apply changes, build settings, lod 0) con su ref.
#   PASO 'filtrar' : Type(REF_BUSCADOR, "full precision") -> Snapshot filtrado otra vez (aparece la fila del checkbox).
#   PASO 'marcar'  : Click(REF_CHECK) -> Snapshot filtrado de la fila (estado del checkbox: control positivo en la UI).
#   PASO 'aplicar' : solo SM: Click(REF_APLICAR) ("Apply Changes") -> espera -> Snapshot filtrado.
#   PASO 'guardar' : AssetTools.save_assets con la ruta EXPLICITA de la malla (nunca lista vacia).
#   PASO 'cerrar'  : si el editor es una ventana propia: Windows(close, INDICE) solo si el titulo contiene el nombre de la malla y no es
#                    la principal; si es pestaña: Click(REF_CERRAR_TAB) leido en 'buscar'. Unobserve.
# Control positivo: 'leer' antes (false esperado) y despues de 'guardar' (true). Si ObjectTools no puede leer la propiedad, queda el
# estado del checkbox releido en el Snapshot despues de marcar y despues de reabrir el editor (segundo control, en otra apertura).
PASO = 'leer'
MALLA = '/Game/SoulCharger/ObraV7/Modelos/PlataformaEscaneo/SM_ScanPlat_SC'
VENTANA_REF = ''
REF_BUSCADOR = ''
REF_CHECK = ''
REF_APLICAR = ''
INDICE = -1
PALABRAS = ['search', 'full precision', 'apply changes', 'build settings', 'lod 0', 'lod0', 'checkbox', 'close']
SL = 'SlateInspectorToolset.SlateInspectorToolset.'
EA = 'EditorToolset.EditorAppToolset.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []


def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200]); return None


def obj():
    n = MALLA.split('/')[-1]
    return MALLA + '.' + n


def filtra(snap, palabras=None, n=40):
    palabras = palabras or PALABRAS
    out = []
    for l in str(snap or '').splitlines():
        ll = l.lower()
        if any(p in ll for p in palabras):
            out.append(l.strip()[:220])
        if len(out) >= n:
            break
    return out


def espera(seg):
    import time
    t = time.time()
    while time.time() - t < seg:
        pass


def _run():
    out = {'paso': PASO, 'malla': MALLA.split('/')[-1]}
    sk = MALLA.split('/')[-1].startswith('SK_')
    if PASO == 'leer':
        prop = 'LODInfo' if sk else 'SourceModels'
        v = T(OT + 'get_properties', {'instance': {'refPath': obj()}, 'properties': [prop]})
        s = json.dumps(v) if not isinstance(v, str) else v
        m = re.findall(r'"?b?[Uu]seFullPrecisionUVs"?\s*\\?"?\s*:\s*(true|false)', s)
        out['prop'] = prop
        out['bUseFullPrecisionUVs'] = ','.join(m) if m else 'sin leer'
        out['crudo'] = s[:600] if not m else ''
    elif PASO == 'abrir':
        out['abrio'] = str(T(EA + 'OpenEditorForAsset', {'assetPath': MALLA}))
        espera(1.5)
        out['ventanas'] = str(T(SL + 'Windows', {'action': 'list'}))[:1200]
    elif PASO == 'buscar':
        out['observer'] = str(T(SL + 'Observe', {'ref': VENTANA_REF, 'maxDepth': 40}))
        espera(0.4)
        out['lineas'] = filtra(T(SL + 'Snapshot', {'ref': VENTANA_REF, 'maxDepth': 40}))
    elif PASO == 'filtrar':
        out['tipeo'] = T(SL + 'Type', {'ref': REF_BUSCADOR, 'text': 'full precision', 'submit': False})
        espera(0.6)
        out['lineas'] = filtra(T(SL + 'Snapshot', {'ref': VENTANA_REF, 'maxDepth': 40}))
    elif PASO == 'marcar':
        out['clic'] = T(SL + 'Click', {'ref': REF_CHECK})
        espera(0.4)
        out['lineas'] = filtra(T(SL + 'Snapshot', {'ref': VENTANA_REF, 'maxDepth': 40}), ['full precision', 'checked', 'apply changes'])
    elif PASO == 'aplicar':
        out['clic'] = T(SL + 'Click', {'ref': REF_APLICAR})
        espera(2.0)
        out['lineas'] = filtra(T(SL + 'Snapshot', {'ref': VENTANA_REF, 'maxDepth': 40}), ['full precision', 'checked', 'apply changes'])
    elif PASO == 'guardar':
        if not MALLA.startswith('/Game/SoulCharger/ObraV7/Modelos/'):
            out['err'] = 'ruta fuera de ObraV7/Modelos: no se guarda'
        else:
            out['guardado'] = str(T(AS + 'save_assets', {'asset_paths': [MALLA]}))
    elif PASO == 'cerrar':
        vs = T(SL + 'Windows', {'action': 'list'})
        out['ventanas'] = str(vs)[:800]
        nom = MALLA.split('/')[-1]
        try:
            lst = json.loads(vs) if isinstance(vs, str) else (vs or [])
        except BaseException:
            lst = []
        tit = ''
        for w in lst if isinstance(lst, list) else []:
            if isinstance(w, dict) and w.get('index') == INDICE:
                tit = str(w.get('title', w.get('name', '')))
        if INDICE > 0 and nom in tit:
            out['cerrado'] = T(SL + 'Windows', {'action': 'close', 'index': INDICE})
        else:
            out['cerrado'] = 'NO: el indice %s no es una ventana propia de %s (titulo "%s")' % (INDICE, nom, tit)
        if VENTANA_REF:
            T(SL + 'Unobserve', {'identifier': VENTANA_REF})
    out['log'] = LOG[:4]
    return out


def run():
    r = _run()
    return {str(k): (v if (v is None or isinstance(v, (str, bool, int, float))) else json.dumps(v)[:1500]) for k, v in r.items()}
