"""parse_mindperf.py <log.raw> (INT, TK-52b) - parte el logcat (VrApi + UE) del banco BP_MindPerf_SC de Test_V7Mind.
Cada fase CIERRA con "MINDPERF fase=<n> <nombre> dt_ms=<..> fps=<..>" (el promedio que midio el propio BP, sin los primeros
Skip 2 s). Las lineas VrApi ENTRE el cierre anterior y este son de esa fase; se descartan las de los primeros SKIP s.
Da por fase y pasada: dt_ms y fps del BP, App ms (mediana, p95), GPU%, FPS de VrApi y nivel/reloj de GPU.
Costo de una pieza = todo - su fase (las fases 2-5 quitan UNA pieza; 6 = solo Near; 7 = nada)."""
import re, sys, statistics as st
from datetime import datetime
T = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d+)")
MP = re.compile(r"MINDPERF fase=(\d+) (\w+) dt_ms=([\d.]+) fps=([\d.]+)")
VR = re.compile(r"FPS=(\d+)/\d+"); APP = re.compile(r"App=([\d.]+)ms"); GPUP = re.compile(r"GPU%=([\d.]+)")
LVL = re.compile(r"CPU\d/GPU=(\d+)/(\d+),(\d+)/(\d+)MHz")
SKIP = 2.0
def ts(line):
    m = T.match(line)
    return datetime.strptime("2026-" + m.group(1), "%Y-%m-%d %H:%M:%S.%f").timestamp() if m else None
buf, t_ini, seen, out = [], None, {}, []
for line in open(sys.argv[1], encoding="utf-8", errors="ignore"):
    t = ts(line)
    m = MP.search(line)
    if m:
        n, name, dt, fps = m.group(1), m.group(2), float(m.group(3)), float(m.group(4))
        seen[name] = seen.get(name, 0) + 1
        vals = [v for (tt, v) in buf if t_ini is None or tt - t_ini >= SKIP]
        app = [v[0] for v in vals]
        row = {'fase': n, 'nombre': name, 'pasada': seen[name], 'bp_dt_ms': dt, 'bp_fps': fps, 'n': len(app)}
        if app:
            sa = sorted(app)
            row.update(app_med=st.median(app), app_p95=sa[min(len(sa) - 1, int(round(0.95 * (len(sa) - 1))))],
                       gpu=st.median([v[1] for v in vals]), vr_fps=st.median([v[2] for v in vals]),
                       lvl=max(v[3] for v in vals), mhz=max(v[4] for v in vals))
        out.append(row); buf, t_ini = [], t
        continue
    if "MINDPERF config" in line:
        buf, t_ini = [], t; continue
    if t is None or "VrApi" not in line: continue
    a, g, f, l = APP.search(line), GPUP.search(line), VR.search(line), LVL.search(line)
    if a and f:
        buf.append((t, (float(a.group(1)), float(g.group(1)) if g else float('nan'), int(f.group(1)),
                        int(l.group(2)) if l else -1, int(l.group(4)) if l else -1)))
print("fase nombre pasada | BP dt_ms fps | VrApi App_med App_p95 GPU% FPS | GPUlvl MHz | n")
for r in out:
    print("%s %-16s %d | %7.2f %6.1f | %s" % (r['fase'], r['nombre'], r['pasada'], r['bp_dt_ms'], r['bp_fps'],
          ("%6.2f %6.2f %5.1f %4.0f | %d %d | %d" % (r['app_med'], r['app_p95'], r['gpu'], r['vr_fps'], r['lvl'], r['mhz'], r['n'])) if r['n'] else "(sin VrApi)"))
todo = [r for r in out if r['nombre'] == 'todo']
if todo:
    base = st.median([r['bp_dt_ms'] for r in todo])
    print("\ncosto por pieza (BP dt_ms, todo - fase):")
    for name in ['sin_ameba', 'sin_motas_ameba', 'sin_fluido', 'sin_cielo', 'solo_near', 'nada', 'ameba_vieja']:
        v = [r['bp_dt_ms'] for r in out if r['nombre'] == name]
        if v: print("  %-16s %+7.2f ms" % (name, base - st.median(v)))
