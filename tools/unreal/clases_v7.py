"""clases_v7.py - control V7 del humo (director 11-23, después del crash de las 15:57): ninguna clase rota en ObraV7/Blueprints.

Cada Blueprint de /Game/SoulCharger/ObraV7/Blueprints (subcarpetas incluidas) se ABRE y se COMPILA con el commandlet del motor
CompileAllBlueprints, limitado a esa carpeta por una lista (-AllowListFile). Es otro proceso: no toca el editor abierto y no guarda nada.

Pasa si:
  - el commandlet dice "Loading and Compiling" para TODOS los Blueprints de la carpeta. El esperado se cuenta en los .uasset:
    los que tienen BlueprintGeneratedClass. Si compila menos, la lista está mal y un 0 no prueba nada;
  - 0 errores y 0 Blueprints que no cargan ("Compiling Completed with N errors and M warnings and K blueprints that failed to load").
Las advertencias se listan pero no hacen fallar.

Reglas: igual que el -game del humo, NO se corre con PIE en el editor (regla 2 del director). Lee los .uasset GUARDADOS.

Uso:
  python tools/unreal/clases_v7.py              # corre el commandlet (~1-3 min) e imprime el veredicto
  python tools/unreal/clases_v7.py --log x.log  # solo analiza un log ya escrito
"""
import argparse, glob, json, os, re, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
PROJ = os.path.join(ROOT, "VR_Test")
UPROJECT = os.path.join(PROJ, "VR_Test.uproject")
EDITOR_CMD = os.environ.get("UE_EDITOR_CMD", r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor-Cmd.exe")
CARPETA = os.path.join(PROJ, "Content", "SoulCharger", "ObraV7", "Blueprints")
OUTDIR = os.path.join(PROJ, "Saved", "Smoke")
LISTA_REL = "Saved/Smoke/clases_v7_lista.txt"        # el commandlet la busca relativa a ProjectDir

COMPILA = re.compile(r"Loading and Compiling: '(/Game/[^']+)'")
NO_CARGA = re.compile(r"Failed to Load : '(/Game/[^']+)'")
TOTAL = re.compile(r"Compiling Completed with (\d+) errors and (\d+) warnings and (\d+) blueprints that failed to load")
LINEA_ERR = re.compile(r"LogCompileAllBlueprintsCommandlet: Display: .*(?:\[Compiler\]|Error|error)", re.I)


def blueprints():
    """{ruta_objeto: archivo} de cada .uasset de la carpeta que es un Blueprint."""
    res = {}
    for f in sorted(glob.glob(os.path.join(CARPETA, "**", "*.uasset"), recursive=True)):
        with open(f, "rb") as h:
            b = h.read()
        if b"BlueprintGeneratedClass" not in b:
            continue
        rel = os.path.relpath(f, os.path.join(PROJ, "Content")).replace("\\", "/")[:-len(".uasset")]
        nom = rel.split("/")[-1]
        res["/Game/%s.%s" % (rel, nom)] = f
    return res


def analizar(lines, esperados):
    compilados = sorted(set(m.group(1) for l in lines for m in [COMPILA.search(l)] if m))
    no_cargan = sorted(set(m.group(1) for l in lines for m in [NO_CARGA.search(l)] if m))
    tot = None
    for l in lines:
        m = TOTAL.search(l)
        if m:
            tot = [int(m.group(1)), int(m.group(2)), int(m.group(3))]
    # la lista de "Assets With Errors or Warnings" del final (lineas de Warning entre las dos barras)
    con_aviso, dentro = [], False
    for l in lines:
        if "Assets With Errors or Warnings" in l:
            dentro = True
            continue
        if dentro and "End of Asset List" in l:
            break
        if dentro:
            m = re.search(r"(/Game/\S+)", l)
            if m:
                con_aviso.append(m.group(1))
    mensajes = [l.split("Display: ", 1)[-1][:200] for l in lines if LINEA_ERR.search(l) and "Loading and Compiling" not in l][:20]
    faltan = sorted(set(esperados) - set(compilados))
    ok = tot is not None and tot[0] == 0 and tot[2] == 0 and not no_cargan and not faltan
    return {"ok": ok, "esperados": len(esperados), "compilados": len(compilados), "faltan": faltan,
            "errores": None if tot is None else tot[0], "advertencias": None if tot is None else tot[1],
            "no_cargan": no_cargan or (None if tot is None else ([] if tot[2] == 0 else ["%d sin nombre" % tot[2]])),
            "con_error_o_aviso": con_aviso, "mensajes": mensajes,
            "nota": None if tot is not None else "el commandlet no llegó al resumen (¿se cortó?)"}


def revisar(timeout=900, log=None):
    esp = blueprints()
    os.makedirs(OUTDIR, exist_ok=True)
    if log is None:
        with open(os.path.join(PROJ, LISTA_REL), "w", encoding="ascii") as f:
            f.write("\n".join(esp.keys()) + "\n")
        log = os.path.join(OUTDIR, "clases_v7_%s.log" % time.strftime("%Y%m%d-%H%M%S"))
        cmd = [EDITOR_CMD, UPROJECT, "-run=CompileAllBlueprints", "-AllowListFile=" + LISTA_REL, "-unattended", "-nosplash",
               "-nullrhi", "-nop4", "-abslog=" + log]
        print("compilando %d Blueprints de ObraV7/Blueprints (commandlet, sin tocar el editor)..." % len(esp), flush=True)
        try:
            subprocess.run(cmd, timeout=timeout)
        except subprocess.TimeoutExpired:
            print("TOPE de tiempo del commandlet", flush=True)
    with open(log, encoding="utf-8", errors="ignore") as f:
        lines = f.read().splitlines()
    r = analizar(lines, list(esp.keys()))
    r["log"] = log
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=None)
    ap.add_argument("--timeout", type=int, default=900)
    a = ap.parse_args()
    r = revisar(a.timeout, a.log)
    print("== CLASES V7 (ObraV7/Blueprints abre y compila): %s ==" % ("OK" if r["ok"] else "FALLA"))
    print(json.dumps({k: v for k, v in r.items() if k != "mensajes"}, ensure_ascii=False, indent=1))
    for m in r["mensajes"]:
        print("  " + m)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import mcp_config; mcp_config.asegurar_autostart()
    sys.exit(0 if r["ok"] else 1)


if __name__ == "__main__":
    main()
