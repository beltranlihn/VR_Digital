float pm = floor(PerfMode + 0.5);
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (pm >= 2.0) { return ColLit * Exposure + dith; }
float3 N = normalize(float3(Nw.xy * VI0.x - Nw.z * VI0.yz, Nw.z));
float3 V = normalize(CamV);
float2 guv = LPS.xy / max(GrainTile, 1.0);
float g = GrainAmt * saturate(1.0 - Dist / max(GrainFar, 1.0)) * (Texture2DSample(GT, GTSampler, guv).r - 0.5);
g += GrainMidAmt * (Texture2DSample(GT, GTSampler, guv * GrainMidRatio + 0.37).g - 0.5);
float sxx = LPS.z * StrataN;
float fw = max(abs(ddx(sxx)) + abs(ddy(sxx)), 1e-5);
float emb = 0.0;
[branch]
if (StrataAmt * LPS.w > 0.002)
{
  float px = (frac(sxx) - 0.5) / fw;
  emb = StrataAmt * LPS.w * saturate(0.2 / fw - 1.0) * clamp(px, -1.0, 1.0) * saturate(2.5 - abs(px));
}
float d = saturate((dot(N, LightDir) + Wrap) / (1.0 + Wrap));
d = lerp(d, d * d * (3.0 - 2.0 * d), TermSoft);
float amb = lerp(1.0, VC.g, OccAmt) * lerp(1.0, VC.b, TuckAmt);
float k = d * lerp(1.0, VC.r, ShadowAmt) + ToneAmt * VI0.w + emb;
k = saturate(k + g * (0.4 + 0.6 * k));
float3 col = lerp(lerp(ColShadow, ColMid, k), lerp(ColMid, ColLit, k), k);
col = lerp(col, ColDeep, saturate(DeepAmt * (1.0 - amb) * (1.0 - 0.6 * k)));
float ln = VC.a * 2.0 - 1.0;
col = lerp(col, ColRim, saturate(RimAmt * ln));
col = lerp(col, ColDeep, saturate(-CreaseAmt * ln));
float xs = saturate(dot(N, V)) / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 - 0.5 * dot(V, LightDir));
col = lerp(col, ColSheen, saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * VC.g));
[branch]
if (AerialAmt > 0.001)
{
  col = lerp(col, SkyHorizon, AerialAmt * (1.0 - exp(-Dist / max(AerialDist, 1.0))));
}
return col * Exposure + dith;
