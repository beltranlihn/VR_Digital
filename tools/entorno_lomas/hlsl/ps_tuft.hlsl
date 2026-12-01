// FLECOS (hito 6): de la raiz a la punta por la altura de la hoja (UV0.y), luz con la normal de la loma en la raiz y borde claro
// en la punta a contraluz. Colores como el pasto: C0..C2 = A, C3..C5 = B. LDet.z = Family de la loma (BP): 1 -> A, 2 -> B.
float hgt = UV0.y;
float vb = saturate(LDet.z - 1.0);
float3 Root = lerp(C0.rgb, C3.rgb, vb);
float3 Tip = lerp(C1.rgb, C4.rgb, vb);
float3 Rim = lerp(C2.rgb, C5.rgb, vb);
if (TimeP.y == 3.0) { return lerp(Root, Tip, 0.6) + dith; }
float3 alb = lerp(Root, Tip, saturate(0.1 + 0.8 * hgt));
float3 col = alb * lerp(float3(0.62, 0.66, 0.76), float3(1.0, 1.0, 1.0), ndl) * hb;
float back = saturate(0.5 - 0.5 * dot(V, Ls));
col = lerp(col, Rim, saturate(FamB.y * 0.35 * hgt * hgt * lerp(FamB.z, 1.0, back)));
