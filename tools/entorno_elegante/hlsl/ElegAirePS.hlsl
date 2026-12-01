// ElegAirePS (E8) = BreathAirPS + perfil de ESTELA (AirV.w >= 1,5): cabeza nitida, cola gaussiana blanda, borde suave.
float2 c = AirV.xy;
float tr = step(1.5, AirV.w);
float io = saturate(AirV.w - 2.0 * tr);
float m = saturate(1.0 - dot(c, c));
m = m * m;
float t = 0.5 * (c.x + 1.0);
float g = exp(-4.0 * (1.0 - t) * (1.0 - t)) * (1.0 - smoothstep(0.86, 1.0, t)) * saturate((exp(-4.5 * c.y * c.y) - 0.0111) / 0.9889);
float a = saturate(lerp(m, g, tr) * AirV.z);
float3 col = lerp(InColor, OutColor, io);
Alpha = a;
return col * a;
