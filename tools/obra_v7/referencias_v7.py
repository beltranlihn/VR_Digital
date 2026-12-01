"""referencias_v7.py (2026-11-23, QA) - busca en los .uasset/.umap GUARDADOS de /Game/SoulCharger/ObraV7/ los nombres que
delatan que una copia sigue apuntando a la Obra: las celdas viejas, el nivel de reinicio, la Partitura vieja, el director viejo.

Es una busqueda de bytes sobre los binarios (memoria "buscar por sintoma": grep sobre .uasset), sin editor. No reemplaza al humo:
lo completa en lo que el humo no ve (el OpenLevel de la fase 15 no llega a correr en modo humo, porque el director sale antes
con QuitGame; y los ensayos de cada celda, que el humo no ejecuta).

Lectura: cada aparicion es una PISTA, no una sentencia (un comentario o una descripcion tambien contienen el nombre). Lo
esperable en el clon M0:
  - BP_ObraV7_SC: 0 celdas viejas, 0 'L_SoulCharger_Obra', 0 'DA_Partitura_Obra'.
  - L_SoulCharger_V7: 0 celdas viejas (la instancia del director con sus valores apuntando a las copias).
  - V7_<celda>: 0 'Test_<celda>' (el LevelName del ensayo nuevo) y 0 'DA_Partitura_Obra'.
Sale con 0 si no hay pistas, 1 si hay alguna, 2 si no existe la carpeta.

  python tools/obra_v7/referencias_v7.py [--json salida.json]
"""
import argparse, glob, json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
V7 = os.path.join(ROOT, "VR_Test", "Content", "SoulCharger", "ObraV7")
PISTAS = [
    ("celda vieja", rb"/Game/SoulCharger/(?:Hall|Mechanics/\w+)/Maps/Test_\w+"),
    ("nombre de celda vieja", rb"\bTest_(?:Hall|Breath|Heart|Mind|Sequencer|Draw)\b"),
    ("nivel de reinicio viejo", rb"L_SoulCharger_Obra"),
    ("partitura vieja", rb"DA_Partitura_Obra"),
    ("director viejo", rb"\bBP_Obra_SC\b"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", default=None)
    ap.add_argument("--carpeta", default=V7, help="otra carpeta (solo para el control: la de la Obra TIENE que dar pistas)")
    a = ap.parse_args()
    V7_ = a.carpeta
    if not os.path.isdir(V7_):
        print("no existe " + V7_)
        sys.exit(2)
    archivos = sorted(glob.glob(os.path.join(V7_, "**", "*.uasset"), recursive=True) + glob.glob(os.path.join(V7_, "**", "*.umap"), recursive=True))
    res = {}
    for f in archivos:
        b = open(f, "rb").read()
        hall = {}
        for nombre, rx in PISTAS:
            ms = re.findall(rx, b)
            if ms:
                ej = sorted(set(m.decode("ascii", "replace") for m in ms))[:6]
                hall[nombre] = {"n": len(ms), "ejemplos": ej}
        rel = os.path.relpath(f, V7_).replace("\\", "/")
        res[rel] = hall
    con = {k: v for k, v in res.items() if v}
    print("archivos revisados en ObraV7/: %d · con pistas: %d" % (len(res), len(con)))
    for k, v in con.items():
        print("  " + k)
        for n, d in v.items():
            print("    %-24s %4d  %s" % (n, d["n"], ", ".join(d["ejemplos"])))
    if a.json:
        json.dump({"carpeta": V7_, "archivos": len(res), "pistas": con}, open(a.json, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    sys.exit(1 if con else 0)


if __name__ == "__main__":
    main()
