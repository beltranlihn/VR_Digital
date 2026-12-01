// LomaSkyV2 (PLAN-V2 5.3 D): solo cielo (el agua ahora es la laguna del terreno). Degradado de 3 colores + resplandor + cirros +
// banco de nubes + cordilleras pintadas (AtmP.w). Debajo del horizonte (lo que el anillo lejano no tapa) = el mismo cielo espejado.
// Entradas: WP . CP . Zen . Mid . Hor . Glow . CloudCol . FogCol . WaterBody . WaterShallow . SunDir . SkyP . SkyP2 . FogP . WaterP .
// WaterP2 . AtmP . TimeP . SkyTex
float3 dv = normalize(WP - CP);
float Tt = View.GameTime + TimeP.x;
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = SkyP2.z * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
float3 d = float3(dv.xy, abs(dv.z));
float2 cuv = d.xy / (d.z + 0.12) * SkyP2.x + frac(SkyP2.y * Tt * float2(1.0, 0.35));
float2 dxC = ddx(cuv), dyC = ddy(cuv);
float2 sh = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
if (TimeP.y == 6.0) { return lerp(Hor, Zen, 0.5) + dith; }
float4 cs = Texture2DSampleGrad(SkyTex, SkyTexSampler, cuv, dxC, dyC);
float cl = saturate(cs.r + cs.g * SkyP2.w * saturate(1.0 - d.z / 0.14));
FSky S;
float3 c = S.Col(d, Zen, Mid, Hor, Glow, sh, SkyP.x, SkyP.y, SkyP.z, cl, CloudCol, SkyP.w);
[branch] if (d.z < 0.14)
{
  float2 hz = d.xy * rsqrt(max(dot(d.xy, d.xy), 1e-8));
  float rA = 0.078 + 0.020 * sin(9.0 * hz.x + 2.0 * hz.y) + 0.012 * sin(14.0 * hz.y - 5.0 * hz.x + 1.3) + 0.006 * sin(23.0 * hz.x + 0.7);
  float rB = 0.052 + 0.016 * sin(7.0 * hz.y + 3.0 * hz.x + 2.1) + 0.010 * sin(17.0 * hz.x - 4.0 * hz.y);
  float wa = 0.0012;
  c = lerp(c, lerp(c, Mid * 0.8, 0.08), AtmP.w * smoothstep(rA + wa, rA - wa, d.z));
  c = lerp(c, lerp(c, Mid * 0.7, 0.14), AtmP.w * smoothstep(rB + wa, rB - wa, d.z));
}
return c + dith;
