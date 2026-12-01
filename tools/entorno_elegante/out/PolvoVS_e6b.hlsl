// E6: el polvo del Entorno Elegante. Cada quad de SM_ElegPolvo_SC es una mota (o un velo) que VIVE EN EL MUNDO: la malla es
// la nube, en el espacio del actor (el asiento en el origen, el ojo a 1,2 m). Receta de M_ValleyDust_SC (Breath): miles de
// quads en una malla, una llamada de dibujo, todo el movimiento en el VS, sin Niagara. La caja de cada capa esta FIJA EN EL
// MUNDO (centrada en el asiento, no en la camara): las motas derivan con el viento y se envuelven dentro de su caja, con un
// fundido en el borde.
// Capas (U de UV3 = esquina + 4 x capa):
//   0 motas finisimas 1-3 mm, 1-5,5 m del ojo (caja +-5 m, 4000); brillan por dispersion hacia adelante (contraluz)
//   1 medias translucidas 1-2 cm, 3-25 m; pocas, a la deriva
//   2 grandes y borrosas (bokeh) entre 0,8 y 2 m; 28; nunca a menos de 0,8 m del ojo
//   3 arena de las crestas: velos anclados a un vertice de cresta del terreno (WP = el mismo desplazamiento del terreno,
//     calculado por ElegWPO5 con los atributos copiados del vertice), que se desprenden a favor del viento y se apagan;
//     rafagas cada ~40-70 s los avivan
// Antialias: el tamano en pantalla tiene un piso de ~2,5 px de diametro; por debajo el alfa baja con el area (no titila).
// PDust3.z = pixeles por radian de la pantalla (0 = Quest 3, 1400); en las capturas del editor se pone el del viewport.
// E6b: PDust3 = (WindDir grados, DustTint, px por radian, DustContrast).
// Ciclo del tiempo: Tt = GameTime x (1 - TimeFreeze) + TimeOfs (los mismos del terreno).
float Tt = View.GameTime * (1.0 - PSwell2.y) + PMov.z;
float kc = floor(C3.x + 0.5);
float L = floor(kc / 4.0);
float k = kc - 4.0 * L;
float cx = step(0.5, k) * step(k, 2.5);
float cy = step(1.5, k);
float3 P0 = LP - float3(0.0, (2.0 * cx - 1.0) * 0.2, (2.0 * cy - 1.0) * 0.2);
float sa = C3.y, sb = C4.x, sc = C4.y, sz = C5.x, ph = C5.y;
float2 wd;
sincos(PDust3.x * 0.0174533, wd.y, wd.x);
float wsp = PDust2.y;
float amt = (L < 0.5) ? PDust1.x : ((L < 1.5) ? PDust1.y : ((L < 2.5) ? PDust1.z : PDust1.w));
// caja (semi-ancho en cm), alto, velocidad relativa, cerca/lejos (cm), tamano fisico (cm)
float Hb = (L < 0.5) ? 500.0 : ((L < 1.5) ? 2000.0 : 230.0);
float vrel = (L < 0.5) ? 1.0 : ((L < 1.5) ? 1.3 : 0.25);
float n0 = (L < 0.5) ? 100.0 : ((L < 1.5) ? 250.0 : 80.0);
float n1 = (L < 0.5) ? 140.0 : ((L < 1.5) ? 350.0 : 100.0);
float f0 = (L < 0.5) ? 450.0 : ((L < 1.5) ? 1700.0 : 180.0);
float f1 = (L < 0.5) ? 560.0 : ((L < 1.5) ? 2000.0 : 210.0);
float s0 = (L < 0.5) ? (0.1 + 0.2 * sz) : ((L < 1.5) ? (1.0 + 1.0 * sz) : (1.6 + 1.4 * sz));
float3 P;
float al;
float hw, hh;
float3 rt, up;
float lt = 0.0;
float3 Ls = normalize(LightDir);
float gusts = pow(saturate(0.5 + 0.5 * sin(6.2831853 * Tt / 53.0 * PDust2.w)) * saturate(0.5 + 0.5 * sin(6.2831853 * Tt / 37.0 * PDust2.w + 1.3)), 2.0);
[branch]
if (L < 2.5)
{
    // ---- motas: deriva con el viento + meandro lento, envueltas en su caja fija en el mundo ----
    float2 q = P0.xy + wd * (wsp * vrel * (0.7 + 0.6 * sb)) * Tt;
    float2 mq = float2(sin(6.2831853 * (Tt / (23.0 + 17.0 * sa) + ph)), sin(6.2831853 * (Tt / (31.0 + 13.0 * sb) + sc)));
    q += mq * (6.0 + 0.02 * Hb);
    q = q - 2.0 * Hb * floor((q + Hb) / (2.0 * Hb));
    float zz = P0.z + 8.0 * sin(6.2831853 * (Tt / (19.0 + 11.0 * sc) + sa));
    P = float3(q, zz);
    float edge = min(Hb - abs(q.x), Hb - abs(q.y));
    float3 D = P - CamL;
    float dist = max(length(D), 1.0);
    float3 Dn = D / dist;
    float mu = dot(Dn, Ls);
    float g = 0.72;
    float hg = pow((1.0 - g) * (1.0 - g) / max(1.0 + g * g - 2.0 * g * mu, 1.0e-4), 1.5);
    // E6b: se ven en los 360 grados; el contraluz es un plus (hg recortado a 3)
    float lit = (L < 1.5) ? (0.55 + 0.45 * PDust2.z * min(hg, 3.0)) : (0.6 + 0.4 * PDust2.z * min(hg, 3.0));
    al = amt * lit * smoothstep(n0, n1, dist) * (1.0 - smoothstep(f0, f1, dist)) * saturate(edge / (0.12 * Hb));
    al *= (0.6 + 0.4 * sin(6.2831853 * (Tt / (13.0 + 9.0 * sb) + sc)));
    float sph = s0 * PDust2.x * 0.5;
    float th = sph / dist;
    // radio minimo 1,25 px (PDust3.z = px por radian; 0 -> Quest 3)
    float thmin = ((L < 0.5) ? 1.5 : 2.5) / ((PDust3.z > 1.0) ? PDust3.z : 1400.0);
    // por debajo del piso se apaga con el tamano (raiz: la mota contra el sol sigue leyendose; el area pura la borraba)
    al *= sqrt(saturate(th / thmin));
    hw = max(th, thmin) * dist;
    hh = hw;
    float3 fw = normalize(CamL - P + float3(1.0e-4, 0.0, 0.0));
    rt = normalize(cross(float3(0.0, 0.0, 1.0), fw) + float3(0.0, 1.0e-4, 0.0));
    up = cross(fw, rt);
    lt = saturate(hg * 0.5);
}
else
{
    // ---- velos de cresta: anclados al vertice de cresta (con el mismo desplazamiento que el terreno) ----
    float3 A = P0 + WP;
    float u = frac(Tt / (9.0 + 8.0 * sa) + ph);
    float Lv = clamp(0.04 * length(A.xy), 250.0, 2000.0) * (0.7 + 0.6 * sb);
    float3 w3 = float3(wd, 0.0);
    P = A + w3 * (Lv * (0.15 + 0.6 * u)) + float3(0.0, 0.0, 0.18 * Lv * u + 40.0);
    float3 D = P - CamL;
    float dist = max(length(D), 1.0);
    float3 Dn = D / dist;
    float mu = dot(Dn, Ls);
    float hg = pow(0.0784 / max(1.0784 - 0.56 * mu, 1.0e-4), 1.5);
    al = amt * (0.4 + 0.6 * gusts) * sin(3.1415927 * u) * (0.6 + 0.3 * PDust2.z * min(hg, 3.0));
    al *= smoothstep(2500.0, 3500.0, dist);
    float3 fw = Dn * -1.0;
    float3 wp = w3 - dot(w3, fw) * fw;
    float wl = length(wp);
    rt = (wl > 0.05) ? wp / wl : normalize(cross(float3(0.0, 0.0, 1.0), fw) + float3(0.0, 1.0e-4, 0.0));
    up = normalize(cross(fw, rt));
    hw = 0.5 * Lv * (0.5 + 0.6 * u);
    hh = 0.12 * Lv * (0.5 + 0.8 * u);
    lt = saturate(hg * 0.5);
}
al = min(al, 0.9) * step(0.0005, al);
float2 c = float2(cx, cy) * 2.0 - 1.0;
float3 dst = P + (rt * c.x * hw + up * c.y * hh) * step(0.0005, al);
DustV = float4(c.x, c.y, al, L + 0.49 * lt);
float3 offs = dst - LP;
if (!(dot(offs, offs) < 1.0e10)) { offs = float3(0.0, 0.0, 0.0); }
return offs;
