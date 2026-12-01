"""respaldo_hito.py (2026-11-23, QA) - respaldo de archivos de la V7 en cada hito verde (PLAN-V7 §1.2, BRIEFS QA paso 6).

Copia VR_Test/Content/SoulCharger/ObraV7/ (lo GUARDADO en disco) a _Deprecated/respaldo-v7/<HITO>/Content/ con un manifiesto
(ruta, tamano, sha1) y la base de git del momento. Solo LEE el contenido del proyecto: se puede correr con el editor abierto,
pero lo que no este guardado no entra (el dueno guarda antes). _Deprecated/ esta ignorada por git.

  python tools/obra_v7/respaldo_hito.py M0                 # crea _Deprecated/respaldo-v7/M0/ (no pisa uno existente)
  python tools/obra_v7/respaldo_hito.py M0 --verificar     # compara el respaldo M0 con lo que hay hoy en ObraV7/ (solo lee)

RESTAURAR no lo hace este script: exige Unreal CERRADO y lo decide el director (copiar <HITO>/Content/* encima de
VR_Test/Content/SoulCharger/ObraV7/ y borrar lo que el manifiesto no lista). Restaurar con el editor abierto deja assets
cargados que no coinciden con el disco y el proximo guardado los pisa.
"""
import argparse, hashlib, json, os, shutil, subprocess, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SRC = os.path.join(ROOT, "VR_Test", "Content", "SoulCharger", "ObraV7")
DST = os.path.join(ROOT, "_Deprecated", "respaldo-v7")


def sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def inventario(base):
    out = {}
    for d, _, fs in os.walk(base):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, base).replace("\\", "/")] = {"bytes": os.path.getsize(p), "sha1": sha1(p)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("hito", help="M0, M1, ... (nombre de la carpeta)")
    ap.add_argument("--verificar", action="store_true")
    a = ap.parse_args()
    dest = os.path.join(DST, a.hito)
    if not os.path.isdir(SRC):
        sys.exit("no existe " + SRC)
    if a.verificar:
        man = json.load(open(os.path.join(dest, "manifiesto.json"), encoding="utf-8"))
        hoy = inventario(SRC)
        viejo = man["archivos"]
        cambiados = sorted(k for k in viejo if k in hoy and hoy[k]["sha1"] != viejo[k]["sha1"])
        nuevos = sorted(k for k in hoy if k not in viejo)
        faltan = sorted(k for k in viejo if k not in hoy)
        print("respaldo %s (%s) contra ObraV7/ de hoy: %d iguales, %d cambiados, %d nuevos, %d que ya no estan" % (
            a.hito, man["hora"], len(viejo) - len(cambiados) - len(faltan), len(cambiados), len(nuevos), len(faltan)))
        for t, l in (("cambiado", cambiados), ("nuevo", nuevos), ("falta", faltan)):
            for k in l[:40]:
                print("  %-9s %s" % (t, k))
        return
    if os.path.exists(dest):
        sys.exit("ya existe %s: no se pisa un respaldo (usa otro nombre, p. ej. %s_b)" % (dest, a.hito))
    t0 = time.time()
    shutil.copytree(SRC, os.path.join(dest, "Content"))
    inv = inventario(os.path.join(dest, "Content"))
    org = inventario(SRC)
    distintos = sorted(k for k in org if k not in inv or inv[k]["sha1"] != org[k]["sha1"])
    git = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    man = {"hito": a.hito, "hora": time.strftime("%Y-%m-%d %H:%M:%S"), "origen": SRC, "head": head,
           "n_archivos": len(inv), "bytes": sum(v["bytes"] for v in inv.values()),
           "copia_distinta_del_origen": distintos, "archivos": inv}
    json.dump(man, open(os.path.join(dest, "manifiesto.json"), "w", encoding="utf-8"), indent=1)
    open(os.path.join(dest, "git_status.txt"), "w", encoding="utf-8").write(git)
    print("respaldo %s: %d archivos, %.1f MB en %.0f s -> %s" % (a.hito, len(inv), man["bytes"] / 1e6, time.time() - t0, dest))
    if distintos:
        # un archivo que cambio mientras se copiaba (alguien guardo): el respaldo no es una foto consistente
        print("ATENCION: %d archivos cambiaron durante la copia (alguien guardo): repetir con el editor quieto" % len(distintos))
        for k in distintos[:20]:
            print("  " + k)
        sys.exit(1)


if __name__ == "__main__":
    main()
