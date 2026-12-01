// E6: el pixel del polvo -> Emissive (premultiplicado) + Opacity (AlphaComposite). DustV = (esquina x, y, alfa, capa + 0,49 x luz).
// E6: las motas encendidas a contraluz pasan de 1 (brillan sobre el aire claro).
// Motas: un punto suave (1 - r^2)^2; bokeh: mas blando; velo: largo a favor del viento, nace en la cresta (x = -1) y se
// deshace hacia x = +1. Color: de ColSheen (en sombra) a SkyGlow (contra el sol); son las perillas de color del BP.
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
Alpha = a;
// contra el sol la mota brilla por encima del aire (sobre un fondo claro, sin esto no se lee)
return lerp(ColSheen, SkyGlow, lit) * (1.0 + 1.4 * lit) * a;
