// BreathBlobMeshPS (OPT2: Newton por el rayo de vista antes de sombrear) - el sombreado de M_BreathBlob_SC (Custom_0) TAL CUAL, sobre la posicion del pixel de la malla.
// Entradas: RayOrigin (camara en espacio del SDF), PixPos (pixel en espacio del SDF), ParA/ParB/ParC, Edge (EdgeAA), Flow.
// Devuelve float4(nrm, alfa de borde para la variante A2C); el resto del grafo (dot L, lerp colores, Brightness) igual.
float3 np = PixPos;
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
// OPT2 (costuras): el fragmento de la malla puede quedar unos mm DENTRO del cuerpo (cuerda de triangulo, borde de celda).
// Se lleva al punto que veria el raymarch: Newton sobre el campo GLOBAL a lo largo del rayo de vista, Seam pasos (2).
{
  float3 vd = normalize(np - RayOrigin);
  float IsoS = Rad * 0.02;
  int ns = (int)clamp(Seam + 0.5, 0.0, 4.0);
  for (int it = 0; it < ns; it++)
  {
    float res = 100000.0; float3 g = float3(0.0, 0.0, 0.0);
    for (int q = 0; q < 6; q++)
    {
      float3 v = np - B[q].xyz; float ln = length(v) + 1e-6;
      float ds = ln - B[q].w;
      float h = saturate(0.5 + 0.5 * (res - ds) / Smth);
      res = lerp(res, ds, h) - Smth * h * (1.0 - h);
      g = lerp(g, v / ln, h);
    }
    float gv = dot(g, vd);
    gv = (abs(gv) < 0.2) ? ((gv < 0.0) ? -0.2 : 0.2) : gv;
    np += vd * clamp(-(res - IsoS) / gv, -1.0, 1.0);
  }
}
float Mot = ParC.z;
float GPh = ParC.w;
float o = Rad * 0.06;
float dc = 100000.0; float dx = 100000.0; float dy = 100000.0; float dz = 100000.0;
for (int j = 0; j < 6; j++)
{
  float a0 = length(np - B[j].xyz) - B[j].w;
  float h0 = saturate(0.5 + 0.5*(dc - a0)/Smth);
  dc = lerp(dc, a0, h0) - Smth*h0*(1.0-h0);
  float a1 = length(np + float3(o,0,0) - B[j].xyz) - B[j].w;
  float h1 = saturate(0.5 + 0.5*(dx - a1)/Smth);
  dx = lerp(dx, a1, h1) - Smth*h1*(1.0-h1);
  float a2 = length(np + float3(0,o,0) - B[j].xyz) - B[j].w;
  float h2 = saturate(0.5 + 0.5*(dy - a2)/Smth);
  dy = lerp(dy, a2, h2) - Smth*h2*(1.0-h2);
  float a3 = length(np + float3(0,0,o) - B[j].xyz) - B[j].w;
  float h3 = saturate(0.5 + 0.5*(dz - a3)/Smth);
  dz = lerp(dz, a3, h3) - Smth*h3*(1.0-h3);
}
float3 nrm = normalize(float3(dx - dc, dy - dc, dz - dc) + 0.00001);
float3 vv = normalize(RayOrigin - np);
float cg = abs(dot(nrm, vv));
float ea = saturate(cg / max(fwidth(cg), 0.0001) / max(Edge, 0.01));
float gc = cos(GPh); float gs = sin(GPh);
nrm = float3(nrm.x, gc*nrm.y - gs*nrm.z, gs*nrm.y + gc*nrm.z);
float sw = 0.7 * sin(GPh * 0.375);
float zc = cos(sw); float zs = sin(sw);
nrm = float3(zc*nrm.x - zs*nrm.y, zs*nrm.x + zc*nrm.y, nrm.z);
float3 q = np * max(Flow.y, 0.001);
float3 fl = float3(sin(q.y * 1.3 + GPh * 0.875 + 1.7 * sin(q.z * 0.8 - GPh * 0.5)), sin(q.z * 1.1 - GPh * 0.625 + 1.7 * sin(q.x * 1.2 + GPh * 0.75)), sin(q.x * 0.9 + GPh * 1.125 + 1.7 * sin(q.y * 1.0 - GPh * 0.375)));
nrm = normalize(nrm + (Flow.x + Mot) * fl);
return float4(nrm, ea);
