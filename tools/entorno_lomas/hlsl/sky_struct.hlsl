struct FSky
{
  float3 Col(float3 d, float3 Zen, float3 Mid, float3 Hor, float3 Glow, float2 Sun, float MidEl, float GlowAmt,
             float GlowH, float cl, float3 CloudCol, float CloudAmt)
  {
    float z = saturate(d.z);
    float t1 = saturate(z / max(MidEl, 1e-3));
    float t2 = saturate((z - MidEl) / max(1.0 - MidEl, 1e-3));
    float3 c = lerp(Hor, Mid, t1 * t1 * (3.0 - 2.0 * t1));
    c = lerp(c, Zen, sqrt(t2));
    float2 hz = d.xy * rsqrt(max(dot(d.xy, d.xy), 1e-8));
    float g = saturate(dot(hz, Sun)); g *= g; g *= g;
    float ge = saturate(1.0 - z / max(GlowH, 1e-3));
    c = lerp(c, Glow, saturate(GlowAmt * g * ge * ge));
    return lerp(c, CloudCol, saturate(CloudAmt * cl * saturate(z * 8.0)));
  }
};
