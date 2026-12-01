import glob, os, re, subprocess, sys
from pathlib import Path
A = Path(sys.argv[1])
F, F2, F3, F4 = "float", "float2", "float3", "float4"
C = {
 "ElegWPO": dict(kind="vs", rt=F3, ins=[("DzPh",F2,"v"),("MvTone",F2,"v")]+[(n,F,"c") for n in "MorphAmt MorphSpeed TimeOfs ReliefScale PerfMode".split()]),
 "ElegVS": dict(kind="vs", rt=F4, ins=[("LP",F3,"v"),("DzPh",F2,"v"),("MvTone",F2,"v")]+[(n,F,"c") for n in "MorphAmt MorphSpeed TimeOfs ReliefScale SwellSlope SwellScale SwellSpeed SwellNear SwellFull PerfMode".split()]),
 "ElegPS": dict(kind="ps", rt=F3, ins=[("VC",F4,"v"),("Nw",F3,"v"),("VI0",F4,"v"),("LPS",F4,"v"),("CamV",F3,"v"),("Dist",F,"v"),("LightDir",F3,"c")]
     +[(n,F,"c") for n in "PerfMode Wrap TermSoft ShadowAmt OccAmt TuckAmt DeepAmt".split()]
     +[(n,F3,"c") for n in "ColLit ColMid ColShadow ColDeep ColRim ColSheen SkyHorizon".split()]
     +[(n,F,"c") for n in "RimAmt CreaseAmt Sheen SheenW SheenBack GrainTile GrainAmt GrainFar GrainMidRatio GrainMidAmt StrataN StrataAmt ToneAmt AerialAmt AerialDist Exposure DitherAmt".split()]
     +[("GT","tex","t")]),
 "ElegSkyPS": dict(kind="ps", rt=F3, ins=[("CamV",F3,"v")]+[(n,F3,"c") for n in "SkyZenith SkyHorizon SkyGlow GlowDir".split()]
     +[(n,F,"c") for n in "SkyGradTop GlowPow GlowHeight GlowAmt Exposure DitherAmt PerfMode".split()]),
}
# referencia: el suelo de Breath (ValleyPS / ValleyHeightVS / ValleyGradVS) con el mismo envoltorio, para comparar
REF = Path(sys.argv[2]) if len(sys.argv) > 2 else None
def body(p):
    return "\n".join(l for l in p.read_text(encoding="utf-8").splitlines() if not l.strip().startswith("//"))
if REF:
    vsin = [("LP",F3,"v")]+[(n,F,"c") for n in ("Part PerfMode HillAmp HillScale HillSeed HillNear HillFull HillFade HillEnd DuneLow DuneHigh FarBase FarAmp FarScale FarSeed FarIn FarFull FarCrest FarBack SwellAmp SwellNear SwellIn SwellFar SwellScale SwellSpeed SwellSeed MorphAmt MorphSpeed SwellTimeOfs").split()]
    C["REF_ValleyHeightVS"] = dict(kind="vs", rt=F3, ins=vsin, src=REF/"ValleyHeightVS.hlsl")
    C["REF_ValleyGradVS"] = dict(kind="vs", rt=F4, ins=vsin+[("SwellShade",F,"c"),("SwellShadeFull",F,"c")], src=REF/"ValleyGradVS.hlsl")
    psin = [("VI1",F4,"v"),("LPi",F3,"v"),("CamL",F3,"v"),("Dist",F,"v"),("Part",F,"c"),("PerfMode",F,"c"),("LightDir",F3,"c"),("Wrap",F,"c"),("ShadeFloor",F,"c"),("SlopeDark",F,"c"),
            ("ColLit",F3,"c"),("ColShadow",F3,"c"),("ColSheen",F3,"c"),("Sheen",F,"c"),("SheenW",F,"c"),("SheenBack",F,"c"),("CrestLight",F,"c"),("ShadowCenter",F3,"c"),("ShadowRadius",F,"c"),
            ("ShadowStrength",F,"c"),("ShadowSoft",F,"c"),("ShadowTint",F3,"c"),("ShadowMax",F,"c"),("SkyZenith",F3,"c"),("SkyHorizon",F3,"c"),("SkyGlow",F3,"c"),("SkyGradTop",F,"c"),
            ("GlowDir",F3,"c"),("GlowPow",F,"c"),("GlowHeight",F,"c"),("GlowAmt",F,"c"),("MoonDir",F3,"c"),("MoonCosR",F,"c"),("MoonEdge",F,"c"),("MoonColor",F3,"c"),("MoonOpacity",F,"c"),
            ("MoonFill",F,"c"),("MoonRim",F,"c"),("FogStart",F,"c"),("FogDist",F,"c"),("FogMax",F,"c"),("HFogDist",F,"c"),("HFogFall",F,"c"),("DitherAmt",F,"c")]
    C["REF_ValleyPS"] = dict(kind="ps", rt=F3, ins=psin, src=REF/"ValleyPS.hlsl")
def wrap(name, c):
    code = body(c["src"]) if "src" in c else (A/(name+".hlsl")).read_text()
    ins = c["ins"]
    cb = "\n".join("  %s cb_%s;" % (t, n) for n, t, k in ins if k == "c")
    tex = "".join("Texture2D t_%s : register(t0);\nSamplerState s_%s : register(s0);\n" % (n, n) for n, t, k in ins if k == "t")
    params, args, sig = [], [], []
    i = 0
    for n, t, k in ins:
        if k == "t":
            params += ["Texture2D %s" % n, "SamplerState %sSampler" % n]; args += ["t_"+n, "s_"+n]
        else:
            params.append("%s %s" % (t, n))
            if k == "v":
                sig.append("%s in%s : TEXCOORD%d" % (t, n, i)); i += 1; args.append("in"+n)
            else: args.append("cb_"+n)
    head = ("struct FViewStub { float GameTime; };\ncbuffer ViewCB : register(b0) { FViewStub View; };\ncbuffer MatCB : register(b1)\n{\n%s\n};\n%s"
            "float4 Texture2DSample(Texture2D T, SamplerState S, float2 uv) { return T.Sample(S, uv); }\n" % (cb, tex))
    rt = c["rt"]
    if c["kind"] == "vs":
        pst = "struct FMaterialVertexParameters { float3 Dummy; };"
        fn = "%s CustomExpression0(FMaterialVertexParameters Parameters, %s)\n{\n%s\n}\n" % (rt, ", ".join(params), code)
        ent = ("float4 main(float3 inPos : POSITION, %s, out %s oQ : TEXCOORD0) : SV_Position\n{\n  FMaterialVertexParameters P; P.Dummy = inPos;\n"
               "  %s o = CustomExpression0(P, %s);\n  oQ = o;\n  return float4(inPos + o.xyz, 1.0);\n}\n" % (", ".join(sig), rt, rt, ", ".join(args)))
    else:
        pst = "struct FMaterialPixelParameters { float4 SvPosition; };"
        fn = "%s CustomExpression0(FMaterialPixelParameters Parameters, %s)\n{\n%s\n}\n" % (rt, ", ".join(params), code)
        ent = ("float4 main(float4 sv : SV_Position, %s) : SV_Target\n{\n  FMaterialPixelParameters P; P.SvPosition = sv;\n"
               "  return float4(CustomExpression0(P, %s), 1.0);\n}\n" % (", ".join(sig), ", ".join(args)))
    return head + pst + "\n" + fn + "\n" + ent
def newest(p):
    c = sorted(glob.glob(p)); return c[-1] if c else None
KITS = r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64"
NDK = os.path.join(os.environ.get("LOCALAPPDATA", ""), r"Android\Sdk\ndk\*\shader-tools\windows-x86_64")
DXC, FXC = newest(os.path.join(KITS, "dxc.exe")), newest(os.path.join(KITS, "fxc.exe"))
GLSLC, SPVVAL = newest(os.path.join(NDK, "glslc.exe")), newest(os.path.join(NDK, "spirv-val.exe"))
print("tools", bool(DXC), bool(FXC), bool(GLSLC), bool(SPVVAL))
def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True); return p.returncode, (p.stdout+p.stderr).strip()
for name, c in C.items():
    src = A/("w_%s.hlsl" % name); src.write_text(wrap(name, c), encoding="ascii", errors="ignore"); k = c["kind"]; r = {}
    if DXC:
        rc, out = run([DXC, "-nologo", "-T", k+"_6_0", "-E", "main", "-WX", "-O3", "-Fo", str(A/(name+".dxil")), str(src)]); r["dxc"] = "ok" if rc == 0 else out[-700:]
    if FXC:
        rc, out = run([FXC, "/nologo", "/T", k+"_5_0", "/E", "main", "/O3", "/Fc", str(A/(name+".asm")), "/Fo", str(A/(name+".dxbc")), str(src)])
        r["fxc"] = "ok" if rc == 0 else out[-700:]
        if rc == 0:
            asm = (A/(name+".asm")).read_text(errors="ignore")
            m = re.search(r"Approximately (\d+) instruction slots used", asm); r["slots"] = int(m.group(1)) if m else None
            r["tex"] = len(re.findall(r"^\s*sample", asm, re.M))
            r["warn"] = [l for l in out.splitlines() if "warning" in l][:4]
    if GLSLC:
        spv = A/(name+".spv")
        rc, out = run([GLSLC, "-x", "hlsl", "-fshader-stage="+("vert" if k == "vs" else "frag"), "-fentry-point=main", "--target-env=vulkan1.1", "-O", "-o", str(spv), str(src)])
        if rc == 0 and SPVVAL: rc, out = run([SPVVAL, "--target-env", "vulkan1.1", str(spv)])
        r["spirv"] = "ok" if rc == 0 else out[-700:]
    print(name, r)
