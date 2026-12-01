// E6: el pixel del polvo -> Emissive (premultiplicado) + Opacity (AlphaComposite). DustV = (esquina x, y, alfa, capa + 0,49 x luz).
// Motas: un punto suave (1 - r^2)^2; bokeh: mas blando; velo: largo a favor del viento, nace en la cresta (x = -1) y se
// deshace hacia x = +1.
// E6b: CONTRASTE. Polvo claro sobre aire claro no se lee. Contra el sol la mota brilla por encima del cielo (satura un poco);
// de espaldas es polvo en sombra: mas oscuro y mas calido que el aire. DustContrast (PDust3.w) separa los dos extremos;
// DustTint (PDust3.y) calienta el polvo en sombra. Colores de la paleta: ColSheen (sombra) y SkyGlow (sol).
float2 c = DustV.xy;
float Ly = floor(DustV.w + 0.001);
float lit = saturate((DustV.w - Ly) * 2.04);
float r2 = saturate(dot(c, c));
float m = (1.0 - r2) * (1.0 - r2);
if (Ly > 1.5 && Ly < 2.5) { m = (1.0 - r2) * (1.0 - 0.6 * r2); m *= m; }
if (Ly > 2.5)
{
    float xx = 0.5 * (c.x + 1.0);
    float yy = 1.0 - c.y * c.y;
    m = yy * yy * saturate(xx * 5.0) * (1.0 - xx) * (1.0 - xx);
}
float a = saturate(m * DustV.z);
float k = smoothstep(0.04, 0.5, lit);
float3 cLit = lerp(ColSheen, SkyGlow, lit) * (1.0 + (1.0 + 2.0 * PDust3.w) * k);
float3 cSh = ColSheen * lerp(float3(1.0, 1.0, 1.0), float3(1.0, 0.8, 0.6), PDust3.y) * (1.0 - 0.75 * PDust3.w);
Alpha = a;
return lerp(cSh, cLit, k) * a;
