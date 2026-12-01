// ArbFondoPS - sky (IsSky = 1, on an inverted sphere) or sand (IsSky = 0, on the floor) of the bush test level.
// Port of SKY / GROUND of web/arbusto-lab. WP / CP world (cm), LW light dir world, Haze m; palette linear.
float3 dv = WP - CP;
float3 dir = normalize(dv);
float3 c;
if (IsSky > 0.5) {
  float e = saturate(dir.z);
  c = lerp(SkyHor, SkyTop, smoothstep(0.0, 0.55, e));
  float glow = pow(saturate(dot(dir, LW)), 5.0);
  c = lerp(c, Lit, glow * 0.55 * (1.0 - smoothstep(0.0, 0.6, e)));
} else {
  float2 p = WP.xy * 0.01;
  float2 d1 = normalize(float2(0.8, 0.6)); float2 d2 = normalize(float2(-0.3, 1.0));
  float w = sin(p.x * 0.31 + p.y * 0.17) * 1.2;
  float ph = dot(p, d1) * 7.5 + w + 0.8 * sin(dot(p, d2) * 1.3);
  float fade = exp(-length(dv) * 0.01 / 22.0);
  float2 grd = d1 * 7.5 * cos(ph) * 0.010 * fade;
  float3 n = normalize(float3(0.0, 0.0, 1.0) + float3(-grd, 0.0) * 4.0);
  float keyT = saturate((dot(n, LW) + 0.6) / 1.6);
  float tone = 0.93 + 0.07 * sin(p.x * 0.05 + 1.0) * sin(p.y * 0.07 + 2.0);
  c = lerp(SandDark, Sand, keyT) * tone;
  float3 hz = lerp(SkyHor, Lit, pow(saturate(dot(dir, LW)), 5.0) * 0.55);
  c = lerp(c, hz, 1.0 - exp(-length(dv) * 0.01 / max(Haze, 1.0)));
}
return c / (1.0 + 0.04 * c);
