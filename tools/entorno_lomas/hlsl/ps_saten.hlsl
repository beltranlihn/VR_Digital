// SATEN (brillo anisotropo tipo Kajiya-Kay, dos lobulos de tope plano). C0 SatinShadow . C1 SatinBase . C2 SatinHi
// FamA = (UV fina a traves del cepillado, UV larga a lo largo, grano de color, grano del brillo) . FamB = (ancho lobulo 1, fuerza 1, ancho lobulo 2, fuerza 2)
float2 uvS = float2(q.y * FamA.x, q.x * FamA.y);   // estrias largas a lo largo del cepillado (AxU = q.x)
float2 dxS = ddx(uvS), dyS = ddy(uvS);
if (TimeP.y == 3.0) { return lerp(C0, C1, 0.6) + dith; }
float streak = Texture2DSampleGrad(Tex, TexSampler, uvS, dxS, dyS).r - 0.5;
float3 Bd = normalize(LU.xyz);
// tangente del brillo = la direccion de la pendiente (la tela "cae" por la duna): varia con la forma, asi el brillo es una BANDA
// a lo largo de la arista y no toda la loma (con la tangente del cepillado, T.H ~ 0 en casi toda la superficie)
float3 Ts = float3(0.0, 0.0, Ms) - n * (n.z * Ms) + 0.02 * Bd;
float3 T = normalize(Ts - n * dot(Ts, n));
float3 Hh = normalize(Ls + V);
float th = dot(T, Hh);
float sinTH = sqrt(saturate(1.0 - th * th));
float x1 = (1.0 - sinTH) / max(FamB.x, 1e-3);
float x2 = (1.0 - sinTH) / max(FamB.z, 1e-3);
float lobe = FamB.y * exp(-x1 * x1) + FamB.w * exp(-x2 * x2);
float3 col = lerp(C0, C1, ndl) * hb * (1.0 + FamA.z * streak);
col = lerp(col, C2, saturate(lobe * (0.35 + 0.65 * ndl) * (1.0 + FamA.w * streak)));
