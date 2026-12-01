// Entradas comunes: N (normal interpolada) . Qh (q.x, q.y, p) . WP (posicion del pixel, ya desplazada) . CP (camara) . LU (w = signo del
// espejo) . LV . LDet (escala de UV, tono) . FamA/FamB (perillas de la familia, en la MI) . C0..C5 (colores de la familia, MPC) .
// FogCol . WaterBody . SunDir (xyz, w = wrap) . FogP (inicio, distancia, maximo, caida en altura) . WaterP (MinRefl, ReflKeep, -, -) .
// SkyP2 (z = tramado) . TimeP (y = DbgCut) . Tex (T_LomaDetail_SC)
float3 n = normalize(N);
float Ms = LU.w;
float3 Vv = CP - WP;
float Dist = length(Vv);
float3 V = Vv / max(Dist, 1e-3);
float3 Ls = float3(SunDir.x, SunDir.y, SunDir.z * Ms);
float ndl = saturate((dot(n, Ls) + SunDir.w) / (1.0 + SunDir.w));
float ndv = saturate(dot(n, V));
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = SkyP2.z * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
float2 q = Qh.xy * LDet.x;
float h = saturate(Qh.z);
float hb = lerp(0.86, 1.03, saturate(h * 3.0)) * (1.0 + LDet.y);
