float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (floor(PerfMode + 0.5) >= 2.0) { return SkyHorizon * Exposure + dith; }
float3 dv = -normalize(CamV);
float t = saturate(dv.z / max(SkyGradTop, 0.01));
float3 sky = lerp(SkyHorizon, SkyZenith, t * t * (3.0 - 2.0 * t));
float2 hz = dv.xy * rsqrt(max(dot(dv.xy, dv.xy), 1e-8));
float2 gh = GlowDir.xy * rsqrt(max(dot(GlowDir.xy, GlowDir.xy), 1e-8));
float gaz = pow(saturate(0.5 + 0.5 * dot(hz, gh)), max(GlowPow, 0.1));
float ge = saturate(abs(dv.z - GlowDir.z) / max(GlowHeight, 0.001));
sky = lerp(sky, SkyGlow, saturate(GlowAmt * gaz * (1.0 - ge * ge * (3.0 - 2.0 * ge))));
return sky * Exposure + dith;
