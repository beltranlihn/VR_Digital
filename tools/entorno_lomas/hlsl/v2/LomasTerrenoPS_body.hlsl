// LomasTerrenoPS (PLAN-V2 5.3 A) - reemplaza a ValleyPS en M_LomasValle_SC. Unlit, espacio local = mundo (terreno en el origen, sin rotar).
// VI1 = (dh/dx, dh/dy, h, hf) . LPi = posicion local . CamL = hacia la camara (local) . Dist = distancia real (cm)
// MI: SlopeDark, CrestLight, Sheen, SheenW, SheenBack, DitherAmt, TerrP = (RipLen cm, RipAmt, RipFar cm, HoleR cm), FamDir (xy)
// MPC: TimeP (x desfase, y DbgCut) . Isle (laguna: cx, cy, 1/rx, 1/ry) . WaterP (MinRefl, -, RippleAmt, RippleSize) .
//      WaterP2 (RippleFade, ShallowW = suavidad de la orilla, ShallowAmt, -) . LandP (FamK, FamR, FamLen, ShoreH) . FogP . AtmP . SunDir . SkyP
//      y los colores (llegan float4: se usan con .rgb)
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
float r2 = dot(LPi.xy, LPi.xy);
if (TimeP.y == 2.0 || r2 < TerrP.w * TerrP.w) { return SandLit + dith; }
float Tt = View.GameTime + TimeP.x;
float3 V = normalize(CamL);
float3 dv = -V;
float2 lq = (LPi.xy - Isle.xy) * Isle.zw;
float lm = 1.0 - dot(lq, lq) + 0.18 * sin(3.1 * lq.x + 1.3) * sin(2.3 * lq.y + 0.7);
float wet = smoothstep(0.0, max(WaterP2.y, 1e-3), lm) * (1.0 - smoothstep(0.0, max(LandP.w, 1.0), VI1.z));
float2 rn = float2(0.0, 0.0);
[branch] if (wet > 0.002)
{
  float ra = WaterP.z * saturate(1.0 - Dist / max(WaterP2.x, 1.0));
  float2 rp = LPi.xy / max(WaterP.w, 1.0);
  rn = ra * float2(sin(6.2831853 * (0.8 * rp.x + 0.6 * rp.y) + 0.9 * Tt),
                   sin(6.2831853 * 1.7 * (0.9 * rp.y - 0.5 * rp.x) - 0.7 * Tt));
}
float fog = 0.0;
[branch] if (Dist > FogP.x && TimeP.y != 5.0)
{
  float Hf = max(FogP.w, 1.0);
  float z1 = max(VI1.z, 0.0);
  float z0 = max(VI1.z + V.z * Dist, 0.0);
  float e0 = exp(-z0 / Hf);
  float dz = z1 - z0;
  float Fh = e0;
  if (abs(dz) > 1.0) { Fh = Hf * (e0 - exp(-z1 / Hf)) / dz; }
  float bank = 1.0 + AtmP.y * sin(LPi.x * 0.00021 + 0.13 * Tt) * sin(LPi.y * 0.00017 - 0.09 * Tt);
  fog = FogP.z * (1.0 - exp(-(Dist - FogP.x) * (1.0 / max(FogP.y, 1.0) + bank * Fh / max(FogP.y * AtmP.x, 1.0))));
}
float3 sky = SkyHorizon;
[branch] if (fog > 0.0 || wet > 0.002)
{
  float3 d = normalize(float3(dv.xy + rn, abs(dv.z)));
  float2 sh = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
  FSky S;
  sky = S.Col(d, SkyZenith, SkyMid, SkyHorizon, SunGlow, sh, SkyP.x, SkyP.y, SkyP.z, 0.0, SkyHorizon, 0.0);
}
float3 N = float3(-VI1.x, -VI1.y, 1.0);
[branch] if (Dist < TerrP.z)
{
  float2 rd = float2(0.8, 0.6);
  float ph = dot(LPi.xy, rd) / max(TerrP.x, 1.0) + 1.6 * sin(dot(LPi.xy, float2(-0.6, 0.8)) / (7.0 * max(TerrP.x, 1.0)));
  N.xy += TerrP.y * (1.0 - Dist / TerrP.z) * cos(6.2831853 * ph) * rd;
}
N = normalize(N);
float k = saturate((dot(N, SunDir.xyz) + SunDir.w) / (1.0 + SunDir.w)) * saturate(1.0 - SlopeDark * (1.0 - N.z));
float r = sqrt(max(r2, 1.0));
float fam = saturate(0.5 + LandP.x * dot(LPi.xy / r, FamDir.xy) + LandP.y * sin(r / max(LandP.z, 1.0)));
float hf = saturate(VI1.w);
float t = hf * hf * (3.0 - 2.0 * hf);
float3 cS = lerp(SandShadow, lerp(GrassARoot, GrassBRoot, fam), t);
float3 cL = lerp(SandLit, lerp(GrassATip, GrassBTip, fam), t);
float3 col = lerp(cS, cL, k);
col = lerp(col, cL, CrestLight * hf * hf);
float xs = saturate(dot(N, V)) / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 + 0.5 * dot(dv, SunDir.xyz));
col = lerp(col, lerp(GrassARim, GrassBRim, fam), saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * (1.0 - fog)));
float f1 = 1.0 - saturate(-dv.z);
float f2 = f1 * f1;
float3 w = lerp(WaterBody, sky, WaterP.x + (1.0 - WaterP.x) * f2 * f2 * f1);
w = lerp(w, WaterShallow, WaterP2.z * (1.0 - smoothstep(0.0, 0.35, lm)) * (1.0 - f2));
col *= 1.0 - 0.18 * smoothstep(-2.0 * WaterP2.y, 0.0, lm) * (1.0 - wet);
col = lerp(col, w, wet);
return lerp(col, sky, fog) + dith;
