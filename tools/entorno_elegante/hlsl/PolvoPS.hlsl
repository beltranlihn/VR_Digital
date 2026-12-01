// E6c: el pixel del polvo -> Emissive (premultiplicado) + Opacity (AlphaComposite). DustV = (esquina x, y, alfa, capa + 0,49 x luz).
// Motas y bokeh: puntos de luz suaves (1 - r^2)^2, siempre un poco MAS CLAROS que el aire, nunca pardos ni grises
// (Beltran: "las motas en sombra se ven sucias"). El contraste viene de la luz: DustContrast = cuanto mas claras que el
// aire; DustTint = tinte calido de la luz (ColSheen -> SkyGlow). Contra el sol, algo mas de brillo.
float2 c = DustV.xy;
float Ly = floor(DustV.w + 0.001);
float lit = saturate((DustV.w - Ly) * 2.04);
float r2 = saturate(dot(c, c));
float m = (1.0 - r2) * (1.0 - r2);
if (Ly > 1.5) { m = (1.0 - r2) * (1.0 - 0.6 * r2); m *= m; }
float a = saturate(m * DustV.z);
float k = smoothstep(0.04, 0.5, lit);
float3 base = lerp(ColSheen, SkyGlow, saturate(0.6 * PDust3.y + 0.4 * k));
Alpha = a;
return base * (1.0 + PDust3.w * (0.5 + 0.7 * k)) * a;
