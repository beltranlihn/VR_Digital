// ArbPS - the matte "model C" of web/arbusto-lab (light at the scale of the plant), unlit, in the plant's LOCAL frame.
// Inputs: VN = interpolated (normal local, tint) · AR = UV0 (ao, rim) · LP = pixel position local (cm, with WPO)
//         VL = pixel->camera local · LL = light dir local · WP / CP = world pixel / camera (cm) · LW = light dir world
//         F = (Radius m, HalfH m, Pivot m, Haze m) · Sh = (ball, sweep, lamina, sky) · Sh2 = (folds, through, rimCream, -)
//         palette (linear): AmbBot AmbTop Mid Alt Lit Term Rim SkyHor
// Output: emissive (linear). MobileHDR is off: the hardware writes sRGB, like toSrgb() in the lab.
float3 N = normalize(VN.xyz);
float3 V = normalize(VL);
float3 L = normalize(LL);
if (dot(N, V) < 0.0) N = -N;                                   // two-sided
float3 op = LP * 0.01;
float3 E = (op - float3(0.0, 0.0, F.y)) / float3(F.x, F.x, F.y);
float3 gp = op * 120.0;
float gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
float ao = saturate(AR.x) * lerp(0.45, 1.0, smoothstep(0.0, 0.35, op.z - F.z));   // contact with the sand
float rr = AR.y;
float tint = VN.w;
// 1. the plant as a volume (ball + sweep along the light), 2. the lamina (minority vote), 3. the sky
float3 Nb = normalize(E + float3(0.0, 0.0, 0.15));
float kBall = dot(Nb, L);
float kSweep = clamp(dot(E, L), -1.0, 1.0);
float kLam = dot(N, L);
float k = Sh.x * kBall + Sh.y * kSweep + Sh.z * kLam + Sh.w * Nb.z;
float t = smoothstep(-0.8, 0.8, k);
float3 sh = lerp(AmbBot, AmbTop, smoothstep(-0.5, 0.8, E.z));
float3 mid = lerp(Mid, Alt, tint * 0.35);
float3 c = lerp(sh, mid, smoothstep(0.0, 0.55, t));
c = lerp(c, Lit, smoothstep(0.45, 1.0, t));
c *= lerp(float3(1.0, 1.0, 1.0), Term, (1.0 - ao) * Sh2.x);
float edge = smoothstep(0.7, 1.0, rr);
float toward = pow(saturate(dot(-V, L) * 0.5 + 0.5), 2.0);
float through = saturate(0.2 - kLam) * (0.12 + 0.88 * edge) * toward * smoothstep(-0.85, 0.05, kSweep);
c = lerp(c, Rim, through * Sh2.y);
c = lerp(c, Lit, edge * t * Sh2.z);
float3 q = gp;
float gr = sin(q.x + 1.7 * sin(q.y * 0.83)) * sin(q.y * 1.31 + 1.3 * sin(q.z * 0.71)) * sin(q.z * 1.13 + 1.1 * sin(q.x * 0.97));
c *= 1.0 + 0.012 * gr * gfade;
// haze toward the horizon colour, warmer toward the sun
float3 dv = WP - CP;
float d = length(dv) * 0.01;
float3 hz = lerp(SkyHor, Lit, pow(saturate(dot(normalize(dv), LW)), 5.0) * 0.55);
c = lerp(c, hz, 1.0 - exp(-d / max(F.w, 1.0)));
return c / (1.0 + 0.04 * c);
