// ElegPoseVS (E5, vertice -> dos interpoladores): Sun/Occ/Tuck/Line (salida) y la normal LOCAL (salida extra NOut) de las
// tres poses, mezcladas con los mismos pesos que la geometria, mas la correccion de la normal por el viaje de las crestas
#include_pose
float4 pB = Texture2DSampleLevel(TP, TPSampler, TXY, 0.0);
float4 pC = Texture2DSampleLevel(TP, TPSampler, TXY + float2(0.5, 0.0), 0.0);
float4 LB = Texture2DSampleLevel(TL, TLSampler, TXY, 0.0);
float4 LC = Texture2DSampleLevel(TL, TLSampler, TXY + float2(0.5, 0.0), 0.0);
float3 nA = float3(NA, sqrt(saturate(1.0 - dot(NA, NA))));
float3 nB = float3(pB.zw, sqrt(saturate(1.0 - dot(pB.zw, pB.zw))));
float3 nC = float3(pC.zw, sqrt(saturate(1.0 - dot(pC.zw, pC.zw))));
float3 N = normalize(w.x * nA + w.y * nB + w.z * nC);
// pendientes de la mezcla: radial y tangencial (local, en cm/cm)
float2 g = -N.xy / max(N.z, 0.05);
float gr = g.x * cz + g.y * sz;
float gtg = -g.x * sz + g.y * cz;
// los pesos cambian con el azimut: eso inclina la superficie mezclada a lo largo de la cresta (medido: sin esto, p99 15-27 grados)
gtg += (dw.y * (pB.y - gr * pB.x) + dw.z * (pC.y - gr * pC.x)) / rr;
// el viaje escala la pendiente de la cresta (1 + tA tw) y le agrega la pendiente a lo largo de ella
gr *= (1.0 + tA * tw);
gtg = gtg * (1.0 + tA * tw) + tA * DzPh.x * 4.0 * tc / rr;
N = normalize(float3(-(gr * cz - gtg * sz), -(gr * sz + gtg * cz), 1.0));
NOut = float4(N, 0.0);
return w.x * LA + w.y * LB + w.z * LC;
