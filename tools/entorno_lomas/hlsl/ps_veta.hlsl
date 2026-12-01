// VETEADO (vetas que siguen la forma; relieve horneado en el canal A). C0 VeinBase . C1 VeinLine . C2 SkyMid (brillo rasante)
// FamA = (vetas U, vetas V, deformacion por altura, cantidad de veta) . FamB = (relieve, sombra, brillo rasante, -)
float2 uvV = float2(q.x * FamA.x, q.y * FamA.y + FamA.z * h);
float2 dxV = ddx(uvV), dyV = ddy(uvV);
if (TimeP.y == 3.0) { return lerp(C0, C1, 0.5) + dith; }
float4 t = Texture2DSampleGrad(Tex, TexSampler, uvV, dxV, dyV);
float emb = (t.a - 0.5) * dot(Ls, normalize(LV.xyz)) * FamB.x;
float3 col = lerp(C0, C1, saturate(t.g * FamA.w)) * lerp(FamB.y, 1.0, ndl) * hb * (1.0 + emb);
float r1 = 1.0 - ndv;
float r2 = r1 * r1;
col = lerp(col, C2, saturate(FamB.z * r2 * r2 * ndl));
