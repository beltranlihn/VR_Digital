// DIAGNOSTICO (no es el look): VS barato, cada vertice en la esfera de su gota, sin trazado ni Newton ni celda.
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
return (B[idx].xyz + d * B[idx].w) / st - LP;
