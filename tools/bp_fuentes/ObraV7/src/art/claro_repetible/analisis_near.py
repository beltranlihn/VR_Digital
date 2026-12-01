# analisis_near.py — corre SOLO layout() de tools/tunel_mind_v2/gen_scape.py (sin modificarlo: se lee y se ejecuta sin main())
# y mide la banda (y, z) que ocupan Near y NearBack "barridas" a lo largo de X: lo que una capa que se mueve en X no puede cruzar.
import sys, os, json, math
import numpy as np
src = open(sys.argv[sys.argv.index('--') + 1], encoding='utf-8').read()
src = src.replace('\nmain()\n', '\n')
sys.argv = ['x', '--', os.path.join(os.environ.get('TEMP', '.'), 'nada'), 'seed=5']
g = {'__name__': 'gs', '__file__': 'gen_scape.py'}
exec(compile(src, 'gen_scape.py', 'exec'), g)
g['layout']()
P = g['PRIMS']
r = {}
for fam in ('near', 'nearback', 'floor', 'mid', 'drops'):
    q = [p for p in P if p['fam'] == fam]
    r[fam] = dict(n=len(q), xmin=round(min(min(p['a'].x, p['b'].x) - p['r'] for p in q), 2), xmax=round(max(max(p['a'].x, p['b'].x) + p['r'] for p in q), 2),
                  zmin=round(min(min(p['a'].z, p['b'].z) - p['r'] for p in q), 2), zmax=round(max(max(p['a'].z, p['b'].z) + p['r'] for p in q), 2))
# banda barrida de near: por sector de 30 grados alrededor del eje X, rho min / max ocupado
near = [p for p in P if p['fam'] in ('near',)]
band = {}
for k in range(12):
    a0 = -180 + 30 * k
    rr = []
    for p in near:
        for c in (p['a'], p['b']):
            ph = math.degrees(math.atan2(c.z, c.y)); rho = math.hypot(c.y, c.z)
            dphi = (ph - (a0 + 15) + 180) % 360 - 180
            ang = math.degrees(math.asin(min(p['r'] / max(rho, 1e-3), 1)))
            if abs(dphi) <= 15 + ang:
                rr.append((rho - p['r'], rho + p['r']))
    band[a0] = (round(min(x for x, _ in rr), 2), round(max(y for _, y in rr), 2)) if rr else None
r['near_banda_rho_por_sector'] = band
print('AN ' + json.dumps(r))
