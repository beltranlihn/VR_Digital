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
// E5e: ondas de viento en la arena. Periodo fijo en el mundo (RippleScale m): a los pies anchas, a lo lejos se juntan (la
// clave de escala). Direccion WindDir doblada por un campo de baja frecuencia; fase en el plano del terreno (suben por las
// laderas estiradas). Antialias analitico: con el periodo < ~3,5 px se apagan; la asimetria (armonicos) solo con > ~7 px.
// Solo cerca: se apagan hacia RippleFar, y en siluetas (N.V rasante) y lineas de cresta.
float3 V = normalize(CamV);
float rip = 0.0;
[branch]
if (RippleAmt > 0.0005)
{
  float2 wd;
  sincos(WindDir * 0.0174533, wd.y, wd.x);
  float2 q = LPS.xy * 0.01;
  float sd = dot(q, wd);
  float bs, bc;
  sincos(dot(q, float2(-wd.y, wd.x)) * 0.06 + sd * 0.017, bs, bc);
  float u = (sd + 2.4 * bs) / RippleScale;
  float fu = fwidth(u);
  float msk = saturate(1.0 - Dist / RippleFar);
  msk *= msk * saturate(4.0 * dot(N, V) - 4.0 * abs(VC.a * 2.0 - 1.0));
  rip = RippleAmt * saturate(1.8 - 6.5 * fu) * (0.7 + 0.3 * bc) * msk * sin(6.2831853 * u);
}
float d = saturate((dot(N, LightDir) + Wrap) / (1.0 + Wrap));
d = lerp(d, d * d * (3.0 - 2.0 * d), TermSoft);
float amb = lerp(1.0, VC.g, OccAmt) * lerp(1.0, VC.b, TuckAmt);
float k = d * lerp(1.0, VC.r, ShadowAmt) + ToneAmt * VI0.w + emb;
k = saturate(k + g * (0.4 + 0.6 * k) + rip);
float3 col = lerp(lerp(ColShadow, ColMid, k), lerp(ColMid, ColLit, k), k);
col = lerp(col, ColDeep, saturate(DeepAmt * (1.0 - amb) * (1.0 - 0.6 * k)));
// E5e: sombra de contacto alrededor del asiento: radial, borde muy blando, apenas mas oscura y calida
col *= 1.0 - ContactAmt * exp2(-dot(LPS.xy, LPS.xy) / (ContactR * ContactR)) * float3(0.75, 0.9, 1.15);
float ln = VC.a * 2.0 - 1.0;
// E4: linea antialiasada. VC.a sube de 0,5 a 1 en una fila de la malla; si esa fila mide menos de ~1,5 px la linea se
// desvanece en vez de titilar (ancho en px ~ 0,5 / fwidth)
float lw = 0.5 / max(fwidth(VC.a), 1e-4);
float laa = saturate((lw - 0.8) / 1.6);
col = lerp(col, ColRim, saturate(RimAmt * ln * laa));
col = lerp(col, ColDeep, saturate(-CreaseAmt * ln * laa));
float xs = saturate(dot(N, V)) / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 - 0.5 * dot(V, LightDir));
col = lerp(col, ColSheen, saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * VC.g));
// E4: perspectiva TONAL por capa (no niebla): la capa i (LPS.z = indice de capa horneado) se aclara y pierde contraste
// a medida que se aleja; escalonada porque cada capa lleva su indice
// E5e: LayerSep separa el tono entre capas: el indice se escalona (cada capa un plano de tono; el cambio, en el fondo del
// valle) y la curva arranca mas recta (las capas cercanas tambien se separan)
float fz = frac(LPS.z);
float dl = saturate((LPS.z + LayerSep * (saturate((fz - 0.5) * 3.0 + 0.5) - fz) - DepthStart) / max(DepthEnd - DepthStart, 0.1));
dl = (dl + (1.0 - LayerSep) * (dl * dl * (3.0 - 2.0 * dl) - dl)) * DepthAmt;
float3 far = lerp(ColLit, SkyHorizon, DepthLift);
col = lerp(col, lerp(far, col, 0.35), dl);
[branch]
if (AerialAmt > 0.001)
{
  col = lerp(col, SkyHorizon, AerialAmt * (1.0 - exp(-Dist / max(AerialDist, 1.0))));
}
return col * Exposure + dith;
