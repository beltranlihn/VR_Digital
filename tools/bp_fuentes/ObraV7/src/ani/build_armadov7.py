# -*- coding: utf-8 -*-
"""build_armadov7.py (ANI, V7-011 / V7-104) - BPC_ArmadoV7_SC (ActorComponent) desde armadov7_src.dsl.

Reusa el expansor del laboratorio (tools/alma_lab/unreal/build_almalab.py: tok/parse/ser/expand) con un mapa de ids propio:
todas las variables van en la categoria Default (con categoria, el write falla: trampa de BPC_AppearLuz_SC), asi que el id es
Variables|Default|Get<Nombre> (sin la b inicial en los bool). En el turno se confirma con find_node_types antes de escribir
(ids_check_mcp.py); si alguno difiere, se corrige ACA y se regenera.

  python build_armadov7.py spec -> out/ani/armadov7_spec.json  (variables, funciones con parametros, dispatchers, defaults)
  python build_armadov7.py dsl  -> out/ani/armadov7_dsl.json   (grafos para writer_mcp, en el orden de escritura)
"""
import importlib.util
import json
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", "..", "..", ".."))
OUT = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "ObraV7", "out", "ani")
_sp = importlib.util.spec_from_file_location("build_almalab", os.path.join(RAIZ, "tools", "alma_lab", "unreal", "build_almalab.py"))
bal = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(bal)

BP = "/Game/SoulCharger/ObraV7/Blueprints/BPC_ArmadoV7_SC"
ASSET_TYPE = "/Script/Engine.ActorComponent"
F, I, B = "float", "int", "bool"
ANIM = "obj:/Script/Engine.AnimSequenceBase"
SKC = "obj:/Script/Engine.SkeletalMeshComponent"
MC = "obj:/Script/Engine.MeshComponent"
LUZ = "obj:/SC_Base/Blueprints/BPC_AppearLuz_SC.BPC_AppearLuz_SC_C"
D = "Default"
# (nombre, tipo, categoria, instance-editable, arreglo)
VARS = (bal.k(D, "AnimArmar AnimDesarmar", ANIM) + bal.k(D, "ArmarDur DesarmarDur OndaMax OndaInA OndaInB OndaOut DemoPausa")
        + bal.k(D, "bStartArmado bSeguirAparicion bDemo", B)
        + bal.k(D, "bArmado bPrep bIni bMudo", B, False) + bal.k(D, "Fase", I, False)
        + bal.k(D, "U P ArmadoT LenA LenD Onda Onda0 T0 Esp", F, False)
        + bal.k(D, "SK", SKC, False) + bal.k(D, "Usos Ondas", MC, False, True) + bal.k(D, "Luz", LUZ, False)
        + bal.k(D, "SonidoIn SonidoOut", "obj:/Script/Engine.SoundBase")
        # B2 (paleta, 11-23): el domo del comienzo
        + bal.k(D, "DomoHasta") + bal.k(D, "bDomoEnDesarme bSKConDomo", B) + bal.k(D, "DomoSocket", "name")
        + bal.k(D, "Domos", MC, False, True) + bal.k(D, "bDomoVis", B, False))
DEFAULTS = {"ArmarDur": 1.5, "DesarmarDur": 1.2, "OndaMax": 0.75, "OndaInA": 0.1, "OndaInB": 0.7, "OndaOut": 0.3,
            "DemoPausa": 1.2, "bStartArmado": True, "bSeguirAparicion": False, "bDemo": False,
            "DomoHasta": 0.0, "bDomoEnDesarme": False, "bSKConDomo": False, "DomoSocket": "root"}
DT = [("Dt", F, True)]
FUNCS = ([(n, []) for n in "ArmBoot ArmLen ArmLenD ArmLuz ArmSK Armar Desarmar ArmAnim ArmFin ArmApply ArmSKApply ArmPuente ArmSonido ArmarDesdeCero ArmarDesdeCeroMudo ArmDomoApply".split()]
         + [("ArmTick", DT), ("ArmDemo", DT), ("ArmQuiero", [("W", B, True)]),
            ("SetDuraciones", [("DurA", F, True), ("DurD", F, True)])])
DISPATCHERS = ["OnArmado", "OnDesarmado"]
ORDER = [n for n, _ in FUNCS]


def ids():
    get, set_ = {}, {}
    for n, t, cat, ed, arr in VARS:
        key = n[1:] if (n.startswith("b") and n[1:2].isupper()) else n
        get[key] = "(Variables|%s|Get%s)" % (cat, key)
        set_[key] = "Variables|%s|Set%s" % (cat, key)
    # nombres que el editor normaliza (con "in" minuscula; medido en TK-05a)
    for n in ("OndaInA", "OndaInB"):
        get[n] = "(Variables|Default|Get%s)" % n.replace("In", "in")
        set_[n] = "Variables|Default|Set%s" % n.replace("In", "in")
    return {"get": get, "set": set_}


def dsl():
    m = ids()
    src = open(os.path.join(AQUI, "armadov7_src.dsl"), encoding="utf-8").read()
    blocks, cur = {}, None
    for line in src.splitlines():
        mm = re.match(r";;@\s*(\S+)", line)
        if mm:
            cur = mm.group(1)
            blocks[cur] = []
        elif cur is not None:
            blocks[cur].append(line)
    codes = {}
    for name, lines in blocks.items():
        forms = bal.parse(bal.tok("\n".join(lines)))
        codes[name] = "\n".join(bal.ser(bal.expand(f, m)) for f in forms)
        for bad in ("(G ", "(S ", "(AR ", "(WR ", "(SS ", "(MLC ", "(SETC "):
            if bad in codes[name]:
                sys.exit("sin expandir %s en %s" % (bad, name))
    evg = codes.pop("EventGraph")
    falt = [n for n in ORDER if n not in codes]
    if falt:
        sys.exit("faltan bloques: %s" % falt)
    out = {"bp": BP + "." + BP.split("/")[-1], "order": ORDER, "codes": codes, "evg": evg}
    json.dump(out, open(os.path.join(OUT, "armadov7_dsl.json"), "w", encoding="utf-8"), indent=1)
    for n, c in list(codes.items()) + [("EventGraph", evg)]:
        open(os.path.join(OUT, "ga_" + n + ".dsl"), "w", encoding="utf-8").write(c)
    print(len(codes), "funciones + EventGraph")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "dsl"
    if what == "spec":
        json.dump({"bp": BP, "asset_type": ASSET_TYPE, "vars": VARS, "funcs": FUNCS, "dispatchers": DISPATCHERS,
                   "defaults": DEFAULTS}, open(os.path.join(OUT, "armadov7_spec.json"), "w", encoding="utf-8"))
        print(len(VARS), "variables,", len(FUNCS), "funciones,", len(DISPATCHERS), "dispatchers")
    else:
        dsl()
