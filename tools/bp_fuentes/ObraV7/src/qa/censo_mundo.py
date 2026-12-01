import json
# censo_mundo.py (QA V7) - cuenta actores del mundo (editor o PIE) por paquete y por clase clave. Solo lee.
# SALIDA y PIE se editan antes de correr. PIE=True mira solo refs con UEDPIE.
SALIDA = 'censo'
PIE = False
CLAVES = ['BP_HallDirector_SC', 'BP_Obra_SC', 'BP_ObraV7_SC', 'BP_ObraMarcaV7_SC', 'BP_StageRunner_SC', 'BP_HallRunner_SC',
          'BP_Alma_SC', 'BP_SoulHUD3D_SC', 'BP_VRPawn_SC', 'BP_BreathStage_SC', 'BP_HeartManager_SC', 'BP_LovingCell_SC',
          'BP_Sequencer_SC', 'BP_TBDirector_NC', 'BP_BioHub']
R0 = 'C:/Users/beltr/Desktop/Alma Digital Studio/Projects/VR Unreal/VR_Test/Saved/ClaudeScripts/ObraV7/'
ST = 'editor_toolset.toolsets.scene.SceneTools.'
AS = 'editor_toolset.toolsets.asset.AssetTools.'
LOG = []


def T(n, p):
    try:
        return execute_tool(n, json.dumps(p))['returnValue']
    except BaseException as e:
        LOG.append(n.split('.')[-1] + ' :: ' + str(e)[:200])
        return None


def _run():
    out = {}
    try:
        acts = [x['refPath'] for x in (T(ST + 'find_actors', {'name': '', 'tag': '', 'collision_channels': []}) or [])]
        if PIE:
            acts = [a for a in acts if 'UEDPIE' in a]
        paq = {}
        cls = {}
        for a in acts:
            pk = a.split(':')[0]
            paq[pk] = paq.get(pk, 0) + 1
            nom = a.split('.')[-1]
            for c in CLAVES:
                if nom.startswith(c + '_C_'):
                    cls.setdefault(c, []).append(a)
        out = {'n': len(acts), 'por_paquete': paq, 'claves': {k: len(v) for k, v in cls.items()},
               'refs_claves': {k: v[:6] for k, v in cls.items()}}
    except BaseException as e:
        out['err'] = str(e)[:300]
    out['log'] = LOG[:10]
    T(AS + 'write_file', {'file_path': R0 + 'out/' + SALIDA + '.json', 'content': json.dumps(out, indent=1)})
    return {'n': out.get('n'), 'paquetes': out.get('por_paquete'), 'claves': out.get('claves'), 'err': out.get('err'), 'log': LOG[:3]}


def _plano(r):
    """Regla 4 del director (crash de las 15:57): el return lleva solo claves de texto y valores simples. Lo anidado va como texto
    JSON corto; el detalle completo esta en el .json que escribe el script."""
    if not isinstance(r, dict):
        r = {'resultado': r}
    o = {}
    for k, v in r.items():
        if v is None or isinstance(v, (str, bool, int, float)):
            o[str(k)] = v[:1500] if isinstance(v, str) else v
        else:
            try:
                o[str(k)] = json.dumps(v, ensure_ascii=True)[:1500]
            except BaseException:
                o[str(k)] = str(v)[:1500]
    return o


def run():
    return _plano(_run())
