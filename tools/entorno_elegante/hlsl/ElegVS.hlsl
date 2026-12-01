float pm = floor(PerfMode + 0.5);
if (pm == 1.0 || pm == 3.0) { return float4(1.0, 0.0, 0.0, MvTone.y); }
float Tt = View.GameTime * (1.0 - TimeFreeze) + TimeOfs;
// E7: fase de la ondulacion INTEGRADA en el BP (PSwell2.z, PSwell2.w = 1): MorphSpeed cambia en vivo sin saltos
float mph = (PSwell2.w > 0.5) ? PSwell2.z : MorphSpeed * Tt;
float a = 6.2831853 * frac(mph / 47.0 + DzPh.y);
float b = 6.2831853 * frac(mph / 71.0 - 1.7 * DzPh.y + 0.31);
float m = MorphAmt * MvTone.x * (0.65 * sin(a) + 0.35 * sin(b));
float kN = ReliefScale * (1.0 + m);
float r = sqrt(LP.x * LP.x + LP.y * LP.y);
float tv = saturate((r - SwellNear) / max(SwellFull - SwellNear, 1.0));
float Av = SwellSlope * tv * tv * tv * (tv * (6.0 * tv - 15.0) + 10.0);
float iq = 1.0 / max(SwellScale, 0.05);
float c0 = cos(6.2831853 * frac(( 0.93969262 * LP.x + 0.34202014 * LP.y) * iq / 3800.0 + 0.00 - frac(SwellSpeed * Tt / 42.0)));
float c1 = cos(6.2831853 * frac((-0.99619470 * LP.x + 0.08715574 * LP.y) * iq / 6100.0 + 0.37 - frac(SwellSpeed * Tt / 31.0)));
float c2 = cos(6.2831853 * frac((-0.25881905 * LP.x - 0.96592583 * LP.y) * iq / 9700.0 + 0.73 - frac(SwellSpeed * Tt / 53.0)));
float sx = Av * (0.50 * c0 * 0.93969262 - 0.30 * c1 * 0.99619470 - 0.20 * c2 * 0.25881905);
float sy = Av * (0.50 * c0 * 0.34202014 + 0.30 * c1 * 0.08715574 - 0.20 * c2 * 0.96592583);
return float4(kN, sx, sy, MvTone.y);
