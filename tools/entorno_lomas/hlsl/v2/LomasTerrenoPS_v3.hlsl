// LomasTerrenoPS v3 (2026-11-21, pedido de Beltran tras V2): desierto de lomas MATE, sin laguna. Una sola superficie: el valle de Breath,
// el llano ondulado y los 10 heroes (FLand en los VS). Unlit, espacio local = mundo (terreno en el origen, sin rotar).
// VI1 = (dh/dx, dh/dy, h, hf) . FamW = pesos (duna, terciopelo A, terciopelo B, veta) por vertice -> bandas suaves . LPi . CamL . Dist
// MI: SlopeDark, CrestLight, Sheen, SheenW, SheenBack, DitherAmt, TerrP = (RipLen cm, RipAmt, RipFar cm, -), FamDir (xy)
// MPC por entrada: TimeP (x desfase, y DbgCut) . LandP (FamK, FamR, FamLen, -) . FogP . AtmP . SunDir . SkyP y los colores
// MPC directo (MaterialCollection0.Vectors): 8-10 Satin*, 17-18 Vein*, 62 LumpG (llano, ruido de transicion, banda, -),
// 63 LumpF (-, brillo de la duna, paso de las vetas cm, borde del terciopelo)
float3 p3 = frac(float3(Parameters.SvPosition.xyx) * 0.1031);
p3 += dot(p3, p3.yzx + 33.33);
float dith = DitherAmt * (frac((p3.x + p3.y) * p3.z) - 0.5) / 255.0;
if (TimeP.y == 2.0) { return SandLit + dith; }
float Tt = View.GameTime + TimeP.x;
float3 V = normalize(CamL);
float3 dv = -V;
float fog = 0.0;
[branch] if (Dist > FogP.x && TimeP.y != 5.0)
{
  float Hf = max(FogP.w, 1.0);
  float z1 = max(VI1.z, 0.0);
  float z0 = max(VI1.z + V.z * Dist, 0.0);
  float e0 = exp(-z0 / Hf);
  float dz = z1 - z0;
  float Fh = e0;
  if (abs(dz) > 1.0) { Fh = Hf * (e0 - exp(-z1 / Hf)) / dz; }
  float bank = 1.0 + AtmP.y * sin(LPi.x * 0.00021 + 0.13 * Tt) * sin(LPi.y * 0.00017 - 0.09 * Tt);
  fog = FogP.z * (1.0 - exp(-(Dist - FogP.x) * (1.0 / max(FogP.y, 1.0) + bank * Fh / max(FogP.y * AtmP.x, 1.0))));
}
float3 sky = SkyHorizon;
[branch] if (fog > 0.0)
{
  float3 d = normalize(float3(dv.xy, abs(dv.z)));
  float2 sh = SunDir.xy * rsqrt(max(dot(SunDir.xy, SunDir.xy), 1e-8));
  FSky S;
  sky = S.Col(d, SkyZenith, SkyMid, SkyHorizon, SunGlow, sh, SkyP.x, SkyP.y, SkyP.z, 0.0, SkyHorizon, 0.0);
}
float3 Ng = normalize(float3(-VI1.x, -VI1.y, 1.0));
float3 N = Ng;
float2 rd = float2(0.8, 0.6);
[branch] if (Dist < TerrP.z)
{
  float ph = dot(LPi.xy, rd) / max(TerrP.x, 1.0) + 1.6 * sin(dot(LPi.xy, float2(-0.6, 0.8)) / (7.0 * max(TerrP.x, 1.0)));
  N.xy += TerrP.y * (1.0 - Dist / TerrP.z) * (cos(6.2831853 * ph) + 0.3 * cos(12.566371 * ph)) * rd;
  N = normalize(N);
}
float k = saturate((dot(N, SunDir.xyz) + SunDir.w) / (1.0 + SunDir.w)) * saturate(1.0 - SlopeDark * (1.0 - N.z));
float r = sqrt(max(dot(LPi.xy, LPi.xy), 1.0));
float fam = saturate(0.5 + LandP.x * dot(LPi.xy / r, FamDir.xy) + LandP.y * sin(r / max(LandP.z, 1.0)));
float hf = saturate(VI1.w);
float t = hf * hf * (3.0 - 2.0 * hf);
float3 cS = lerp(SandShadow, lerp(GrassARoot, GrassBRoot, fam), t);
float3 cL = lerp(SandLit, lerp(GrassATip, GrassBTip, fam), t);
float3 col = lerp(cS, cL, k);
col = lerp(col, cL, CrestLight * hf * hf);
// zonas del llano (~100 m): tonos de la paleta repartidos sin lineas; en las colinas manda la familia
float zn = 0.5 + 0.5 * sin(LPi.x * 0.00031 + 1.7 * sin(LPi.y * 0.00023 + 0.6)) * sin(LPi.y * 0.00037 - 1.1 + 1.2 * sin(LPi.x * 0.00019));
float3 zc = lerp(lerp(GrassATip, GrassBTip, fam), SunGlow, 0.25) * lerp(0.72, 1.0, k);
col = lerp(col, zc, 0.38 * zn * zn * (1.0 - t));
float ndv = saturate(dot(Ng, V));
float xs = ndv / max(SheenW, 0.05);
float x2 = xs * xs;
float fwd = saturate(0.5 + 0.5 * dot(dv, SunDir.xyz));
col = lerp(col, lerp(GrassARim, GrassBRim, fam), saturate(Sheen * exp(-x2 * x2) * lerp(SheenBack, 1.0, fwd) * (1.0 - fog)));
// familias de los heroes: pesos por vertice (bandas) + ruido solo dentro de la banda -> nunca una linea
float4 F = saturate(FamW);
[branch] if (F.x + F.y + F.z + F.w > 0.003 && TimeP.y != 3.0)
{
  float4 LG = MaterialCollection0.Vectors[62];
  float4 LF = MaterialCollection0.Vectors[63];
  float mA = sin(LPi.x * 0.0023 + 2.0 * sin(LPi.y * 0.0017)) * sin(LPi.y * 0.0031 + 1.3 * sin(LPi.x * 0.0013));
  F = saturate(F + LG.y * mA * 4.0 * F * (1.0 - F));
  F = F * F * (3.0 - 2.0 * F);
  float kf = saturate((dot(Ng, SunDir.xyz) + SunDir.w) / (1.0 + SunDir.w)) * saturate(1.0 - SlopeDark * (1.0 - Ng.z));
  float rr1 = 1.0 - ndv;
  float rr2 = rr1 * rr1;
  float rr4 = rr2 * rr2;
  float m0 = 0.5 + 0.5 * sin(LPi.x / 140.0 + 2.1 * sin(LPi.y / 230.0)) * sin(LPi.y / 180.0 + 1.7 * sin(LPi.x / 270.0));
  float mv = lerp(0.5, m0, saturate(1.0 - Dist / 9000.0));
  float rimK = saturate(LF.w * rr4 * lerp(0.35, 1.0, fwd));
  [branch] if (F.x > 0.003)
  {
    // duna mate (colores Satin): brillo ancho y tenue, nada de espejo
    float3 Hh = normalize(SunDir.xyz + V);
    float3 Tg = normalize(float3(1e-4, 0.0, 1.0) - Ng * Ng.z);
    float th = dot(Tg, Hh);
    float sTH = sqrt(saturate(1.0 - th * th));
    float xb = (1.0 - sTH) / 0.2;
    float3 cd = lerp(MaterialCollection0.Vectors[8].rgb, MaterialCollection0.Vectors[9].rgb, kf);
    cd = lerp(cd, MaterialCollection0.Vectors[10].rgb, saturate(0.35 * LF.y * exp(-xb * xb) * (0.35 + 0.65 * kf) + 0.5 * rimK));
    col = lerp(col, cd, F.x);
  }
  [branch] if (F.y + F.z > 0.003)
  {
    // terciopelo: pelusa en el borde (mas a contraluz) + moteado suave de matas
    float tip = saturate(0.12 + 0.88 * kf * lerp(0.7, 1.0, mv) + 0.25 * (mv - 0.5));
    float3 cA = lerp(lerp(GrassARoot, GrassATip, tip), GrassARim, rimK);
    float3 cB = lerp(lerp(GrassBRoot, GrassBTip, tip), GrassBRim, rimK);
    col = lerp(col, cA, F.y);
    col = lerp(col, cB, F.z);
  }
  [branch] if (F.w > 0.003)
  {
    // veta: curvas de nivel del propio relieve (respiran con el morphing), antialiasadas; lejos se apagan
    float phv = VI1.z / max(LF.z, 10.0) + 0.35 * mA;
    float fw = max(fwidth(phv), 1e-4);
    float sv = abs(frac(phv) - 0.5);
    float ln = (1.0 - smoothstep(0.07 - fw, 0.07 + fw, sv)) * saturate(0.035 / fw);
    float3 vb = MaterialCollection0.Vectors[17].rgb;
    float3 vl = MaterialCollection0.Vectors[18].rgb;
    float3 cv = lerp(vb, vl, saturate(0.1 + 0.9 * kf));
    cv = lerp(cv, lerp(vl, SkyHorizon, 0.3), 0.75 * ln);
    cv = lerp(cv, vl, rimK);
    col = lerp(col, cv, F.w);
  }
}
// cimas: un poco del resplandor del sol (aire alto), suave
col = lerp(col, SunGlow, 0.12 * smoothstep(800.0, 5000.0, VI1.z) * k);
return lerp(col, sky, fog) + dith;
