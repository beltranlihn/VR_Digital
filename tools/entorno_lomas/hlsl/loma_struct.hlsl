struct FLoma
{
  // q: punto del disco unidad (huella). C, AxU, AxV: centro y semiejes de la huella en mundo (cm). Hcm: altura (negativa en el espejo).
  // Shape = (campana, curva de la cresta, filo de la cresta, cuanto de arista) . UndA/UndB = (kx, ky, -, amplitud)
  // Rim = (a2c, a2s, a3c, a3s) . phA = fase de la onda viajera (0..1) . phB = coseno de la estacionaria
  float3 Pos(float2 q, float3 C, float3 AxU, float3 AxV, float Hcm, float2 Apex, float4 Shape,
             float4 UndA, float4 UndB, float4 Rim, float phA, float phB, out float p)
  {
    float b = 1.0 - dot(q, q);
    float2 qa = q - Apex * b;
    float e = 1.0 - dot(qa, qa);
    p = e * lerp(1.0, max(e, 0.0), Shape.x);
    float s = qa.y - Shape.y * sin(3.14159265 * qa.x);
    float tent = saturate(1.0 - Shape.z * sqrt(s * s + 0.02));
    p *= lerp(1.0, tent, Shape.w);
    float wA = sin(6.2831853 * frac(dot(q, UndA.xy) - phA));
    float wB = sin(6.2831853 * frac(dot(q, UndB.xy))) * phB;
    p *= 1.0 + UndA.w * wA + UndB.w * wB;
    float h2 = Rim.x * (q.x * q.x - q.y * q.y) + Rim.y * (2.0 * q.x * q.y);
    float h3 = Rim.z * (q.x * q.x * q.x - 3.0 * q.x * q.y * q.y) + Rim.w * (3.0 * q.x * q.x * q.y - q.y * q.y * q.y);
    float2 qw = q * (1.0 + h2 + h3);
    return C + AxU * qw.x + AxV * qw.y + float3(0.0, 0.0, Hcm * p);
  }
};
