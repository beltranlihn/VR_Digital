# tpl_partitura.py - cuerpo del job 22b: los tiempos de la tanda en DA_Partitura_V6 (regla 12: un tiempo no va como numero en un
# grafo). Va DESPUES de 21 (las filas nuevas tienen que existir en BP_PartituraV6_SC y estar compiladas) y de 22 (su CDO).
# Escribe solo el DA; un arreglo (Instr_Tope) se lee entero, se cambia el indice y se escribe entero. Relee todo al final.


def run():
    res = {'job': CFG['job']}
    try:
        if pie_on():
            res['err'] = 'PIE corriendo'
            return res
        da = CFG['da']
        names = list(CFG['valores'].keys()) + list(CFG['indices'].keys())
        antes = props(da, names)
        res['antes'] = antes
        res['ok'], res['fallan'] = [], []
        for k, v in CFG['valores'].items():
            (res['ok'] if set_one(da, k, v) else res['fallan']).append(k)
        for k, (i, v) in CFG['indices'].items():
            arr = gk(antes, k)
            if not isinstance(arr, list) or len(arr) <= i:
                res['fallan'].append('%s (lectura: %s)' % (k, str(arr)[:80]))
                continue
            arr = [float(x) for x in arr]
            arr[i] = v
            (res['ok'] if set_one(da, k, arr) else res['fallan']).append(k)
        res['despues'] = props(da, names)
        res['distintas'] = []
        for k, v in CFG['valores'].items():
            try:
                if abs(float(gk(res['despues'], k)) - v) > 1e-4:
                    res['distintas'].append(k)
            except BaseException:
                res['distintas'].append(k)
        for k, (i, v) in CFG['indices'].items():
            try:
                if abs(float(gk(res['despues'], k)[i]) - v) > 1e-4:
                    res['distintas'].append(k)
            except BaseException:
                res['distintas'].append(k)
        res['guardar'] = [CFG['da_pkg']]
    except BaseException as e:
        res['err'] = str(e)[:300]
    res['log'] = LOG[:30]
    write_json(CFG['out'], res)
    return {'job': CFG['job'], 'err': gk(res, 'err'), 'fallan': gk(res, 'fallan'), 'distintas': gk(res, 'distintas')}
