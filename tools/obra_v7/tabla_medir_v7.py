"""tabla_medir_v7.py (2026-11-23, QA) - tabla por tramo de una medicion de la V7 en el Quest (la llama medir_v7.sh).

  python tools/obra_v7/tabla_medir_v7.py <carpeta out> <tag> <pasadas>
  python tools/obra_v7/tabla_medir_v7.py --log <medir_*.log> [--log <otro>]   (un log suelto, p. ej. para probar la tabla)

Reparte cada linea de VrApi (FPS=a/b ... Stale=n ... App=x ms) en el tramo de la ultima "OBRA SMOKE: fase F etapa K".
Fases del director de la Obra (tracker BP_Obra_SC): 9 Hall · 0 abre la etapa (velo, titulo) · 4-7 etapa · 8 carga ·
2 cierra la etapa · 10-11 carga final y regreso · 12 resultados · 13 salida del Hall · 14 creditos · 15 fundido.
Veredicto (PLAN-V7 §5): fps >= 71 y App <= 11,5 ms, y ademas el techo de App del tramo cuando el plan lo fija.
"""
import os, re, sys

ETAPAS = ["Entering", "Recognizing", "Loving", "Attracting", "Surrounding"]
TECHO_APP = {"Hall": 9.5, "Entering": 11.0, "Final (resultados y salida)": 10.0}   # PLAN-V7 §5 (el resto: 11,5)
ORDEN = ["Hall"] + ETAPAS + ["Cargas", "Final (negro y regreso)", "Final (resultados y salida)", "Creditos", "Transicion (velo)"]
FA = re.compile(r"OBRA SMOKE: fase (\d+) etapa (\d+)")
VR = re.compile(r"FPS=(\d+)/\d+.*?Stale=(\d+).*?App=([\d.]+)ms")


def tramo(f, k):
    if f is None or f == 9:
        return "Hall"
    if f in (0, 2, 3):
        return "Transicion (velo)"
    if 4 <= f <= 7:
        return ETAPAS[k] if k is not None and 0 <= k <= 4 else "Etapa ?"
    if f == 8:
        return "Cargas"
    if f in (10, 11):
        return "Final (negro y regreso)"
    if f in (12, 13):
        return "Final (resultados y salida)"
    return "Creditos"


def tabla(lp, titulo):
    f = k = None
    d = {}
    for line in open(lp, encoding="utf-8", errors="ignore"):
        m = FA.search(line)
        if m:
            f, k = int(m.group(1)), int(m.group(2))
            continue
        v = VR.search(line)
        if v:
            d.setdefault(tramo(f, k), []).append((int(v.group(1)), int(v.group(2)), float(v.group(3))))
    print("\n== %s ==" % titulo)
    print("%-28s %6s %5s %8s %8s %7s %5s %6s  %s" % ("tramo", "fps", "min", "App ms", "App max", "stale", "n", "techo", "veredicto"))
    for t in ORDEN:
        s = d.get(t)
        if not s:
            continue
        fps = sum(x[0] for x in s) / len(s); mn = min(x[0] for x in s)
        app = sum(x[2] for x in s) / len(s); amax = max(x[2] for x in s); st = sum(x[1] for x in s)
        techo = TECHO_APP.get(t, 11.5)
        if t.startswith("Transicion"):
            ver = "(se permiten repetidos)"
        else:
            ver = "OK" if fps >= 71 and app <= techo else "NO LLEGA"
        print("%-28s %6.1f %5d %8.2f %8.2f %7d %5d %6.1f  %s" % (t, fps, mn, app, amax, st, len(s), techo, ver))
    if not d:
        print("  (sin lineas de VrApi: revisar que el logcat tenga VrApi:I)")


def main():
    a = sys.argv[1:]
    if a and a[0] == "--log":
        logs = [a[i + 1] for i in range(len(a)) if a[i] == "--log"]
        for lp in logs:
            tabla(lp, os.path.basename(lp))
        return
    out, tag, n = a[0], a[1], int(a[2])
    for p in range(1, n + 1):
        lp = os.path.join(out, "medir_v7_%s_p%d.log" % (tag, p))
        if os.path.exists(lp):
            tabla(lp, "pasada %d" % p)


if __name__ == "__main__":
    main()
