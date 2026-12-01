"""smoke_obra_v6.py - prueba de humo de Soul Charger V6 entera, sin visor y sin Claude (copia adaptada de smoke_obra.py).

Lanza L_SoulCharger_V6 en modo juego (-game, sin visor) con:
  -V6Auto        los guiones de etapa simulan al usuario (zona forzada, notas, foco, trazo sintetico)
  -V6Speed=N     acelera el reloj del director (las mecanicas corren en tiempo real)
  -V6Start=N     (opcional, --start) arranca en una etapa: 0-4 etapa, 5 carga final, 6 resultados
  -V6Smoke       aviso al director de que es una prueba de humo (si lo lee, puede salir solo tras "V6 END";
                 si no lo lee, este script corta el proceso al ver "V6 END")
Lee el log mientras corre y comprueba (PLAN-DESARROLLO-V6 §1.8):
  - las marcas "V6 FASE <n> K=<K>" en este orden: 0, 1, y para K = 0..3: 2..9; para K = 4: 2..7 y 10..18;
  - "V6 CELL <nombre>" para las seis celdas (V6_Hall, V6_Entering, V6_Recognizing, V6_Loving, V6_Attracting,
    V6_Surrounding), en ese orden de primera aparicion (la segunda carga del Hall, en el viaje, se informa aparte);
  - "V6 END" al final;
  - ningun error de Blueprint.
Sale con codigo 0 si todo paso y 1 si algo fallo.

Uso:
  python tools/unreal/smoke_obra_v6.py                  # Speed 4, tope 30 min
  python tools/unreal/smoke_obra_v6.py --speed 6 --timeout 1500
  python tools/unreal/smoke_obra_v6.py --start 5        # solo el final (carga final, viaje, resultados, creditos)
  python tools/unreal/smoke_obra_v6.py --log ruta.log   # solo analiza un log ya escrito

Se puede correr con el editor abierto (es otro proceso). Guarda todo antes: el proceso -game lee los .uasset del disco.
Reporte en VR_Test/Saved/Smoke/smoke_v6_<fecha>.json (y el log al lado).
"""
import argparse, json, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
UPROJECT = os.path.join(ROOT, "VR_Test", "VR_Test.uproject")
EDITOR = os.environ.get("UE_EDITOR", r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe")
MAP = "/Game/SoulCharger/ObraV6/L_SoulCharger_V6"
OUTDIR = os.path.join(ROOT, "VR_Test", "Saved", "Smoke")

STAGES = ["Entering", "Recognizing", "Loving", "Attracting", "Surrounding"]
CELLS = ["V6_Hall", "V6_Entering", "V6_Recognizing", "V6_Loving", "V6_Attracting", "V6_Surrounding"]
FASE_NOMBRE = {0: "arranque", 1: "Hall", 2: "velo cierra", 3: "velo pleno", 4: "bienvenida", 5: "instrucciones",
               6: "practica", 7: "cierre", 8: "carga", 9: "invitacion", 10: "carga final", 11: "viaje",
               12: "regreso", 13: "resultados", 14: "explorar", 15: "compartir", 16: "salida",
               17: "constelacion", 18: "fin"}

# Marca del director (GoFase): "V6 FASE <n> K=<K>". Tolerante a espacios y a K negativo (antes de la primera etapa).
FASE = re.compile(r"V6 FASE\s+(\d+)(?:\s+K\s*=\s*(-?\d+))?")
CELL = re.compile(r"V6 CELL\s+(\w+)")
END = re.compile(r"V6 END")


def expected(start=-1):
    """Lista de (fase, K o None, nombre legible). K None = no se comprueba (fases 0 y 1 y el final)."""
    m = [(0, None, "arranque"), (1, None, "Hall")]
    for k in range(4):
        m += [(f, k, "%s: %s" % (STAGES[k], FASE_NOMBRE[f])) for f in range(2, 10)]
    m += [(f, 4, "%s: %s" % (STAGES[4], FASE_NOMBRE[f])) for f in range(2, 8)]
    m += [(f, None, "final: %s" % FASE_NOMBRE[f]) for f in range(10, 19)]
    if start < 0:
        return m
    # Arranque de debug: se exige desde la primera fase que tiene que pasar si o si en ese punto
    # (etapa N: el velo pleno que carga su celda; 5: la carga final; 6: los resultados).
    if start <= 4:
        i = next(j for j, e in enumerate(m) if e[0] == 3 and e[1] == start)
    elif start == 5:
        i = next(j for j, e in enumerate(m) if e[0] == 10)
    else:
        i = next(j for j, e in enumerate(m) if e[0] == 13)
    return m[i:]


def expected_cells(start=-1):
    if start < 0:
        return CELLS
    if start <= 4:
        return CELLS[start + 1:]
    return ["V6_Hall"]  # 5 y 6: el final carga el Hall


ERR = re.compile(r"Accessed None|Blueprint Runtime Error|Infinite loop|LogScript: Error|LogScript: Warning: Script Msg|Attempted to access|pending kill", re.I)
TS = re.compile(r"^\[(\d{4}\.\d\d\.\d\d-\d\d\.\d\d\.\d\d):(\d{3})\]")


def stamp(line):
    m = TS.match(line)
    if not m:
        return None
    t = time.strptime(m.group(1), "%Y.%m.%d-%H.%M.%S")
    return time.mktime(t) + int(m.group(2)) / 1000.0


def analyze(lines, start=-1):
    exp = expected(start); i = 0; hits = []; errors = []; t0 = None; traza = []
    cells_seen = []; cell_t = []; end_t = None; fuera_de_orden = []
    for line in lines:
        s = stamp(line)
        if s and t0 is None and "V6 " in line:
            t0 = s
        rel = round((s - t0) if (s and t0) else -1, 1)
        if ERR.search(line):
            errors.append(line.strip()[:300])
        mc = CELL.search(line)
        if mc:
            cells_seen.append(mc.group(1)); cell_t.append(rel)
        if END.search(line) and end_t is None:
            end_t = rel
        mf = FASE.search(line)
        if mf:
            f = int(mf.group(1)); k = int(mf.group(2)) if mf.group(2) is not None else None
            traza.append({"fase": f, "K": k, "pared_s": rel})
            if i < len(exp):
                ef, ek, name = exp[i]
                if f == ef and (ek is None or k == ek):
                    hits.append((name, rel)); i += 1
                else:
                    fuera_de_orden.append("esperaba fase %d K=%s, llego fase %d K=%s (%.1f s)" % (ef, ek, f, k, rel))
    missing = [e[2] for e in exp[i:]]
    # celdas: las esperadas, en orden de primera aparicion
    first = []
    for c in cells_seen:
        if c not in first:
            first.append(c)
    exp_c = expected_cells(start)
    cells_ok = [c for c in first if c in exp_c] == exp_c
    hall_vuelve = cells_seen.count("V6_Hall") >= (2 if start < 0 else 1)
    ok = not missing and not errors and cells_ok and end_t is not None
    return {"ok": ok, "hits": hits, "missing": missing, "fuera_de_orden": fuera_de_orden[:20],
            "celdas": list(zip(cells_seen, cell_t)), "celdas_ok": cells_ok, "celdas_esperadas": exp_c,
            "hall_en_el_viaje": hall_vuelve, "end_s": end_t,
            "errors": errors[:40], "n_errors": len(errors), "traza": traza}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--speed", type=float, default=4.0)
    ap.add_argument("--start", type=int, default=-1, help="-V6Start: 0-4 etapa, 5 carga final, 6 resultados")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--log", default=None, help="analizar un log existente en vez de lanzar")
    a = ap.parse_args()
    os.makedirs(OUTDIR, exist_ok=True)
    tag = time.strftime("%Y%m%d-%H%M%S")
    if a.log:
        logp = a.log
    else:
        logp = os.path.join(OUTDIR, "smoke_v6_%s.log" % tag)
        cmd = [EDITOR, UPROJECT, MAP, "-game", "-nohmd", "-windowed", "-ResX=960", "-ResY=540",
               "-V6Auto", "-V6Smoke", "-V6Speed=%g" % a.speed, "-log", "-abslog=" + logp, "-nosplash",
               "-unattended"]
        if a.start >= 0:
            cmd.append("-V6Start=%d" % a.start)
        # NO pasar -ini:EditorPerProjectUserSettings:...bAutoStartServer=False: el proceso -game GUARDA esa
        # config al salir y el editor deja de arrancar el servidor MCP (paso el 2026-10-02). Ver mcp_config.py.
        print("lanzando la V6 (Speed %g, start %d, tope %d s)..." % (a.speed, a.start, a.timeout), flush=True)
        p = subprocess.Popen(cmd)
        t_start = time.time(); seen = 0; t_end = None
        while p.poll() is None:
            time.sleep(5)
            if os.path.exists(logp):
                with open(logp, encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
                fl = [l for l in txt.splitlines() if "V6 FASE" in l or "V6 CELL" in l]
                if len(fl) != seen:
                    print("  %4d s  %s" % (time.time() - t_start, fl[-1].split("V6 ", 1)[-1][:80]), flush=True)
                    seen = len(fl)
                # La fase 18 vuelve a abrir el nivel (OpenLevel): al ver V6 END se corta el proceso, no se espera.
                if t_end is None and "V6 END" in txt:
                    t_end = time.time()
                    print("  V6 END: se cierra el proceso en 5 s", flush=True)
            if t_end is not None and time.time() - t_end > 5:
                p.kill()
                break
            if time.time() - t_start > a.timeout:
                print("TOPE de tiempo: se corta el proceso", flush=True)
                p.kill()
                break
    with open(logp, encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()
    r = analyze(lines, a.start)
    r["log"] = logp
    r["speed"] = a.speed
    r["start"] = a.start
    rep = os.path.join(OUTDIR, "smoke_v6_%s.json" % tag)
    with open(rep, "w", encoding="utf-8") as f:
        json.dump(r, f, indent=1, ensure_ascii=False)
    print("\n== PRUEBA DE HUMO V6: %s ==" % ("OK" if r["ok"] else "FALLO"))
    for name, t in r["hits"]:
        print("  %7.1f s  %s" % (t, name))
    if r["missing"]:
        print("  FALTAN (en orden): " + ", ".join(r["missing"][:8]) + (" ..." if len(r["missing"]) > 8 else ""))
    for x in r["fuera_de_orden"][:5]:
        print("  fuera de orden: " + x)
    print("  celdas: %s -> %s" % (" ".join(c for c, _ in r["celdas"]) or "(ninguna)", "OK" if r["celdas_ok"] else "FALLA"))
    print("  el Hall vuelve a cargarse en el viaje: %s" % ("si" if r["hall_en_el_viaje"] else "NO (revisar)"))
    print("  V6 END: %s" % ("%.1f s" % r["end_s"] if r["end_s"] is not None else "NO"))
    print("  errores de Blueprint: %d" % r["n_errors"])
    for e in r["errors"][:10]:
        print("    " + e)
    print("reporte: " + rep)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mcp_config; mcp_config.asegurar_autostart()
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
