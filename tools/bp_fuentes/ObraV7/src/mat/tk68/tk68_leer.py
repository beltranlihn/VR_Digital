import json
# tk68_leer.py (MAT, TK-68) · polvo de la galeria Hall4. PASO 1: duplica (idempotente) NS_HallDust_SC -> ObraV7/VFX/NS_GaleriaPolvo_SC
# y M_HallDust_SC -> ObraV7/VFX/M_GaleriaPolvo_SC (los originales del Hall NO se tocan) y LEE: el material (expresiones, Custom,
# coleccion HallLight) y el Niagara (resumen + topologia de cada emisor: modulos e inputs). No cambia nada mas. < 60 s, sin PIE.
# Base: tools/bp_fuentes/Hall/hall_spacedust.py (el duplicado de 2026-09-30, mismo patron).
NS_NAME, M_NAME = 'NS_HallDust_SC', 'M_HallDust_SC'
DST = '/Game/SoulCharger/ObraV7/VFX/'
N_DST, M_DST = DST + 'NS_GaleriaPolvo_SC', DST + 'M_GaleriaPolvo_SC'
OUT = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/out/mat/tk68_leer.json'
MT = 'editor_toolset.toolsets.material.MaterialTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
NS = 'NiagaraToolsets.NiagaraToolset_System.'
LOG = []
def T(name, payload):
    try:
        return True, execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        LOG.append(name.split('.')[-1] + ' :: ' + str(e)[:220])
        return False, None
def G(ref, props):
    ok, v = T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': props})
    try:
        return json.loads(v) if isinstance(v, str) else v
    except BaseException:
        return None
def rp(x):
    return x['refPath'] if isinstance(x, dict) and 'refPath' in x else str(x)
def full(p):
    return p + '.' + p.split('/')[-1]
def find(name):
    ok, r = T(AS + 'find_assets', {'folder_path': '/Game/SoulCharger', 'name': name, 'recursive': True})
    r = [x for x in (r or []) if x.split('/')[-1] == name]
    return r[0] if r else None
def run():
  try:
    if T('EditorToolset.EditorAppToolset.IsPIERunning', {})[1] is not False:
        return {'err': 'PIE'}
    out = {'nivel': T('editor_toolset.toolsets.scene.SceneTools.get_current_level', {})[1]}
    n_src, m_src = find(NS_NAME), find(M_NAME)
    out['src'] = [n_src, m_src]
    for src, dst in ((m_src, M_DST), (n_src, N_DST)):
        if src and not T(AS + 'exists', {'path': dst})[1]:
            out['dup_' + dst.split('/')[-1]] = T(AS + 'duplicate', {'path': src, 'new_path': dst})[0]
    mat = {}
    for e in (T(MT + 'get_expressions', {'material_or_function': {'refPath': full(M_DST)}})[1] or []):
        r = rp(e)
        n = r.split(':')[-1]
        if n.startswith('MaterialExpressionCustom'):
            mat[n] = G(r, ['Description', 'Code', 'Inputs'])
        elif 'Parameter' in n:
            mat[n] = G(r, ['ParameterName', 'DefaultValue', 'Collection'])
        else:
            mat[n] = None
    out['material'] = mat
    out['flags'] = G(full(M_DST), ['shadingModel', 'blendMode', 'twoSided', 'floatPrecisionMode'])
    ok, summ = T(NS + 'GetSystemSummary', {'system': {'refPath': full(N_DST)}})
    out['summary'] = summ
    topo = {}
    for em in ((summ or {}).get('emitters', []) if isinstance(summ, dict) else []):
        nm = em.get('name') or em.get('emitterName') or ''
        ref = {'system': {'refPath': full(N_DST)}, 'emitterName': nm, 'scriptName': '', 'moduleName': '', 'rendererIndex': -1, 'inputNameStack': []}
        ok, t = T(NS + 'GetEmitterTopology', {'emitterRef': ref})
        topo[str(em.get('name', len(topo)))] = t
    out['topologia'] = topo
    out['log'] = LOG[:20]
    T(AS + 'write_file', {'file_path': OUT, 'content': json.dumps(out, default=str)})
    return {'escrito': OUT, 'src': json.dumps(out['src']), 'n_emisores': len(topo), 'log': json.dumps(LOG[:8])}
  except BaseException as e:
    return {'err': 'run :: ' + str(e)[:300], 'log': json.dumps(LOG[:5])}
