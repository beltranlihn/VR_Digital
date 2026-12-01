# -*- coding: utf-8 -*-
"""build_bps.py - Entorno Lomas: specs de BP_Loma_SC y BP_EntornoLomas_SC para bp_builder.py (copia de Alma Lab) (2026-11-21).

  python build_bps.py spec      -> Saved/ClaudeScripts/EntornoLomas/spec_loma.json, spec_director.json
  python build_bps.py defaults  -> Saved/ClaudeScripts/EntornoLomas/defaults_director.json (perillas + PalData + MpcNames para el CDO)
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
SAL = os.path.join(RAIZ, "VR_Test", "Saved", "ClaudeScripts", "EntornoLomas")
BPF = "/Game/SoulCharger/EntornoLomas/Blueprints/"
F, I, B, LC = "float", "int", "bool", "LinearColor"


def k(cat, names, t=F, ed=True, arr=False):
    return [(n, t, cat, ed, arr) for n in names.split()]


LOMA = {
    "bp": BPF + "BP_Loma_SC",
    "vars": (k("1-Forma", "Family Lod", I) + k("1-Forma", "Height Seed") + k("1-Forma", "Apex0 Shape Rim", LC)
             + k("2-Movimiento", "UndA UndB UndT", LC) + k("2-Movimiento", "bStatic", B)
             + k("3-Detalle", "UVMul Tone TuftDensity TuftH") + k("3-Detalle", "bMirror bTufts", B)
             + k("8-Datos", "Meshes", "obj:/Script/Engine.StaticMesh", False, True)
             + k("8-Datos", "Mats", "obj:/Script/Engine.MaterialInterface", False, True)
             + k("8-Datos", "TuftMesh", "obj:/Script/Engine.StaticMesh", False)
             + k("8-Datos", "TuftMat", "obj:/Script/Engine.MaterialInterface", False)),
    "funcs": [("ApplyLook", []), ("SetCut", [("Cut", I, True), ("HideMirror", B, True), ("HideTufts", B, True)])],
}

DIRECTOR = {
    "bp": BPF + "BP_EntornoLomas_SC",
    "vars": (k("1-Paleta", "Palette", I) + k("1-Paleta", "PaletteFade CycleEvery") + k("1-Paleta", "bCycle", B)
             + k("2-Luz", "bSunFromPalette", B) + k("2-Luz", "SunAz SunEl Wrap")
             + k("3-Cielo", "MidEl GlowHeight CloudScale WindSpeed DitherAmt")
             + k("4-Niebla", "FogStart FogMax HFogFall") + k("4-Niebla", "AtmP LandP", LC)
             + k("5-Agua", "ReflKeep RippleAmt RippleSize RippleFade ShallowW ShallowAmt Wobble") + k("5-Agua", "Isle", LC)
             + k("6-Movimiento", "MorphSpeed") + k("6-Movimiento", "bMorph", B)
             + k("9-Medicion", "DbgCut MsaaStage", I) + k("9-Medicion", "bNoMirror bNoTufts bPerfLog", B)
             + k("8-Datos", "PalData", LC, False, True) + k("8-Datos", "MpcNames", "name", False, True)
             + k("Z-Estado", "Vals", LC, False, True)
             + k("Z-Estado", "PalFrom PalTo AppliedCut LogN", I, False)
             + k("Z-Estado", "FadeT CycleT TimeOfs RefreshT LogT DtMax", F, False)
             + k("Z-Estado", "Lomas", "obj:" + BPF + "BP_Loma_SC.BP_Loma_SC_C", False, True)),
    "funcs": [("ElBoot", []), ("ElCmdLine", []), ("ElTick", [("Dt", F, True)]),
              ("BuildVals", [("A", I, True), ("B", I, True), ("Alpha", F, True)]),
              ("PushAll", []), ("PushOne", [("Idx", I, True)]), ("ApplyCut", []), ("ElPerf", [("Dt", F, True)]),
              ("ElEnd", [])],
}


def defaults():
    sys.path.insert(0, os.path.join(AQUI, ".."))
    import paleta_datos as pdat
    D = pdat.DEF
    pal = pdat.paletas()
    out = {
        "Palette": 0, "PaletteFade": D["PaletteFade"], "CycleEvery": D["CycleEvery"], "bCycle": False,
        "bSunFromPalette": True, "SunAz": 75.0, "SunEl": 18.0, "Wrap": D["Wrap"],
        "MidEl": D["MidEl"], "GlowHeight": D["GlowHeight"], "CloudScale": D["CloudScale"], "WindSpeed": D["WindSpeed"],
        "DitherAmt": D["DitherAmt"], "FogStart": D["FogStart"], "FogMax": D["FogMax"], "HFogFall": D["HFogFall"],
        "ReflKeep": D["ReflKeep"], "RippleAmt": D["RippleAmt"], "RippleSize": D["RippleSize"], "RippleFade": D["RippleFade"],
        "ShallowW": D["ShallowW"], "ShallowAmt": D["ShallowAmt"], "Wobble": D["Wobble"],
        "Isle": {"r": D["IsleCx"], "g": D["IsleCy"], "b": D["IsleRx"], "a": D["IsleRy"]},
        "MorphSpeed": 1.0, "bMorph": True, "DbgCut": 0, "MsaaStage": 0, "bNoMirror": False, "bNoTufts": False, "bPerfLog": True,
        "PalData": [pdat.lc(v) for _, c in pal for v in c],
        "MpcNames": pdat.NAMES,
    }
    return out


if __name__ == "__main__":
    os.makedirs(SAL, exist_ok=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "spec"
    if what == "spec":
        json.dump(LOMA, open(os.path.join(SAL, "spec_loma.json"), "w", encoding="utf-8"))
        json.dump(DIRECTOR, open(os.path.join(SAL, "spec_director.json"), "w", encoding="utf-8"))
        print(len(LOMA["vars"]), "vars loma;", len(DIRECTOR["vars"]), "vars director")
    elif what == "defaults":
        d = defaults()
        json.dump(d, open(os.path.join(SAL, "defaults_director.json"), "w", encoding="utf-8"))
        print(len(d), "valores;", len(d["PalData"]), "PalData")
