// ElegPoseL (E5, vertice -> interpolador): Sun, Occ, Tuck, Line de las tres poses, mezclados con los mismos pesos
#include_pose
float4 LB = Texture2DSampleLevel(TL, TLSampler, TXY, 0.0);
float4 LC = Texture2DSampleLevel(TL, TLSampler, TXY + float2(0.5, 0.0), 0.0);
return w.x * LA + w.y * LB + w.z * LC;
