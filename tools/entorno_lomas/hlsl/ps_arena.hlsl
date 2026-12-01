// ARENA (mate + grano + rizaduras cerca + orilla mojada). C0 SandShadow . C1 SandLit . C2 WaterShallow . C3 Accent
// FamA = (escala del grano, cantidad de grano, cantidad de rizadura, distancia de fundido cm) . FamB = (largo de rizadura cm, banda mojada, cuanto moja, -)
float2 uvA = q * FamA.x;
float2 dxA = ddx(uvA), dyA = ddy(uvA);
if (TimeP.y == 3.0) { return lerp(C0, C1, 0.6) + dith; }
float4 t = Texture2DSampleGrad(Tex, TexSampler, uvA, dxA, dyA);
float rip = FamA.z * saturate(1.0 - Dist / max(FamA.w, 1.0));
float2 rd = float2(0.8, 0.6);
float ph = 6.2831853 * (dot(WP.xy, rd) / max(FamB.x, 1.0) + 1.5 * t.g);
float3 n2 = normalize(n + rip * sin(ph) * float3(rd, 0.0));
float ndl2 = saturate((dot(n2, Ls) + SunDir.w) / (1.0 + SunDir.w));
float3 col = lerp(C0, C1, ndl2) * hb * (1.0 + FamA.y * (t.b - 0.5) + 0.5 * FamA.y * (t.r - 0.5));
float wet = saturate(1.0 - h / max(FamB.y, 1e-3)) * FamB.z;
col = lerp(col, C2 * lerp(0.7, 1.0, ndl2), wet);
