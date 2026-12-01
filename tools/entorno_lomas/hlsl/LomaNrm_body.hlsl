// LomaNrm -> VertexInterpolator (normal en mundo) + Qh (q, p) por la salida adicional.
float3 Nn = normalize(cross(LU.xyz, LV.xyz));
[branch] if (TimeP.y != 4.0)
{
  float p1, p2;
  float3 P1 = F.Pos(q + float2(0.01, 0.0), float3(0.0, 0.0, 0.0), LU.xyz, LV.xyz, LC.w, Apex, LShape, A, B, Rm, phA, phB, p1);
  float3 P2 = F.Pos(q + float2(0.0, 0.01), float3(0.0, 0.0, 0.0), LU.xyz, LV.xyz, LC.w, Apex, LShape, A, B, Rm, phA, phB, p2);
  Nn = normalize(cross(P1 - P, P2 - P));
}
Qh = float3(q, p);
return Nn * LU.w;
