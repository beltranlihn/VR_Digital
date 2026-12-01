// LomaSky: cielo (mitad alta) y agua espejo (mitad baja). Entradas: WP . CP . Zen . Mid . Hor . Glow . CloudCol . FogCol . WaterBody .
// WaterShallow . SunDir . SkyP (MidEl, GlowAmt, GlowH, CloudAmt) . SkyP2 (CloudScale, WindSpeed, tramado, banco de nubes) .
// FogP . WaterP (MinRefl, ReflKeep, RippleAmt, RippleSize cm) . WaterP2 (RippleFade cm, ShallowW, ShallowAmt, -) . Isle (cx, cy, 1/rx, 1/ry)
// . TimeP (x = desfase de tiempo, y = DbgCut) . SkyTex (T_LomaSky_SC)
float3 dv = normalize(WP - CP);
float Tt = View.GameTime + TimeP.x;
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = SkyP2.z * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
float up = step(0.0, dv.z);
float tW = CP.z / max(abs(dv.z), 1e-4);
float2 X0 = CP.xy + dv.xy * tW;
float2 ruv = X0 / max(WaterP.w, 1.0) + frac(float2(0.013, 0.007) * Tt);
float2 dxR = ddx(ruv), dyR = ddy(ruv);
float2 sh = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
if (TimeP.y == 6.0) { return lerp(lerp(WaterBody, Hor, 0.5), lerp(Hor, Zen, 0.5), up) + dith; }
float rAmp = (1.0 - up) * WaterP.z * saturate(1.0 - tW / max(WaterP2.x, 1.0));
float2 rn = (Texture2DSampleGrad(SkyTex, SkyTexSampler, ruv, dxR, dyR).ba - 0.5) * rAmp;
float3 d = normalize(float3(dv.xy + rn, abs(dv.z)));
float2 cuv = d.xy / (d.z + 0.12) * SkyP2.x + frac(SkyP2.y * Tt * float2(1.0, 0.35));
float4 cs = Texture2DSample(SkyTex, SkyTexSampler, cuv);
float cl = saturate(cs.r + cs.g * SkyP2.w * saturate(1.0 - d.z / 0.14));
FSky S;
float3 c = S.Col(d, Zen, Mid, Hor, Glow, sh, SkyP.x, SkyP.y, SkyP.z, cl, CloudCol, SkyP.w);
c = lerp(c, FogCol, FogP.z * (1.0 - smoothstep(0.0, 0.06, d.z)));
float f1 = 1.0 - saturate(-dv.z);
float f2 = f1 * f1;
float refl = WaterP.x + (1.0 - WaterP.x) * f2 * f2 * f1;
float3 w = lerp(WaterBody, c, refl);
float shal = saturate(1.0 - (length((X0 - Isle.xy) * Isle.zw) - 1.0) / max(WaterP2.y, 1e-3));
w = lerp(w, WaterShallow, shal * (1.0 - refl) * WaterP2.z);
float fw = FogP.z * (1.0 - exp(-max(tW - FogP.x, 0.0) / max(FogP.y, 1.0)));
w = lerp(w, FogCol, fw);
return lerp(w, c, up) + dith;
