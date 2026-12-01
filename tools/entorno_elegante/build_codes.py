# -*- coding: utf-8 -*-
"""build_codes.py - Entorno Elegante: arma el codigo de los 4 Custom desde hlsl/ (los borradores del plan §4.3, sin tocar el
cuerpo) con un PRELUDIO que desempaqueta los parametros, y los compila fuera de Unreal con fxc (SM5) para contar instrucciones.

Por que un preludio: en Unreal cada parametro es una expresion (2 llamadas MCP para crearla); los escalares van agrupados en
VectorParameter de 4 (PLuz, PSombra, ...). Los nombres del borrador quedan intactos dentro del cuerpo.

  python build_codes.py   -> out/codes.json  {custom: {code, outputType, inputs: [[nombre, fuente]], slots}}
"""
import glob
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
H = AQUI / "hlsl"

# packs: nombre -> 4 escalares (los del borrador) y valores de partida (plan §4.6; E1 con grano, estratos y movimiento en 0)
PACKS = {
    "PLuz":    (("Wrap", "TermSoft", "ShadowAmt", "OccAmt"), (0.35, 1.0, 0.85, 0.7)),
    "PSombra": (("TuckAmt", "DeepAmt", "RimAmt", "CreaseAmt"), (0.85, 0.9, 0.55, 0.0)),
    "PBrillo": (("Sheen", "SheenW", "SheenBack", "ToneAmt"), (0.10, 0.3, 0.35, 0.04)),
    "PGrano":  (("GrainTile", "GrainAmt", "GrainFar", "GrainMidRatio"), (250.0, 0.0, 1800.0, 0.117)),
    "PGrano2": (("GrainMidAmt", "StrataN", "StrataAmt", "AerialAmt"), (0.0, 3.0, 0.0, 0.0)),
    "PSalida": (("AerialDist", "Exposure", "DitherAmt", "PerfMode"), (60000.0, 1.0, 1.5, 0.0)),
    "PMov":    (("MorphAmt", "MorphSpeed", "TimeOfs", "ReliefScale"), (0.0, 1.5, 0.0, 1.0)),
    "PSwell":  (("SwellSlope", "SwellScale", "SwellSpeed", "SwellNear"), (0.0, 1.0, 1.0, 150.0)),
    "PSwell2": (("SwellFull", "TimeFreeze", "Pad2", "Pad3"), (800.0, 0.0, 0.0, 0.0)),
    "PCapas":  (("DepthAmt", "DepthStart", "DepthEnd", "DepthLift"), (0.55, 2.5, 8.5, 0.45)),
    "PPose":   (("PoseBlendSpeed", "PoseMix", "TravelAmt", "TravelSpeed"), (1.0, -1.0, 0.12, 1.0)),
    "PRipple": (("RippleAmt", "RippleFar", "RipWx", "RipWy"), (0.03, 4000.0, 0.001024, 0.000717)),
    "PContacto": (("ContactAmt", "LayerSep", "Pad4", "Pad5"), (0.06, 0.5, 0.0, 0.0)),
    "PDust1": (("DustAmtFine", "DustAmtMid", "DustAmtBokeh", "SpindriftAmt"), (0.8, 0.4, 0.06, 0.35)),
    "PDust2": (("DustSize", "WindSpeed", "SunGlintAmt", "GustRate"), (1.0, 40.0, 1.0, 1.0)),
    "PDust3": (("WindDirDeg", "DustTint", "PxPerRad", "DustContrast"), (0.0, 0.5, 0.0, 0.6)),
    "PCielo":  (("SkyGradTop", "GlowPow", "GlowHeight", "GlowAmt"), (0.75, 3.0, 0.5, 0.8)),
    "PSalidaC": (("Exposure", "DitherAmt", "PerfMode", "Pad1"), (1.0, 1.5, 0.0, 0.0)),
}
COLORS = ("ColLit", "ColMid", "ColShadow", "ColDeep", "ColRim", "ColSheen", "SkyHorizon")
# entradas de cada Custom: (nombre, tipo HLSL, fuente). fuente: "v:<nodo>" nodo del grafo, "c:<VectorParameter RGB>",
# "p:<pack RGBA>", "t:<textura>"
CUSTOMS = {
    "ElegWPO": dict(kind="vs", out="CMOT_Float3", rt="float3", src="ElegWPO.hlsl",
                    ins=[("DzPh", "float2", "v:TC1"), ("MvTone", "float2", "v:TC2"), ("PMov", "float4", "p:PMov"),
                         ("PSalida", "float4", "p:PSalida"), ("PSwell2", "float4", "p:PSwell2")]),
    "ElegVS": dict(kind="vs", out="CMOT_Float4", rt="float4", src="ElegVS.hlsl",
                   ins=[("LP", "float3", "v:LocalPos"), ("DzPh", "float2", "v:TC1"), ("MvTone", "float2", "v:TC2"),
                        ("PMov", "float4", "p:PMov"), ("PSwell", "float4", "p:PSwell"), ("PSwell2", "float4", "p:PSwell2"),
                        ("PSalida", "float4", "p:PSalida")]),
    "ElegPS": dict(kind="ps", out="CMOT_Float3", rt="float3", src="ElegPS.hlsl",
                   ins=[("VC", "float4", "v:VC"), ("Nw", "float3", "v:NormalWS"), ("VI0", "float4", "v:VI0"), ("LPS", "float4", "v:VI1"),
                        ("CamV", "float3", "v:CamV"), ("Dist", "float", "v:Dist"), ("LightDir", "float3", "c:LightDir")]
                       + [(c, "float3", "c:" + c) for c in COLORS]
                       + [(p, "float4", "p:" + p) for p in ("PLuz", "PSombra", "PBrillo", "PGrano", "PGrano2", "PSalida", "PCapas", "PRipple", "PContacto")]
                       + [("GT", "tex", "t:GT")]),
    "ElegWPO5": dict(kind="vs", out="CMOT_Float3", rt="float3", src="ElegWPO5.hlsl",
                     ins=[("LP", "float3", "v:LocalPos"), ("DzPh", "float2", "v:TC1"), ("MvTone", "float2", "v:TC2"),
                          ("STR", "float2", "v:TC0"), ("TXY", "float2", "v:TC6"), ("TP", "tex", "t:TP"), ("PMov", "float4", "p:PMov"),
                          ("PSalida", "float4", "p:PSalida"), ("PSwell2", "float4", "p:PSwell2"), ("PPose", "float4", "p:PPose")]),
    "ElegPoseL": dict(kind="vs", out="CMOT_Float4", rt="float4", src="ElegPoseL.hlsl",
                      ins=[("LP", "float3", "v:LocalPos"), ("MvTone", "float2", "v:TC2"), ("STR", "float2", "v:TC0"),
                           ("TXY", "float2", "v:TC6"), ("LA", "float4", "v:VC"), ("TL", "tex", "t:TL"), ("PMov", "float4", "p:PMov"),
                           ("PSwell2", "float4", "p:PSwell2"), ("PPose", "float4", "p:PPose")]),
    "ElegPoseN": dict(kind="vs", out="CMOT_Float4", rt="float4", src="ElegPoseN.hlsl",
                      ins=[("LP", "float3", "v:LocalPos"), ("DzPh", "float2", "v:TC1"), ("MvTone", "float2", "v:TC2"),
                           ("STR", "float2", "v:TC0"), ("TXY", "float2", "v:TC6"), ("NA", "float2", "v:TC5"), ("TP", "tex", "t:TP"),
                           ("PMov", "float4", "p:PMov"), ("PSwell2", "float4", "p:PSwell2"), ("PPose", "float4", "p:PPose")]),
    "ElegPoseVS": dict(kind="vs", out="CMOT_Float4", rt="float4", src="ElegPoseVS.hlsl", extra=[("NOut", "float4")],
                       ins=[("LP", "float3", "v:LocalPos"), ("DzPh", "float2", "v:TC1"), ("MvTone", "float2", "v:TC2"),
                            ("STR", "float2", "v:TC0"), ("TXY", "float2", "v:TC6"), ("LA", "float4", "v:VC"), ("NA", "float2", "v:TC5"),
                            ("TP", "tex", "t:TP"), ("TL", "tex", "t:TL"), ("PMov", "float4", "p:PMov"), ("PSwell2", "float4", "p:PSwell2"),
                            ("PPose", "float4", "p:PPose")]),
    "PolvoVS": dict(kind="vs", out="CMOT_Float3", rt="float3", src="PolvoVS.hlsl", extra=[("DustV", "float4")],
                    ins=[("LP", "float3", "v:LocalPos"), ("C3", "float2", "v:TC3"), ("C4", "float2", "v:TC4"), ("C5", "float2", "v:TC5"),
                         ("CamL", "float3", "v:CamL"), ("LightDir", "float3", "c:LightDir"),
                         ("PDust1", "float4", "p:PDust1"), ("PDust2", "float4", "p:PDust2"), ("PDust3", "float4", "p:PDust3"),
                         ("PSwell2", "float4", "p:PSwell2"), ("PMov", "float4", "p:PMov")]),
    "PolvoPS": dict(kind="ps", out="CMOT_Float3", rt="float3", src="PolvoPS.hlsl", extra=[("Alpha", "float")],
                    ins=[("DustV", "float4", "v:DV"), ("ColSheen", "float3", "c:ColSheen"), ("SkyGlow", "float3", "c:SkyGlow"), ("PDust3", "float4", "p:PDust3")]),
    "ElegNrm": dict(kind="ps", out="CMOT_Float3", rt="float3", src="ElegNrm.hlsl", ins=[("NUV", "float2", "v:TC5")]),
    "ElegSkyPS": dict(kind="ps", out="CMOT_Float3", rt="float3", src="ElegSkyPS.hlsl",
                      ins=[("CamV", "float3", "v:CamV")] + [(c, "float3", "c:" + c) for c in ("SkyZenith", "SkyHorizon", "SkyGlow", "GlowDir")]
                          + [("PCielo", "float4", "p:PCielo"), ("PSalidaC", "float4", "p:PSalidaC")]),
}


def prelude(ins):
    out = []
    for n, t, s in ins:
        if s.startswith("p:"):
            names = PACKS[s[2:]][0]
            for k, nm in enumerate(names):
                if not nm.startswith("Pad"):
                    out.append("float %s = %s.%s;" % (nm, n, "xyzw"[k]))
    return "\n".join(out)


def code_of(name):
    c = CUSTOMS[name]
    body = (H / c["src"]).read_text(encoding="utf-8").replace("#include_pose", (H / "_pose_w.inc").read_text(encoding="utf-8"))
    body = "\n".join(l for l in body.splitlines() if not l.strip().startswith("//"))
    return "// " + name + " (Entorno Elegante; fuente tools/entorno_elegante/hlsl, preludio de build_codes.py)\n" + prelude(c["ins"]) + "\n" + body


def wrapper(name, code):
    c = CUSTOMS[name]
    ins = c["ins"]
    cb = "\n".join("  %s cb_%s;" % (t, n) for n, t, s in ins if t != "tex")
    tex = "".join("Texture2D t_%s : register(t%d);\nSamplerState s_%s : register(s%d);\n" % (n, j, n, j)
                  for j, n in enumerate([n for n, t, s in ins if t == "tex"]))
    params, args = [], []
    for n, t, s in ins:
        if t == "tex":
            params += ["Texture2D %s" % n, "SamplerState %sSampler" % n]; args += ["t_" + n, "s_" + n]
        else:
            params.append("%s %s" % (t, n)); args.append("cb_" + n)
    for n, t in c.get("extra", []):                      # salidas extra del Custom (inout en Unreal)
        params.append("inout %s %s" % (t, n)); args.append("ex_" + n)
    pre = "".join("  %s ex_%s = (%s)0;\n" % (t, n, t) for n, t in c.get("extra", []))
    use = "".join(" + ex_%s.x" % n for n, t in c.get("extra", []))
    if c["kind"] == "vs":
        pstruct = "struct FMaterialVertexParameters { float3 Dummy; };"
        entry = ("float4 main(float3 inP : POSITION) : SV_Position\n{\n  FMaterialVertexParameters P; P.Dummy = inP;\n" + pre +
                 "  %s o = CustomExpression0(P, %s);\n  return float4(inP + o.xyz, 1.0%s);\n}\n" % (c["rt"], ", ".join(args), use))
        ptype = "FMaterialVertexParameters"
    else:
        pstruct = "struct FMaterialPixelParameters { float4 SvPosition; };"
        entry = ("float4 main(float4 sv : SV_Position) : SV_Target\n{\n  FMaterialPixelParameters P; P.SvPosition = sv;\n" + pre +
                 "  return float4(CustomExpression0(P, %s), 1.0%s);\n}\n" % (", ".join(args), use))
        ptype = "FMaterialPixelParameters"
    return ("#define Texture2DSample(t, s, uv) t.Sample(s, uv)\n"
            "#define Texture2DSampleLevel(t, s, uv, l) t.SampleLevel(s, uv, l)\n"
            "struct FViewStub { float GameTime; };\ncbuffer ViewCB : register(b0) { FViewStub View; };\n"
            "cbuffer MatCB : register(b1)\n{\n%s\n};\n%s%s\n%s CustomExpression0(%s Parameters, %s)\n{\n%s\n}\n\n%s"
            % (cb, tex, pstruct, c["rt"], ptype, ", ".join(params), code, entry))


def newest(p):
    c = sorted(glob.glob(p))
    return c[-1] if c else None


FXC = newest(r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\fxc.exe")

if __name__ == "__main__":
    out = {}
    tmp = Path(tempfile.mkdtemp(prefix="eleg_"))
    for name, c in CUSTOMS.items():
        code = code_of(name)
        src = tmp / (name + ".hlsl"); asm = tmp / (name + ".asm")
        src.write_text(wrapper(name, code), encoding="ascii")
        p = subprocess.run([FXC, "/nologo", "/T", c["kind"] + "_5_0", "/E", "main", "/O3", "/Fc", str(asm), str(src)],
                           capture_output=True, text=True)
        a = asm.read_text() if asm.exists() else ""
        m = re.search(r"Approximately (\d+) instruction slots used", a)
        slots = int(m.group(1)) if m else None
        print("%-10s fxc rc=%d slots=%s %s" % (name, p.returncode, slots, (p.stdout + p.stderr).strip()[-200:] if p.returncode else ""))
        out[name] = dict(code=code, outputType=c["out"], inputs=[[n, s] for n, t, s in c["ins"]], slots=slots)
    out["_packs"] = {k: dict(names=v[0], values=v[1]) for k, v in PACKS.items()}
    (AQUI / "out").mkdir(exist_ok=True)
    json.dump(out, open(AQUI / "out" / "codes.json", "w", encoding="utf-8"), indent=1)
    print("out/codes.json")
