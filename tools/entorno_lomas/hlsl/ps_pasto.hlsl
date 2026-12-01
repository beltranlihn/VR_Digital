// PASTO / TERCIOPELO (hebra + mechones + borde de pelusa). C0..C2 = Root/Tip/Rim del pasto A . C3..C5 = del pasto B
// FamA = (hebra U, hebra V, peinado por altura, escala de mechones) . FamB = (sombra entre hebras, borde, borde de frente, 0 = A / 1 = B)
float2 uvF = q * FamA.xy + float2(0.0, FamA.z * h);
float2 uvC = q * FamA.w;
float2 dxF = ddx(uvF), dyF = ddy(uvF), dxC = ddx(uvC), dyC = ddy(uvC);
float3 Root = lerp(C0, C3, FamB.w);
float3 Tip = lerp(C1, C4, FamB.w);
float3 Rim = lerp(C2, C5, FamB.w);
if (TimeP.y == 3.0) { return lerp(Root, Tip, 0.6) + dith; }
float fib = Texture2DSampleGrad(Tex, TexSampler, uvF, dxF, dyF).r;
float clump = Texture2DSampleGrad(Tex, TexSampler, uvC, dxC, dyC).b;
float tip = saturate(0.7 * fib + 0.55 * clump - 0.25 + 0.3 * (h - 0.5) + LDet.y * 2.0);
float3 alb = lerp(Root, Tip, tip);
float3 col = alb * lerp(float3(0.62, 0.66, 0.76), float3(1.0, 1.0, 1.0), ndl) * hb;
col *= 1.0 - FamB.x * (1.0 - fib) * ndv;
float r1 = 1.0 - ndv;
float r2 = r1 * r1;
float back = saturate(0.5 - 0.5 * dot(V, Ls));
col = lerp(col, Rim, saturate(FamB.y * r2 * r2 * lerp(FamB.z, 1.0, back) * (0.4 + 0.6 * fib)));
