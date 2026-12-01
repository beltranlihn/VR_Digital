"""parse_mbperf.py <log.raw> - parte el logcat (VrApi + UE) por las marcas "MBPERF fase=..." y da, por fase y por pasada,
App ms (mediana, p95), GPU%, FPS y nivel/reloj de la GPU. Descarta los primeros 6 s de cada fase (transicion de 2,5 s)."""
import re, sys, statistics as st
from datetime import datetime

T = re.compile(r"^(\d\d-\d\d \d\d:\d\d:\d\d\.\d+)")
MB = re.compile(r"MBPERF fase=(\w+)")
VR = re.compile(r"FPS=(\d+)/\d+")
APP = re.compile(r"App=([\d.]+)ms")
GPUP = re.compile(r"GPU%=([\d.]+)")
LVL = re.compile(r"CPU\d/GPU=(\d+)/(\d+),(\d+)/(\d+)MHz")
SKIP = 6.0

def ts(line):
    m = T.match(line)
    return datetime.strptime("2026-" + m.group(1), "%Y-%m-%d %H:%M:%S.%f").timestamp() if m else None

phase, t0, seen = None, None, {}
rows = {}   # (fase, pasada) -> lista de (app, gpu, fps, gpulvl, mhz)
for line in open(sys.argv[1], encoding="utf-8", errors="ignore"):
    t = ts(line)
    m = MB.search(line)
    if m:
        phase, t0 = m.group(1), t
        seen[phase] = seen.get(phase, 0) + 1
        continue
    if phase is None or t is None or "VrApi" not in line:
        continue
    if t - t0 < SKIP:
        continue
    a, g, f, l = APP.search(line), GPUP.search(line), VR.search(line), LVL.search(line)
    if not (a and f):
        continue
    rows.setdefault((phase, seen[phase]), []).append((float(a.group(1)), float(g.group(1)) if g else float("nan"), int(f.group(1)),
                                                    int(l.group(2)) if l else -1, int(l.group(4)) if l else -1))

def p95(v):
    v = sorted(v); return v[min(len(v) - 1, int(round(0.95 * (len(v) - 1))))]

ORDER = []
for (f, k) in rows:
    if f not in ORDER: ORDER.append(f)
import json, os
NOMBRES = {}
_vj = os.path.join(os.path.dirname(__file__), "..", "..", "VR_Test", "Saved", "ClaudeScripts", "metaball_opt", "variantes.json")
if os.path.exists(_vj): NOMBRES = json.load(open(_vj))
print("%-17s %3s %4s %8s %8s %7s %6s %6s %s" % ("fase", "pas", "n", "App med", "App p95", "GPU%", "FPS", "FPSmin", "GPU nivel/MHz"))
med = {}
for ph in ORDER:
    for k in sorted(p for (f, p) in rows if f == ph):
        s = rows[(ph, k)]
        app = [x[0] for x in s]
        gp = [x[1] for x in s if x[1] == x[1]]
        lv = sorted(set((x[3], x[4]) for x in s))
        med.setdefault(ph, []).append(st.median(app))
        print("%-17s %3d %4d %8.2f %8.2f %7.2f %6.1f %6d %s" % (NOMBRES.get(ph, ph), k, len(s), st.median(app), p95(app), st.median(gp) if gp else float("nan"),
              st.mean(x[2] for x in s), min(x[2] for x in s), lv))
print()
if "ninguno" in med:
    b = med["ninguno"]
    print("base (ninguno) por pasada:", ["%.2f" % x for x in b], " -> resolucion del instrumento ~ %.2f ms" % (max(b) - min(b) if len(b) > 1 else float("nan")))
    for ph in ORDER:
        if ph in med and ph != "ninguno":
            d = [m - bb for m, bb in zip(med[ph], b)]
            print("costo %-17s = %s ms (por pasada, mediana de App menos ninguno)" % (NOMBRES.get(ph, ph), ", ".join("%.2f" % x for x in d)))
