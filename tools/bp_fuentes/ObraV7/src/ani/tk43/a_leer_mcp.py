import json
# tk43 a_leer (ANI): solo lectura. Que trajo MEC en _tmp43: SK, esqueleto, morphs (si se leen), tomas y su esqueleto.
# Regla 4: run() devuelve solo claves texto y valores simples.
AS = 'editor_toolset.toolsets.asset.AssetTools.'
OT = 'editor_toolset.toolsets.object.ObjectTools.'
F = '/Game/SoulCharger/ObraV7/Modelos/PaletaDibujo/_tmp43'
def T(name, payload):
    try:
        return execute_tool(name, json.dumps(payload))['returnValue']
    except BaseException as e:
        return 'ERR ' + str(e)[:160]
def run():
    out = {}
    lst = T(AS + 'find_assets', {'folder_path': F, 'name': '', 'recursive': True}) or []
    out['assets'] = json.dumps(lst)[:600]
    for p in (lst if isinstance(lst, list) else []):
        p = str(p); n = p.split('/')[-1]; ref = p + '.' + n
        cls = T(OT + 'get_class', {'instance': {'refPath': ref}})
        out['cls_' + n] = str(cls)[-40:]
        if n.endswith('_Skeleton'):
            continue
        if 'SkeletalMesh' in str(cls):
            out['skel_' + n] = json.dumps(T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': ['skeleton']}))[-110:]
            out['morphs_' + n] = json.dumps(T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': ['morphTargets']}))[:700]
        elif 'Anim' in str(cls):
            out['skel_' + n] = json.dumps(T(OT + 'get_properties', {'instance': {'refPath': ref}, 'properties': ['skeleton', 'sequenceLength']}))[-160:]
    return out
