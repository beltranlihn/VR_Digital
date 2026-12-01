float Tt = View.GameTime * (1.0 - TimeFreeze) + TimeOfs;
float rr = max(sqrt(LP.x * LP.x + LP.y * LP.y), 1.0);
float cz = LP.x / rr, sz = LP.y / rr;
float Str = STR.x;
float tp = Tt * PoseBlendSpeed;
float cz2 = cz * cz - sz * sz, sz2 = 2.0 * cz * sz;
// pesos por azimut y tiempo (todo un sector con los mismos pesos: los anillos nunca se cruzan) y su derivada en azimut
float3 bA = 6.2831853 * frac(tp / float3(337.0, 421.0, 529.0));
float3 bB = -6.2831853 * frac(tp / float3(251.0, 383.0, 467.0));
float3 cbA = cos(bA), sbA = sin(bA), cbB = cos(bB), sbB = sin(bB);
float3 spat = 0.30 * (cz * cbA + sz * sbA) + 0.18 * (cz2 * cbB + sz2 * sbB);
float3 dsp = 0.30 * (-sz * cbA + cz * sbA) + 0.36 * (-sz2 * cbB + cz2 * sbB);
float3 ph = 6.2831853 * frac(tp / float3(113.0, 157.0, 203.0) + spat + float3(0.0, 0.37, 0.71));
float3 qw = 1.35 + cos(ph);
float3 ew = qw * qw;
float3 dew = -2.0 * qw * sin(ph) * 6.2831853 * dsp;
float Ew = ew.x + ew.y + ew.z;
float3 w = ew / Ew;
float3 dw = (dew - w * (dew.x + dew.y + dew.z)) / Ew;
if (PoseMix > -0.5)
{
  float pmx = floor(PoseMix + 0.5);
  w = float3(pmx < 0.5 ? 1.0 : 0.0, abs(pmx - 1.0) < 0.5 ? 1.0 : 0.0, pmx > 1.5 ? 1.0 : 0.0);
  dw = float3(0.0, 0.0, 0.0);
}
// viaje de las crestas: onda de 4 por vuelta que camina a lo largo de cada cresta (fase por capa)
float c2 = cz * cz - sz * sz, s2 = 2.0 * cz * sz;
float c4 = c2 * c2 - s2 * s2, s4 = 2.0 * s2 * c2;
float al = 6.2831853 * frac(TravelSpeed * Tt / 53.0) + 1.3 * Str;
float ca = cos(al), sa = sin(al);
float tw = s4 * ca - c4 * sa;          // sin(4 th - al)
float tc = c4 * ca + s4 * sa;          // cos(4 th - al)
float tv = saturate((rr - 700.0) / 600.0);
float tA = clamp(TravelAmt, 0.0, 0.25) * tv * tv * (3.0 - 2.0 * tv);   // E5b: la onda llega a la primera linea (13 m); quieto hasta 7 m
