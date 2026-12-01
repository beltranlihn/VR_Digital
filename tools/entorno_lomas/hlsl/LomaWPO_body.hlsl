// LomaWPO -> World Position Offset. La loma (o su espejo) en mundo, menos la posicion plana del disco.
float3 W0 = LU.xyz * q.x + LV.xyz * q.y;
float3 O = P - W0;
// bamboleo del reflejo: crece con la profundidad (0 en la orilla), solo en el espejo
float wob = (LU.w < 0.0) ? WaterP2.w * P.z : 0.0;
float wph = 6.2831853 * frac(dot(LC.xy + P.xy, float2(0.00037, 0.00029)) - Tt * 0.11);
O.xy += wob * float2(sin(wph), cos(wph * 1.3));
return O;
