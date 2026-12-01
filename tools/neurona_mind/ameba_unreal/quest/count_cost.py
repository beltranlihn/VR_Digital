# count_cost.py — makes an INSTRUMENTED copy of AmebaWPO.hlsl (counters for field / gapf calls, selected count) and a runner
# that prints the average work per vertex. Measures what the Quest pays today.
import os, sys, re
HL = sys.argv[1]
s = open(os.path.join(HL, 'AmebaWPO.hlsl'), encoding='utf-8').read()
s = s.replace('  float4 field(Texture2D T, float3 p)\n  {\n', '  float4 field(Texture2D T, float3 p)\n  {\n    C_FIELD++; C_PRIM += ns;\n', 1)
s = s.replace('  float gapf(Texture2D T, float3 p, float g)\n  {\n', '  float gapf(Texture2D T, float3 p, float g)\n  {\n    C_GAP++; C_PRIM += ns;\n', 1)
s = s.replace('bool clamped = false;', 'bool clamped = false; C_NS += F.ns;', 1)
s = s.replace('  clamped = true;', '  clamped = true; C_CLAMP++;', 1)
open('quest/AmebaWPO_count.hlsl', 'w', encoding='utf-8').write(s)
