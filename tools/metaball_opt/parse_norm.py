"""parse_norm.py <raw> - como parse_mbperf, pero ademas normaliza App al reloj de GPU de 456 MHz (App * MHz/456): el sistema sube
el nivel de GPU con la carga, y entre fases a distinto reloj los ms crudos no se pueden restar."""
import re, sys, statistics as st
from datetime import datetime
T = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d+)"); MB = re.compile(r"MBPERF fase=(\w+)")
APP = re.compile(r"App=([\d.]+)ms"); LVL = re.compile(r"CPU\d/GPU=(\d+)/(\d+),(\d+)/(\d+)MHz"); FPS = re.compile(r"FPS=(\d+)/")
GP = re.compile(r"GPU%=([\d.]+)")
def ts(l):
    m = T.match(l); return datetime.strptime("2026-" + m.group(1), "%Y-%m-%d %H:%M:%S.%f").timestamp() if m else None
ph = t0 = None; seen = {}; rows = {}
for l in open(sys.argv[1], encoding="utf-8", errors="ignore"):
    t = ts(l); m = MB.search(l)
    if m: ph, t0 = m.group(1), t; seen[ph] = seen.get(ph, 0) + 1; continue
    if ph is None or t is None or "VrApi" not in l or t - t0 < 6: continue
    a, v, f, g = APP.search(l), LVL.search(l), FPS.search(l), GP.search(l)
    if a and v and f:
        rows.setdefault((ph, seen[ph]), []).append((float(a.group(1)), float(a.group(1)) * int(v.group(4)) / 456.0, int(v.group(4)), int(f.group(1)), float(g.group(1)) if g else 0))
order = []
for k in rows:
    if k[0] not in order: order.append(k[0])
res = {}
print("%-16s %3s %8s %8s %10s %6s %5s %s" % ("fase", "pas", "App med", "App p95", "App@456", "GPU%", "FPS", "MHz"))
for p in order:
    for k in sorted(x for (q, x) in rows if q == p):
        s = rows[(p, k)]
        if len(s) < 8: continue
        app = sorted(x[0] for x in s); nn = [x[1] for x in s]
        res.setdefault(p, []).append(st.median(nn))
        print("%-16s %3d %8.2f %8.2f %10.2f %6.2f %5.1f %s" % (p, k, st.median(app), app[int(0.95 * (len(app) - 1))], st.median(nn), st.median(x[4] for x in s), st.mean(x[3] for x in s), sorted(set(x[2] for x in s))))
print("medianas normalizadas a 456 MHz:", {k: [round(x, 2) for x in v] for k, v in res.items()})
