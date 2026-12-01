// ElegPoseN (E5, vertice -> interpolador): normal LOCAL de las tres poses mezclada + correccion del viaje de las crestas
#include_pose
float4 pB = Texture2DSampleLevel(TP, TPSampler, TXY, 0.0);
float4 pC = Texture2DSampleLevel(TP, TPSampler, TXY + float2(0.5, 0.0), 0.0);
float3 nA = float3(NA, sqrt(saturate(1.0 - dot(NA, NA))));
float3 nB = float3(pB.zw, sqrt(saturate(1.0 - dot(pB.zw, pB.zw))));
float3 nC = float3(pC.zw, sqrt(saturate(1.0 - dot(pC.zw, pC.zw))));
float3 N = normalize(w.x * nA + w.y * nB + w.z * nC);
// el viaje escala la pendiente de la cresta (1 + tA tw) y le agrega la pendiente a lo largo de ella
float gt = tA * DzPh.x * 4.0 * tc / rr;
N.xy = N.xy * (1.0 + tA * tw) - gt * float2(-sz, cz) * N.z;
return float4(N, 0.0);
