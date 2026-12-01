// ElegWPO5 (E5): respiracion + fusion de poses (B y C desde la textura TP) + viaje de las crestas. Desplazamiento LOCAL (cm).
float pm = floor(PerfMode + 0.5);
if (pm == 1.0 || pm == 3.0) { return float3(0.0, 0.0, 0.0); }
#include_pose
float4 pB = Texture2DSampleLevel(TP, TPSampler, TXY, 0.0);
float4 pC = Texture2DSampleLevel(TP, TPSampler, TXY + float2(0.5, 0.0), 0.0);
float dr = w.y * pB.x + w.z * pC.x;
float dz = w.y * pB.y + w.z * pC.y;
// E7: fase de la ondulacion INTEGRADA en el BP (PSwell2.z, PSwell2.w = 1): MorphSpeed cambia en vivo sin saltos
float mph = (PSwell2.w > 0.5) ? PSwell2.z : MorphSpeed * Tt;
float a = 6.2831853 * frac(mph / 47.0 + DzPh.y);
float b = 6.2831853 * frac(mph / 71.0 - 1.7 * DzPh.y + 0.31);
float m = MorphAmt * MvTone.x * (0.65 * sin(a) + 0.35 * sin(b));
float dzb = DzPh.x * (ReliefScale * (1.0 + m) - 1.0);
float dzt = tA * DzPh.x * tw;
return float3(cz * dr, sz * dr, dz + dzb + dzt);
