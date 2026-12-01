// BreathBlobMeshVS (OPT2: la malla PASA el borde de su celda Ov unidades y solapa con la vecina; OPT: 10 pasos de trazado, 6 de biseccion) - WPO de M_BreathBlobMesh_SC (fuente: tools/metaball_opt/hlsl, = MB_ProjectVertex de mb_mesh.py)
// Entradas: LP (posicion local del vertice, radio 50), UV (UV1: x = indice de gota), Stretch (ProxyStretch),
// ParA/ParB/ParC (los mismos del raymarch), CamL (camara en espacio del SDF), EdgeG (EdgeGrow, EdgePixAngle).
// Devuelve el desplazamiento LOCAL (se pasa a mundo con un Transform vector).
float st = max(Stretch, 0.0001);
float3 d = normalize(LP);
int idx = (int)clamp(UV.x + 0.5, 0.0, 5.0);
float T = ParA.x;
float Attract = ParA.y;
float Rad = max(ParA.z, 0.5);
float Smth = max(ParA.w, 0.01);
float CurlAmt = ParB.x;
float CurlSpd = ParB.y;
float Spread = ParB.w;
float SizeVar = clamp(ParC.x, 0.0, 0.95);
int N = (int)clamp(ParC.y + 0.5, 1.0, 6.0);
float3 C[6];
C[0] = float3( 0.348,  0.000,  0.938);
C[1] = float3( 0.863,  0.314, -0.058);
C[2] = float3(-0.841, -0.149,  0.416);
C[3] = float3(-0.716, -0.414, -0.563);
C[4] = float3( 0.056, -0.636,  0.605);
C[5] = float3( 0.337, -0.734, -0.266);
float SF[6];
SF[0] = 0.90; SF[1] = -0.60; SF[2] = 0.35; SF[3] = -0.90; SF[4] = 0.60; SF[5] = -0.25;
float4 B[6];
for (int jb = 0; jb < 6; jb++)
{
  float fb = (float)jb;
  float3 curl = float3(sin(T*CurlSpd + fb*1.7), cos(T*CurlSpd*0.83 + fb*2.3), sin(T*CurlSpd*1.31 + fb*0.9));
  float3 Pc = C[jb]*Spread*(1.0 - Attract) + curl*CurlAmt;
  float Rc = max(Rad * (1.0 + SizeVar * SF[jb]), 0.5);
  B[jb] = (jb < N) ? float4(Pc, Rc) : float4(100000.0, 0.0, 0.0, 0.5);
}
float k = Smth;
if (idx >= N) return -LP;
float3 c = B[idx].xyz;
float Rj = B[idx].w;
float tol = 0.01 * Rj;
float Iso = Rad * 0.02 + EdgeG.x * EdgeG.y * length(CamL - c);
float s = 0.0;
for (int i = 0; i < 10; i++)
{
  float3 p = c + d * s;
  float res = 100000.0;
  for (int q = 0; q < 6; q++)
  {
    float ds = length(p - B[q].xyz) - B[q].w;
    float h = saturate(0.5 + 0.5 * (res - ds) / k);
    res = lerp(res, ds, h) - k * h * (1.0 - h);
  }
  float fv = res - Iso;
  if (fv > -tol) break;
  s += -fv;
}
for (int n = 0; n < 2; n++)
{
  float3 p = c + d * s;
  float res = 100000.0;
  float3 g = float3(0.0, 0.0, 0.0);
  for (int q = 0; q < 6; q++)
  {
    float3 v = p - B[q].xyz;
    float ln = length(v) + 1e-6;
    float ds = ln - B[q].w;
    float h = saturate(0.5 + 0.5 * (res - ds) / k);
    res = lerp(res, ds, h) - k * h * (1.0 - h);
    g = lerp(g, v / ln, h);
  }
  float stp = -(res - Iso) / max(dot(g, d), 0.1);
  s = max(s + clamp(stp, -4.0 * tol, 4.0 * tol), 0.0);
}
float3 pe = c + d * s;
float gap = length(pe - c) - Rj;
float mo = 100000.0;
for (int q = 0; q < 6; q++) { if (q != idx) mo = min(mo, length(pe - B[q].xyz) - B[q].w); }
if (gap - mo > Ov)
{
  float lo = 0.0;
  float hi = s;
  for (int b = 0; b < 6; b++)
  {
    float m = 0.5 * (lo + hi);
    float3 pm = c + d * m;
    float gj = length(pm - c) - Rj;
    float mm = 100000.0;
    for (int q = 0; q < 6; q++) { if (q != idx) mm = min(mm, length(pm - B[q].xyz) - B[q].w); }
    if (gj - mm > Ov) hi = m; else lo = m;
  }
  s = lo;
}
return (c + d * s) / st - LP;
