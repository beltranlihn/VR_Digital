float pm = floor(PerfMode + 0.5);
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (pm >= 2.0) { return ColLit * Exposure + dith; }
float3 N = normalize(float3(Nw.xy * VI0.x - Nw.z * VI0.yz, Nw.z));
float2 guv = LPS.xy / max(GrainTile, 1.0);
float g = GrainAmt * saturate(1.0 - Dist / max(GrainFar, 1.0)) * (Texture2DSample(GT, GTSampler, guv).r - 0.5);
g += GrainMidAmt * (Texture2DSample(GT, GTSampler, guv * GrainMidRatio + 0.37).g - 0.5);
float sxx = LPS.z * StrataN;
float fw = max(abs(ddx(sxx)) + abs(ddy(sxx)), 1e-5);
float emb = 0.0;
[branch]
if (StrataAmt * LPS.w > 0.002)
{
  float px = (frac(sxx) - 0.5) / fw;
  emb = StrataAmt * LPS.w * saturate(0.2 / fw - 1.0) * clamp(px, -1.0, 1.0) * saturate(2.5 - abs(px));
}
// E5e: ondas de viento en la arena. Periodo fijo en el mundo: a los pies anchas, a lo lejos se juntan (la clave de escala).
// El BP empuja el viento ya dividido por el periodo (RipW = dir / (RippleScale cm), ciclos por cm). La direccion se dobla
// con un campo de baja frecuencia. Fase en el plano del terreno: suben por las laderas, estiradas.
// Antialias analitico: con el periodo < ~3,5 px en pantalla se apagan (fwidth). Solo cerca: se apagan hacia RippleFar y
// en las lineas de cresta.
float rip = 0.0;
[branch]
if (RippleAmt > 0.0005)
{
  float2 RipW = float2(RipWx, RipWy);
  float u = dot(LPS.xy, RipW);
  float bs, bc;
  sincos(dot(LPS.xy, float2(-RipW.y, RipW.x)) * 0.05 + u * 0.014, bs, bc);
  u += 3.0 * bs;
  float msk = saturate(1.0 - Dist / RippleFar);
  rip = RippleAmt * saturate(1.8 - 6.5 * fwidth(u)) * (0.7 + 0.3 * bc) * msk * msk * saturate(1.0 - 3.0 * abs(VC.a * 2.0 - 1.0)) * sin(6.2831853 * u);
}
float d = saturate((dot(N, LightDir) + Wrap) / (1.0 + Wrap));
d = lerp(d, d * d * (3.0 - 2.0 * d), TermSoft);
float amb = lerp(1.0, VC.g, OccAmt) * lerp(1.0, VC.b, TuckAmt);
float k = d * lerp(1.0, VC.r, ShadowAmt) + ToneAmt * VI0.w + emb;
k = saturate(k + g * (0.4 + 0.6 * k) + rip);
float3 col = lerp(lerp(ColShadow, ColMid, k), lerp(ColMid, ColLit, k), k);
col = lerp(col, ColDeep, saturate(DeepAmt * (1.0 - amb) * (1.0 - 0.6 * k)));
// E5e: sombra de contacto alrededor del asiento: radial (mitad a 2 m), borde muy blando, apenas mas oscura y calida
col *= 1.0 - ContactAmt * exp2(-dot(LPS.xy, LPS.xy) * 2.5e-5) * float3(0.75, 0.9, 1.15);
float ln = VC.a * 2.0 - 1.0;
// E4: linea antialiasada. VC.a sube de 0,5 a 1 en una fila de la malla; si esa fila mide menos de ~1,5 px la linea se
// desvanece en vez de titilar (ancho en px ~ 0,5 / fwidth)
float lw = 0.5 / max(fwidth(VC.a), 1e-4);
float laa = saturate((lw - 0.8) / 1.6);
col = lerp(col, ColRim, saturate(RimAmt * ln * laa));
col = lerp(col, ColDeep, saturate(-CreaseAmt * ln * laa));
float3 V = normalize(CamV);
float xs = saturate(dot(N, V)) / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 - 0.5 * dot(V, LightDir));
col = lerp(col, ColSheen, saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * VC.g));
// E4: perspectiva TONAL por capa (no niebla): la capa i (LPS.z = indice de capa horneado) se aclara y pierde contraste
// a medida que se aleja; escalonada porque cada capa lleva su indice
// E5e: LayerSep separa el tono entre capas: el indice de capa se escalona (cada capa, un plano de tono; el cambio, en el
// fondo del valle, que la cresta de adelante tapa)
float fz = frac(LPS.z);
float dl = saturate((LPS.z + LayerSep * (saturate(fz * 3.0 - 1.0) - fz) - DepthStart) / max(DepthEnd - DepthStart, 0.1));
dl = dl * dl * (3.0 - 2.0 * dl) * DepthAmt;
float3 far = lerp(ColLit, SkyHorizon, DepthLift);
col = lerp(col, lerp(far, col, 0.35), dl);
[branch]
if (AerialAmt > 0.001)
{
  col = lerp(col, SkyHorizon, AerialAmt * (1.0 - exp(-Dist / max(AerialDist, 1.0))));
}
return col * Exposure + dith;
