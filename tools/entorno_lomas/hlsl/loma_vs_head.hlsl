// Entradas: LP (posicion local, disco de radio 100) . LC (centro xyz, w = altura cm con signo del espejo) . LU (semieje U xyz, w = signo
// del espejo) . LV (semieje V xyz, w = semilla) . LApex . LShape . LUndA . LUndB . LRim . LT (periodo A, periodo B, periodo de la orilla,
// 1 = se mueve) . TimeP (MPC: desfase de tiempo, DbgCut) . WaterP2 (MPC: w = bamboleo del reflejo)
FLoma F;
float Tt = View.GameTime + TimeP.x;
float k = (TimeP.y == 4.0) ? 0.0 : LT.w;
float Seed = LV.w;
float phA = frac(Tt / max(LT.x, 1.0) + Seed);
float phB = cos(6.2831853 * frac(Tt / max(LT.y, 1.0) + Seed * 1.7));
float2 Apex = LApex.xy + k * LApex.zw * float2(sin(6.2831853 * frac(Tt / 37.0 + Seed)), sin(6.2831853 * frac(Tt / 53.0 + Seed * 2.3)));
float rr = 6.2831853 * frac(Tt / max(LT.z, 1.0) + Seed * 0.7);
float4 Rm = LRim + k * 0.05 * float4(sin(rr), cos(rr), 0.0, 0.0);
float4 A = LUndA; A.w *= k;
float4 B = LUndB; B.w *= k;
float2 q = LP.xy * 0.01;
float p;
float3 P = F.Pos(q, float3(0.0, 0.0, 0.0), LU.xyz, LV.xyz, LC.w, Apex, LShape, A, B, Rm, phA, phB, p);
