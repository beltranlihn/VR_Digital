float pm = floor(PerfMode + 0.5);
if (pm == 1.0 || pm == 3.0) { return float3(0.0, 0.0, 0.0); }
float Tt = View.GameTime * (1.0 - TimeFreeze) + TimeOfs;
float a = 6.2831853 * frac(MorphSpeed * Tt / 47.0 + DzPh.y);
float b = 6.2831853 * frac(MorphSpeed * Tt / 71.0 - 1.7 * DzPh.y + 0.31);
float m = MorphAmt * MvTone.x * (0.65 * sin(a) + 0.35 * sin(b));
return float3(0.0, 0.0, DzPh.x * (ReliefScale * (1.0 + m) - 1.0));
