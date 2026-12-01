# -*- coding: utf-8 -*-
"""build_almav7.py (ANI, V7-012 / V7-205) - BP_AlmaV7_SC: la piel de Alma, duplicado de BP_AlmaLab_SC.

No reimplementa el laboratorio: importa tools/alma_lab/unreal/build_almalab.py (VARS, FUNCS, tok/parse/ser/expand/idmap) y
solo declara lo que CAMBIA. Fuente de los grafos nuevos o reescritos: almav7_src.dsl (en esta carpeta).

  python build_almav7.py spec     -> out/ani/almav7_spec.json   (lo lee bp_builder: agrega las variables y funciones V7)
                                     out/ani/almav7_prune.json  (funciones y variables del laboratorio que se BORRAN)
  python build_almav7.py dsl      -> out/ani/almav7_dsl.json    (lo lee writer_mcp: vacia y escribe cada grafo de la lista)
                                     necesita out/ani/almav7_ids_raw.json (lo escribe ids_almav7_mcp.py en el editor)
  python build_almav7.py check    -> revisa sin editor que el .dsl expande y que no quedan macros sin expandir

Las rutas son las del estudio V7: nada se escribe fuera de VR_Test/Saved/ClaudeScripts/ObraV7/.
"""
import importlib.util
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", "..", "..", ".."))
OUT = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "out", "ani")
_sp = importlib.util.spec_from_file_location("build_almalab", os.path.join(RAIZ, "tools", "alma_lab", "unreal", "build_almalab.py"))
bal = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(bal)

BP = "/Game/SoulCharger/ObraV7/Blueprints/BP_AlmaV7_SC"
ALMA_C = "obj:/Game/SoulCharger/Core/Alma/BP_Alma_SC.BP_Alma_SC_C"
F, V, B = "float", "Vector", "bool"

# ---- lo que se BORRA del duplicado (memoria variante-por-duplicado-deja-basura: en la misma pasada, no despues)
DEL_FUNCS = ("LabAnchor LabAnim LabFinish LabQueued GoAppear GoDisappear GoMove Appear Disappear MoveNext Speak StopVoice "
             "LabPerf").split()
DEL_VARS = ("inDur outDur moveDur inStyle sfxIn sfxInVol vo voVol points pointScales bAnchorToHead bStartPresent "
            "bPerfSpeak bPerfMove Task NextTask TaskT PointIdx TmpK TmpN From To S0 S1 bPresent bAnchored bInRev bOutCurve "
            "TmpX TmpXe PerfT").split()

# ---- lo NUEVO
NEW_VARS = (bal.k("0-Driver", "Driver", ALMA_C) + bal.k("0-Driver", "V7JumpCm")
            + bal.k("Z-Estado", "DrvA", F, False) + bal.k("Z-Estado", "bDrvLeave bDrvTravel bJump bVozSuena", B, False)
            + bal.k("Z-Estado", "TmpV", V, False))
AC = "obj:/Script/Engine.AudioComponent"
NEW_FUNCS = ([(n, []) for n in "V7EdPlace V7Boot V7Follow V7HideOld V7Read V7Voice V7Anim".split()]
             + [("V7Pop", [("A", F, True)]),
                ("V7Sfx", [("A", F, True), ("Leave", B, True), ("Travel", B, True)]),
                ("V7VoiceOn", [("C", AC, True)])])
# grafos que se vacian y se escriben (el resto del laboratorio queda intacto)
REWRITE = ["UserConstructionScript", "LabBoot", "LabCmdLine", "LabTick"] + [n for n, _ in NEW_FUNCS]

VARS = [v for v in bal.VARS if v[0] not in DEL_VARS] + NEW_VARS
DEFAULTS = {"V7JumpCm": 30.0}


def blocks():
    src = open(os.path.join(AQUI, "almav7_src.dsl"), encoding="utf-8").read()
    out, cur = {}, None
    for line in src.splitlines():
        if line.startswith(";;@"):
            cur = line[3:].strip()
            cur = "UserConstructionScript" if cur == "ConstructionScript" else cur
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


def ids_or_guess():
    """ids reales (del editor) si existen; si no, los del laboratorio + una adivinanza para lo nuevo (solo para 'check')."""
    raw_p = os.path.join(OUT, "almav7_ids_raw.json")
    if os.path.exists(raw_p):
        bal.SAL, bal.VARS = OUT, VARS
        # idmap lee <SAL>/almalab_ids_raw.json: se le da una copia con ese nombre
        json.dump(json.load(open(raw_p, encoding="utf-8")), open(os.path.join(OUT, "almalab_ids_raw.json"), "w"))
        return bal.idmap(), True
    lab = json.load(open(os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "AlmaLab", "almalab_ids_raw.json"), encoding="utf-8"))
    for n, t, cat, ed, arr in NEW_VARS:
        key = n[1:] if (n.startswith("b") and n[1:2].isupper()) else n
        lab += ["Variables|%s|Get%s" % (cat, key), "Variables|%s|Set%s" % (cat, key)]
    json.dump(lab, open(os.path.join(OUT, "almalab_ids_raw.json"), "w"))
    bal.SAL, bal.VARS = OUT, VARS
    return bal.idmap(), False


def dsl(strict):
    ids, real = ids_or_guess()
    if strict and not real:
        sys.exit("falta out/ani/almav7_ids_raw.json (correr ids_almav7_mcp.py en el editor)")
    bl = blocks()
    codes = {}
    for name, lines in bl.items():
        forms = bal.parse(bal.tok("\n".join(lines)))
        codes[name] = "\n".join(bal.ser(bal.expand(f, ids)) for f in forms)
        for bad in ("(G ", "(S ", "(AR ", "(WR ", "(SS ", "(FOL ", "(FEAT ", "(MLC ", "(SETC "):
            if bad in codes[name]:
                sys.exit("sin expandir %s en %s" % (bad, name))
    faltan = [n for n in REWRITE if n not in codes]
    if faltan:
        sys.exit("faltan bloques: %s" % faltan)
    out = {"bp": BP + "." + BP.split("/")[-1], "order": REWRITE, "codes": codes, "evg": None, "ids_reales": real}
    json.dump(out, open(os.path.join(OUT, "almav7_dsl.json"), "w", encoding="utf-8"), indent=1)
    for n, c in codes.items():
        open(os.path.join(OUT, "g7_" + n + ".dsl"), "w", encoding="utf-8").write(c)
    print(len(codes), "grafos", "(ids reales)" if real else "(ids ADIVINADOS: solo sirve para revisar)")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "check"
    if what == "spec":
        json.dump({"bp": BP, "vars": NEW_VARS, "funcs": NEW_FUNCS, "defaults": DEFAULTS},
                  open(os.path.join(OUT, "almav7_spec.json"), "w", encoding="utf-8"))
        json.dump({"bp": BP, "del_funcs": DEL_FUNCS, "del_vars": DEL_VARS},
                  open(os.path.join(OUT, "almav7_prune.json"), "w", encoding="utf-8"), indent=1)
        print(len(NEW_VARS), "vars nuevas,", len(NEW_FUNCS), "funciones nuevas,", len(DEL_FUNCS), "funciones y",
              len(DEL_VARS), "variables a borrar")
    elif what == "dsl":
        dsl(True)
    elif what == "check":
        dsl(False)
