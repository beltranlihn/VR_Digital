# tpl_lecturas.py - cuerpo del job 20 (LECTURAS DE CONFIRMACION de SPEC-CORRECCIONES-1 §9 paso 1). Solo lee: no crea, no conecta,
# no compila, no guarda. Escribe out/20_corr1_lect_comun.json (siempre) y out/20_corr1_lect_<nivel>.json (lo del nivel abierto).
# Se corre una vez en cada nivel de CFG['niveles'] (A abre cada uno con is_dirty antes del load_level); la parte comun se repite
# igual en todas (es barata). Lo que leen los jobs siguientes:
#   23c (V6_Recognizing)  <- 20_corr1_lect_L_Demo_Heart.json   (todas las propiedades del BP_BioHub de BDW)
#   28e (L_SoulCharger_V6) <- 20_corr1_lect_comun.json          (AmbClips de BP_Obra_SC)


def run():
    res = {'job': CFG['job']}
    try:
        lv = level_now()
        res['nivel'] = lv
        res['pie'] = pie_on()
        com = {'grafos': {}, 'chequeos': {}}
        # 3.1: el umbral del latido (bBioOk en la condicion de bHeartZone)
        for bp, fns in CFG['graphs'].items():
            for f in fns:
                s = read_dsl(bp + ':' + f)
                com['grafos'][bp.split('.')[-1] + '.' + f] = s
        hz = com['grafos'].get('BP_HeartManager_SC.HeartZoneFx') or ''
        com['chequeos']['HeartZoneFx_usa_BioOk'] = ('BioOk' in hz) if hz else 'sin lectura'
        for k, (bp, names) in CFG['cdos'].items():
            c = cdo_of(bp)
            com[k] = props(c, names) if c else 'sin CDO'
        com['variables'] = {}
        for bp in CFG['bpvars']:
            com['variables'][bp.split('.')[-1]] = bp_vars(bp)
        # los VERIFICAR: find_node_types (y los pines) sin escribir nada
        com['verificar'] = {}
        for x in CFG['verif']:
            ok, r = T(BT + 'find_node_types', {'graph': {'refPath': x['graph']}, 'type_id_filter': x['id'], 'context_pins': []})
            hits = [str(gk(t, 'type_id', t)) if not isinstance(t, str) else t for t in (r or [])]
            e = {'exacto': x['id'] in hits, 'parecidos': hits[:6]}
            if x.get('pins'):
                ok, pp = T(BT + 'get_node_type_pins', {'graph': {'refPath': x['graph']}, 'type_id': x['id']})
                e['pines'] = str(pp)[:600]
            com['verificar'][x['id']] = e
        # las anclas de todas las cirugias (en seco)
        com['anclas'] = run_cirugias(CFG['ops'], True)
        com['anclas_mal'] = [a for a in com['anclas'] if gk(a, 'err')]
        write_json(CFG['out_dir'] + '20_corr1_lect_comun.json', {'nivel_al_leer': lv, 'comun': com, 'log': LOG[:40]})
        res['comun'] = {'anclas_mal': len(com['anclas_mal']), 'verificar_no_exactos': [k for k, v in com['verificar'].items() if not v['exacto']],
                        'HeartZoneFx_usa_BioOk': com['chequeos']['HeartZoneFx_usa_BioOk']}
        # lo del nivel abierto
        name = lv.split('/')[-1]
        spec = CFG['niveles'].get(lv)
        if spec is None:
            res['nivel_datos'] = 'nivel sin lecturas propias (%s): solo la parte comun' % name
        else:
            acts = actors()
            nd = {'n_actores': len(acts), 'clases': sorted(set(c for r, c in acts)), 'actores': {}, 'tags': {}}
            for a in spec.get('actores', []):
                refs = of_class(acts, a['cls'])
                if not refs:
                    nd['actores'][a['cls']] = None
                    continue
                for j, ref in enumerate(refs):
                    names = a['props']
                    if isinstance(names, str) and names.startswith('@vars:'):
                        names = bp_vars(names[6:])
                    d = props(ref, names) if names else {}
                    if a.get('xform'):
                        ok, t = T(AT + 'get_actor_transform', {'actor': {'refPath': ref}})
                        d['_transform'] = jl(t)
                    if a.get('bounds'):
                        ok, b = T(AT + 'get_actor_bounds', {'actor': {'refPath': ref}})
                        d['_bounds'] = jl(b)
                    if a.get('comps'):
                        ok, cs = T(AT + 'get_components', {'actor': {'refPath': ref}})
                        d['_comps'] = [rp(c).split('.')[-1] for c in (cs or [])]
                    d['_ref'] = ref
                    nd['actores'][a['cls'] + ('' if j == 0 else '#%d' % j)] = d
            for t in spec.get('tags', []):
                rs = tagged(t)
                nd['tags'][t] = []
                for r in rs:
                    ok, tr = T(AT + 'get_actor_transform', {'actor': {'refPath': r}})
                    nd['tags'][t].append({'ref': r, 'transform': jl(tr)})
            write_json(CFG['out_dir'] + '20_corr1_lect_%s.json' % name, {'nivel': lv, 'datos': nd, 'log': LOG[:40]})
            res['nivel_datos'] = {'n_actores': nd['n_actores'], 'leidos': {k: (v is not None) for k, v in nd['actores'].items()},
                                  'tags': {k: len(v) for k, v in nd['tags'].items()}}
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['nlog'] = len(LOG)
    return res
