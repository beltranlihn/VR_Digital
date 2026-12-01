# -*- coding: utf-8 -*-
"""paleta_datos.py - datos de la MPC_EntornoLomas y de las paletas para el director (2026-11-21).

MPC_EntornoLomas: SOLO parametros vectoriales (30), en este orden (los Custom los leen por nombre con CollectionParameter):
  0-21  los 22 colores de la paleta (slots de paletas.json)
  22 SunDir  (x, y, z hacia el sol, Wrap)            23 SkyP   (MidEl, GlowAmt, GlowH, CloudAmt)
  24 SkyP2   (CloudScale, WindSpeed, DitherAmt, BankAmt)   25 FogP (FogStart cm, FogDist cm, FogMax, HFogFall cm)
  26 WaterP  (MinRefl, ReflKeep, RippleAmt, RippleSize cm)  27 WaterP2 (RippleFade cm, ShallowW, ShallowAmt, Wobble)
  28 Isle    (cx, cy, 1/rx, 1/ry)                           29 TimeP (TimeOfs s, DbgCut, -, -)
PalData del director: 4 paletas x 24 LinearColor = los 22 colores + PalS1 (SunAz, SunEl, GlowAmt, FogDist) + PalS2 (CloudAmt, MinRefl, BankAmt, 0).

  python paleta_datos.py -> Saved/ClaudeScripts/EntornoLomas/paleta_datos.json  {mpc_vectors: [...], pal_data: [...], names: [...],
                            defaults: {...perillas del director...}, mpc_por_paleta: [[...30...] x4]}
"""
import json
import math
import os
from pathlib import Path

AQUI = Path(os.path.dirname(os.path.abspath(__file__)))
RAIZ = AQUI.parent.parent
SAL = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas"
PAL = json.load(open(RAIZ / "docs" / "entorno-lomas" / "paletas.json", encoding="utf-8"))
SLOTS = PAL["slots"]
PACKED = ["SunDir", "SkyP", "SkyP2", "FogP", "WaterP", "WaterP2", "Isle", "TimeP"]
NAMES = SLOTS + PACKED
BANK = [0.15, 0.2, 0.0, 0.6]

# perillas del director (las que no vienen de la paleta)
DEF = dict(Wrap=0.45, MidEl=0.30, GlowHeight=0.35, CloudScale=0.18, WindSpeed=0.0025, DitherAmt=1.5,
           FogStart=8000.0, FogMax=0.8, HFogFall=9000.0, ReflKeep=0.85, RippleAmt=0.035, RippleSize=700.0,
           RippleFade=5000.0, ShallowW=0.8, ShallowAmt=0.6, Wobble=0.015,
           IsleCx=-200.0, IsleCy=0.0, IsleRx=1400.0, IsleRy=900.0, PaletteFade=6.0, CycleEvery=40.0, MorphSpeed=1.0)


def lc(v):
    return {"r": float(v[0]), "g": float(v[1]), "b": float(v[2]), "a": float(v[3]) if len(v) > 3 else 1.0}


def paletas():
    out = []
    for i, (k, d) in enumerate(PAL["paletas"].items()):
        c = [d["colores"][s]["lin"] + [1.0] for s in SLOTS]
        e = d["escalares"]
        c.append([e["SunAz"], e["SunEl"], e["GlowAmt"], e["FogDist"]])
        c.append([e["CloudAmt"], e["MinRefl"], BANK[i], 0.0])
        out.append((k, c))
    return out


def mpc_para(pc):
    """los 30 vectores de la MPC para una paleta (24 LinearColor) con las perillas por defecto"""
    v = [list(x) for x in pc[:22]]
    az, el, glow, fogd = pc[22]
    cloud, minr, bank, _ = pc[23]
    a, e = math.radians(az), math.radians(el)
    v.append([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e), DEF["Wrap"]])
    v.append([DEF["MidEl"], glow, DEF["GlowHeight"], cloud])
    v.append([DEF["CloudScale"], DEF["WindSpeed"], DEF["DitherAmt"], bank])
    v.append([DEF["FogStart"], fogd, DEF["FogMax"], DEF["HFogFall"]])
    v.append([minr, DEF["ReflKeep"], DEF["RippleAmt"], DEF["RippleSize"]])
    v.append([DEF["RippleFade"], DEF["ShallowW"], DEF["ShallowAmt"], DEF["Wobble"]])
    v.append([DEF["IsleCx"], DEF["IsleCy"], 1.0 / DEF["IsleRx"], 1.0 / DEF["IsleRy"]])
    v.append([0.0, 0.0, 0.0, 0.0])
    return v


if __name__ == "__main__":
    os.makedirs(SAL, exist_ok=True)
    ps = paletas()
    mpcs = [mpc_para(c) for _, c in ps]
    out = {
        "names": NAMES,
        "mpc_vectors": [{"parameterName": n, "defaultValue": lc(v)} for n, v in zip(NAMES, mpcs[0])],
        "pal_data": [lc(v) for _, c in ps for v in c],
        "pal_names": [k for k, _ in ps],
        "mpc_por_paleta": mpcs,
        "defaults": DEF,
    }
    json.dump(out, open(SAL / "paleta_datos.json", "w", encoding="utf-8"), indent=1)
    print(len(NAMES), "vectores MPC;", len(out["pal_data"]), "LinearColor de paletas")
