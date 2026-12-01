// TuftWPO -> World Position Offset de los flecos (hito 6). Cada mechon = 3 hojas triangulares con la raiz sobre la MISMA funcion de
// altura de la loma (P en la raiz). UV0 = (lado -1..1, altura 0..1) . UV1 = (angulo 0..1, semilla 0..1) . LDet = (densidad 0..1,
// alto de la hoja cm, -, -). La hoja se ensancha con la distancia para no bajar de ~1,5 px (sin chispas de MSAA).
float seed = UV1.y;
float on = step(seed, LDet.x);
float ang = 6.2831853 * UV1.x;
float hgt = UV0.y;
float dist = length(LC.xyz + P - CP);
float wd = max(3.0, dist * 0.0009);
float Hb = LDet.y * (0.55 + 0.9 * frac(seed * 7.13)) * on;
float sway = 0.12 * sin(6.2831853 * frac(Tt * 0.23 + seed));
float2 ac = float2(cos(ang), sin(ang));
float la = 6.2831853 * frac(seed * 3.17) + 0.35 * sin(ang);       // el mechon se inclina hacia un lado (no abanico)
float2 lean = float2(cos(la), sin(la)) * (0.3 + sway);
float3 off = float3(ac * (UV0.x * wd * (1.0 - hgt) * on) + lean * (Hb * hgt * hgt), Hb * hgt);
float3 W0 = LU.xyz * q.x + LV.xyz * q.y;
return P + off - W0;
