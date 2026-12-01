# -*- coding: utf-8 -*-
"""ids_lista.py (ANI) - saca de un *_dsl.json TODOS los type_id de nodos que usa (cabezas "Algo|Otro|...") para comprobarlos
en el editor ANTES de escribir (ids_check_mcp.py). Un id que no existe hace fallar el write entero de ese grafo.
Uso: python ids_lista.py armadov7  |  python ids_lista.py almav7   -> out/ani/<x>_ids_check.json
"""
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(AQUI, "..", "..", "out", "ani"))
FORMAS = {"if", "elif", "else", "for", "while", "bind", "select", "fn", "event", "range", "and", "or", "xor", "not", "neg"}

if __name__ == "__main__":
    x = sys.argv[1]
    d = json.load(open(os.path.join(OUT, x + "_dsl.json"), encoding="utf-8"))
    txt = "\n".join(list(d["codes"].values()) + [d.get("evg") or ""])
    heads = sorted(set(h for h in re.findall(r"\(([A-Za-z][^\s()]*\|[^\s()]*(?:\([^\s()]*\))?)", txt)
                       if not h.startswith("CallFunction|") and h not in FORMAS))
    graph = d["bp"] + ":" + d["order"][0]
    json.dump({"graph": graph, "ids": heads}, open(os.path.join(OUT, x + "_ids_check.json"), "w", encoding="utf-8"), indent=1)
    print(len(heads), "ids a comprobar en", graph)
