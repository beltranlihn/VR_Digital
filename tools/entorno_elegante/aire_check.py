# -*- coding: utf-8 -*-
"""aire_check.py - E8: compila ElegAireVS/PS (y el BreathAirVS original) con fxc SM5 para contar instrucciones."""
import glob, os, re, subprocess, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent / "hlsl"
ORIG = Path(__file__).resolve().parents[2] / ".claude/skills/unreal-vr/scripts/hlsl/BreathAirVS.hlsl"
FXC = sorted(glob.glob(r"C:\Program Files (x86)\Windows Kits\10\bin\*\x64\fxc.exe"))[-1]
F3 = ['LP', 'CamL', 'MouthL', 'LagM', 'LagA', 'LagR', 'LagU', 'UpL']
F2 = ['Crn', 'Sa', 'Sb', 'Sc']
F4 = ['AirT', 'AirE', 'Trail', 'Trail2']
SC = ("InTilt InNear InFar InSpreadH InSpreadV InAccel InSwirl InAlpha InSizeCm InFocus FocusDist FocusTilt OutTilt PlumeLen "
      "OutStart OutDecel OutSpread OutFlat Buoy Turb OutAlpha OutSizeCm OutGrow NearMin NearFull ElevMax ElevSoft MaxDeg MaxDegOut "
      "SpeedFade0 SpeedFade1").split()
def ty(n): return 'float3' if n in F3 else 'float2' if n in F2 else 'float4' if n in F4 else 'float'
def split_struct(code):
    # Unreal mete el codigo dentro de una funcion: un struct con metodos ahi adentro no lo acepta fxc; se saca afuera
    m = re.search(r"struct EALib\s*\{.*?\n\};\n", code, re.S)
    return (m.group(0), code.replace(m.group(0), "")) if m else ("", code)
def comp(src, prof):
    p = Path(tempfile.gettempdir()) / ("ea_%s.hlsl" % prof)
    p.write_text(src, encoding="utf-8")
    r = subprocess.run([FXC, "/T", prof, "/E", "main", "/O3", str(p)], capture_output=True, text=True)
    n = re.findall(r"// Approximately (\d+) instruction", r.stdout)
    return r.returncode, n, (r.stderr or "")[-700:]
def vs(code, names):
    st, body = split_struct(code)
    cb = "\n".join("  %s cb_%s;" % (ty(n), n) for n in names)
    return ("cbuffer C:register(b0){\n%s\n};\n%s\nfloat3 F(%s, inout float4 AirV)\n{\n%s\n}\n"
            "float4 main(float3 p:POSITION):SV_Position{float4 AirV=0; float3 o=F(%s, AirV); return float4(p+o,1+AirV.x+AirV.y+AirV.z+AirV.w);}\n"
            % (cb, st, ", ".join("%s %s" % (ty(n), n) for n in names), body, ", ".join("cb_" + n for n in names)))
names = F2 + F3 + F4 + SC
print("ElegAireVS ", comp(vs((H / "ElegAireVS.hlsl").read_text(encoding="utf-8"), names), "vs_5_0"))
print("BreathAirVS", comp(vs(ORIG.read_text(encoding="utf-8"), [n for n in names if n not in ("Trail", "Trail2")]), "vs_5_0"))
ps = (H / "ElegAirePS.hlsl").read_text(encoding="utf-8")
print("ElegAirePS ", comp("cbuffer C:register(b0){float4 cb_AirV; float3 cb_InColor; float3 cb_OutColor;};\n"
                          "float3 F(float4 AirV, float3 InColor, float3 OutColor, inout float Alpha)\n{\n%s\n}\n"
                          "float4 main():SV_Target{float Alpha=0; float3 c=F(cb_AirV,cb_InColor,cb_OutColor,Alpha); return float4(c,Alpha);}\n" % ps, "ps_5_0"))
