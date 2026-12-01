# -*- coding: utf-8 -*-
"""build_codes.py - Entorno Lomas (2026-11-21): arma el codigo de los Custom de los materiales desde hlsl/ y lo compila fuera de Unreal.

  python build_codes.py        -> Saved/ClaudeScripts/EntornoLomas/codes.json  ({custom: {code, inputs[(nombre, tipo)], otype, extra}})
                                 + compila cada Custom envuelto en un shader de prueba con dxc (SM6, -WX), fxc (SM5) y glslc+spirv-val
                                 (HLSL -> SPIR-V Vulkan 1.1, el camino del Quest) + cuenta instrucciones (fxc "instruction slots")
                                 -> Saved/ClaudeScripts/EntornoLomas/out/costos.json

Las entradas que vienen de la MPC o de un VectorParameter (RGBA) llegan como float4: en los cuerpos se usan con .rgb (lo agrega este
script en los nombres de color, fuera de los struct).
"""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(os.path.dirname(os.path.abspath(__file__)))
H = AQUI / "hlsl"
RAIZ = AQUI.parent.parent
SAL = RAIZ / "VR_Test" / "Saved" / "ClaudeScripts" / "EntornoLomas"


def rd(n):
    return (H / n).read_text(encoding="utf-8")


F4 = "float4"
VS_IN = [("LP", "float3")] + [(n, F4) for n in "LC LU LV LApex LShape LUndA LUndB LRim LT TimeP WaterP2".split()]
PS_COLS = ["C0", "C1", "C2", "C3", "C4", "C5", "FogCol", "WaterBody"]
PS_IN = ([("N", "float3"), ("Qh", "float3"), ("WP", "float3"), ("CP", "float3")]
         + [(n, F4) for n in "LU LV LDet FamA FamB".split()]
         + [(n, F4) for n in PS_COLS]
         + [(n, F4) for n in "SunDir FogP WaterP SkyP2 TimeP".split()]
         + [("Tex", "tex")])
SKY_COLS = ["Zen", "Mid", "Hor", "Glow", "CloudCol", "FogCol", "WaterBody", "WaterShallow"]
SKY_IN = ([("WP", "float3"), ("CP", "float3")] + [(n, F4) for n in SKY_COLS]
          + [(n, F4) for n in "SunDir SkyP SkyP2 FogP WaterP WaterP2 Isle TimeP".split()] + [("SkyTex", "tex")])


def rgb(body, names):
    for nm in names:
        body = re.sub(r"\b%s\b(?!\.)" % nm, nm + ".rgb", body)
    return body


def codes():
    vs = rd("loma_struct.hlsl") + rd("loma_vs_head.hlsl")
    out = {
        "LomaWPO": {"code": vs + rd("LomaWPO_body.hlsl"), "inputs": VS_IN, "otype": "CMOT_Float3", "extra": [], "kind": "vs"},
        "LomaNrm": {"code": vs + rd("LomaNrm_body.hlsl"), "inputs": VS_IN, "otype": "CMOT_Float3", "extra": [("Qh", "CMOT_Float3")],
                    "kind": "vs"},
    }
    for fam in ("arena", "saten", "pasto", "veta"):
        body = rd("loma_ps_head.hlsl") + rd("ps_%s.hlsl" % fam) + rd("loma_ps_tail.hlsl")
        out["LomaPS_" + fam] = {"code": rgb(body, PS_COLS), "inputs": PS_IN, "otype": "CMOT_Float3", "extra": [], "kind": "ps"}
    TUFT_VS = VS_IN + [("LDet", F4), ("CP", "float3"), ("UV0", "float2"), ("UV1", "float2")]
    out["TuftWPO"] = {"code": vs + rd("TuftWPO_body.hlsl"), "inputs": TUFT_VS, "otype": "CMOT_Float3", "extra": [], "kind": "vs"}
    body = rd("loma_ps_head.hlsl") + rd("ps_tuft.hlsl") + rd("loma_ps_tail.hlsl").split("[branch]")[0] + "return col + dith;" + chr(10)
    body = body.replace("* (1.0 + LDet.y);", ";")   # en los flecos LDet = (densidad, alto de hoja): sin escala de UV ni tono
    out["LomaPS_tuft"] = {"code": rgb(body, PS_COLS), "inputs": PS_IN + [("UV0", "float2")], "otype": "CMOT_Float3", "extra": [],
                          "kind": "ps"}
    # ---- v2 (PLAN-V2): terreno, cielo y los VS del valle de Breath con TimeP
    TERR_COLS = ["SkyZenith", "SkyMid", "SkyHorizon", "SunGlow", "SandShadow", "SandLit", "GrassARoot", "GrassBRoot", "GrassATip",
                 "GrassBTip", "GrassARim", "GrassBRim", "WaterBody", "WaterShallow"]
    TERR_IN = ([("VI1", F4), ("LPi", "float3"), ("CamL", "float3"), ("Dist", "float")]
               + [(n, "float") for n in "SlopeDark CrestLight Sheen SheenW SheenBack DitherAmt".split()]
               + [(n, F4) for n in "TerrP FamDir TimeP Isle WaterP WaterP2 LandP FogP AtmP SunDir SkyP".split()]
               + [(n, F4) for n in TERR_COLS])
    v2 = H / "v2"
    out["LomasTerrenoPS"] = {"code": rd("sky_struct.hlsl") + rgb((v2 / "LomasTerrenoPS_body.hlsl").read_text(encoding="utf-8"), TERR_COLS),
                             "inputs": TERR_IN, "otype": "CMOT_Float3", "extra": [], "kind": "ps"}
    SKY2_IN = [("AtmP", F4) if n == "Isle" else (n, t) for n, t in SKY_IN]
    out["LomaSkyV2"] = {"code": rd("sky_struct.hlsl") + rgb((v2 / "SkyV2PS_body.hlsl").read_text(encoding="utf-8"), SKY_COLS),
                        "inputs": SKY2_IN, "otype": "CMOT_Float3", "extra": [], "kind": "ps"}
    # ---- v3 (pedido de Beltran 11-21): desierto mate, heroes dentro del campo (FLand), sin laguna
    VH = ["LP", "Part", "PerfMode", "HillAmp", "HillScale", "HillSeed", "HillNear", "HillFull", "HillFade", "HillEnd", "DuneLow",
          "DuneHigh", "FarBase", "FarAmp", "FarScale", "FarSeed", "FarIn", "FarFull", "FarCrest", "FarBack", "SwellAmp", "SwellNear",
          "SwellIn", "SwellFar", "SwellScale", "SwellSpeed", "SwellSeed", "MorphAmt", "MorphSpeed", "SwellTimeOfs"]
    vin = lambda names: [(n, "float3" if n == "LP" else (F4 if n == "SwellTimeOfs" else "float")) for n in names]
    land = (v2 / "land_struct.hlsl").read_text(encoding="utf-8")
    out["ValleyHeightVS_v3"] = {"code": land + (v2 / "ValleyHeightVS_v3.hlsl").read_text(encoding="utf-8"), "inputs": vin(VH),
                                "otype": "CMOT_Float3", "extra": [], "kind": "vs"}
    out["ValleyGradVS_v3"] = {"code": land + (v2 / "ValleyGradVS_v3.hlsl").read_text(encoding="utf-8"),
                              "inputs": vin(VH + ["SwellShade", "SwellShadeFull"]), "otype": "CMOT_Float4",
                              "extra": [("FamW", "CMOT_Float4")], "kind": "vs"}
    out["LomasTerrenoPS_v3"] = {"code": rd("sky_struct.hlsl") + rgb((v2 / "LomasTerrenoPS_v3.hlsl").read_text(encoding="utf-8"), TERR_COLS),
                                "inputs": TERR_IN + [("FamW", F4)], "otype": "CMOT_Float3", "extra": [], "kind": "ps"}
    out["LomaSky"] = {"code": rd("sky_struct.hlsl") + rgb(rd("SkyPS_body.hlsl"), SKY_COLS), "inputs": SKY_IN, "otype": "CMOT_Float3",
                      "extra": [], "kind": "ps"}
    return out


# ---------------------------------------------------------------- compilacion fuera de Unreal
def wrapper(name, c):
    ins = c["inputs"]
    # glslang (HLSL -> SPIR-V) ve "recursion" en los metodos de un struct declarado DENTRO de la funcion (en Unreal el camino es
    # DXC -> SPIR-V y anda: Alma Lab). Para el control fuera de Unreal el struct sube al ambito global: el codigo es el mismo.
    code = c["code"]
    m = re.match(r"(struct \w+\s*\{.*?\n\};\n)", code, re.S)
    glob_struct = ""
    if m:
        glob_struct, code = m.group(1), code[m.end():]
    cb = "\n".join("  %s cb_%s;" % (t, n) for n, t in ins if t != "tex")
    tex = "".join("Texture2D t_%s : register(t0);\nSamplerState s_%s : register(s0);\n" % (n, n) for n, t in ins if t == "tex")
    params = []
    for n, t in ins:
        if t == "tex":
            params += ["Texture2D %s" % n, "SamplerState %sSampler" % n]
        else:
            params.append("%s %s" % (t, n))
    ET = lambda t: "float4" if t == "CMOT_Float4" else "float3"
    for n, t in c["extra"]:
        params.append("inout %s %s" % (ET(t), n))
    RT = "float4" if c["otype"] == "CMOT_Float4" else "float3"
    head = ("struct FViewStub { float GameTime; };\ncbuffer ViewCB : register(b0) { FViewStub View; };\n"
            "struct FMCStub { float4 Vectors[64]; };\ncbuffer MC0 : register(b2) { FMCStub MaterialCollection0; };\n"
            "cbuffer MatCB : register(b1)\n{\n%s\n};\n%s"
            "float4 Texture2DSample(Texture2D T, SamplerState S, float2 uv) { return T.Sample(S, uv); }\n"
            "float4 Texture2DSampleGrad(Texture2D T, SamplerState S, float2 uv, float2 dx, float2 dy) { return T.SampleGrad(S, uv, dx, dy); }\n"
            % (cb, tex))
    if c["kind"] == "vs":
        pst = "struct FMaterialVertexParameters { float3 Dummy; };"
        fn = "%s CustomExpression0(FMaterialVertexParameters Parameters, %s)\n{\n%s\n}\n" % (RT, ", ".join(params), code)
        args = ["inLP" if n == "LP" else "cb_" + n for n, _ in ins] + [n for n, _ in c["extra"]]
        ex = "".join("  %s %s = 0;\n" % (ET(t), n) for n, t in c["extra"])
        ent = ("float4 main(float3 inLP : POSITION, out float3 oQ : TEXCOORD0) : SV_Position\n{\n  FMaterialVertexParameters P; P.Dummy = inLP;\n"
               "%s  %s o = CustomExpression0(P, %s);\n  oQ = (%s).xyz;\n  return float4(inLP + o.xyz, 1.0);\n}\n"
               % (ex, RT, ", ".join(args), c["extra"][0][0] if c["extra"] else "o"))
    else:
        pst = "struct FMaterialPixelParameters { float4 SvPosition; };"
        fn = "float3 CustomExpression0(FMaterialPixelParameters Parameters, %s)\n{\n%s\n}\n" % (", ".join(params), code)
        vary = [n for n, t in ins if n in ("N", "Qh", "WP", "UV0", "VI1", "LPi", "CamL", "Dist", "FamW")]
        sig = ", ".join("%s in%s : TEXCOORD%d" % (dict(ins)[n], n, i) for i, n in enumerate(vary))
        args = []
        for n, t in ins:
            if t == "tex":
                args += ["t_" + n, "s_" + n]
            elif n in vary:
                args.append("in" + n)
            else:
                args.append("cb_" + n)
        ent = ("float4 main(float4 sv : SV_Position, %s) : SV_Target\n{\n  FMaterialPixelParameters P; P.SvPosition = sv;\n"
               "  return float4(CustomExpression0(P, %s), 1.0);\n}\n" % (sig, ", ".join(args)))
    return head + pst + "\n" + glob_struct + fn + "\n" + ent


def newest(p):
    c = sorted(glob.glob(p))
    return c[-1] if c else None


KITS = r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64"
NDK = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Android\Sdk\ndk\*\shader-tools\windows-x86_64")
DXC, FXC = newest(os.path.join(KITS, "dxc.exe")), newest(os.path.join(KITS, "fxc.exe"))
GLSLC, SPVVAL = newest(os.path.join(NDK, "glslc.exe")), newest(os.path.join(NDK, "spirv-val.exe"))


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.returncode, (p.stdout + p.stderr).strip()


def compilar(cs):
    tmp = Path(tempfile.mkdtemp(prefix="lomas_chk_"))
    res, ok_all = {}, True
    for name, c in cs.items():
        src = tmp / ("w_%s.hlsl" % name)
        src.write_text(wrapper(name, c), encoding="ascii")
        k = c["kind"]
        r = {}
        if DXC:
            rc, out = run([DXC, "-nologo", "-T", k + "_6_0", "-E", "main", "-WX", "-O3", "-Fo", str(tmp / (name + ".dxil")), str(src)])
            r["dxc"] = "ok" if rc == 0 else out[-600:]
        if FXC:
            rc, out = run([FXC, "/nologo", "/T", k + "_5_0", "/E", "main", "/O3", "/Fc", str(tmp / (name + ".asm")), "/Fo",
                           str(tmp / (name + ".dxbc")), str(src)])
            r["fxc"] = "ok" if rc == 0 else out[-600:]
            if rc == 0:
                asm = (tmp / (name + ".asm")).read_text(errors="ignore")
                m = re.search(r"Approximately (\d+) instruction slots used", asm)
                r["slots_sm5"] = int(m.group(1)) if m else None
                r["tex"] = len(re.findall(r"^\s*sample", asm, re.M))
        if GLSLC:
            spv = tmp / (name + ".spv")
            rc, out = run([GLSLC, "-x", "hlsl", "-fshader-stage=" + ("vert" if k == "vs" else "frag"), "-fentry-point=main",
                           "--target-env=vulkan1.1", "-O", "-o", str(spv), str(src)])
            if rc == 0 and SPVVAL:
                rc, out = run([SPVVAL, "--target-env", "vulkan1.1", str(spv)])
            r["spirv"] = "ok" if rc == 0 else out[-600:]
        res[name] = r
        bad = [kk for kk in ("dxc", "fxc", "spirv") if kk in r and r[kk] != "ok"]
        ok_all &= not bad
        print("%-15s %s  slots=%s tex=%s %s" % (name, "OK " if not bad else "MAL", r.get("slots_sm5"), r.get("tex"),
                                               "" if not bad else {b: r[b][:300] for b in bad}))
    print("(envoltorios en %s)" % tmp)
    return res, ok_all


if __name__ == "__main__":
    os.makedirs(SAL / "out", exist_ok=True)
    cs = codes()
    json.dump(cs, open(SAL / "codes.json", "w", encoding="utf-8"), indent=1)
    res, ok = compilar(cs)
    json.dump(res, open(SAL / "out" / "costos.json", "w", encoding="utf-8"), indent=1)
    print("herramientas:", {"dxc": bool(DXC), "fxc": bool(FXC), "glslc": bool(GLSLC)})
    sys.exit(0 if ok else 1)
