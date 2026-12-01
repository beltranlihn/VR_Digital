// ArbVS - growth (VAT, 32 keys) + life (WPO) + closing of one bush. Port of web/arbusto-lab/main.js (vs of BUSH).
// Inputs: TP/TN (Texture objects: positions cm RGBA32F, normals RGBA8), Tx = UV1 (texel of key 0 as integers), Rest = local position (cm),
//         Ar = UV0 (ao, rim), OP = object position (world, for a per-plant phase),
//         A  = GrowA (EntryDur s, Hold s, ExitDur s, Manual)   Manual < 0 = the loop; 0..1 = frozen in the entry; 1..2 = frozen in the exit
//         G2 = GrowB (Rest s, Close 0..1, Droop cm, Stagger 0..1)
//         B = (WpoAmp cm, Pivot cm, KeyStep, NK), Cc = (1/W, 1/H, -, -).
// Return: local offset (cm) -> TransformVector local->world -> WPO.  Extra output NOut = (normal local, tint) -> interpolator.
// 2026-11-24 (Beltran: entry "changes speed too abruptly", exit "very fast, not organic"):
//   - the keys are now spaced evenly along the motion (export_web.py, KEYING=arc) and read with Catmull-Rom: the speed is continuous;
//   - entry: one smooth speed curve (soft start, peak at 1/3, long soft landing) instead of an ease-out that starts at full speed;
//   - exit: its own duration; the rims close first and the inside follows, the rims droop, and the plant settles into the sand.
float tp = View.GameTime;
float h1 = frac(sin(dot(OP.xy * 0.01, float2(12.9898, 78.233))) * 43758.5453);
float h2 = frac(sin(dot(OP.xy * 0.01, float2(39.3468, 11.1352))) * 24634.6345);
float gd = max(A.x, 0.5);
float hd = max(A.y, 0.0);
float xd = max(A.z, 0.5);
float cyc = gd + hd + xd + max(G2.x, 0.0);
float tc = fmod(tp + h1 * cyc, cyc);
float tg = saturate(tc / gd);                         // entry progress (linear time)
float te = saturate((tc - gd - hd) / xd);             // exit progress (linear time)
if (A.w >= 0.0) { tg = saturate(A.w); te = saturate(A.w - 1.0); }
// entry: speed ~ t(1-t)^2  ->  u = 6t^2 - 8t^3 + 3t^4 (zero speed at both ends, no corner anywhere)
float u = tg * tg * (6.0 - 8.0 * tg + 3.0 * tg * tg);
float em = u;                                         // emergence from the sand shares the same curve (one smooth speed bump)
// exit, per vertex: the rims (Ar.y = 1) start first, the inside follows (Stagger = how late the centre starts)
float st = saturate(G2.w);
float ev = saturate((te - st * (1.0 - Ar.y)) / max(1.0 - st, 0.05));
ev = ev * ev * ev * (ev * (ev * 6.0 - 15.0) + 10.0);
float ex = saturate((te - 0.40) / 0.60);
ex = ex * ex * ex * (ex * (ex * 6.0 - 15.0) + 10.0); // the whole plant settles into the sand in the second part of the exit
float kp = u * (1.0 - saturate(G2.y) * ev);           // refolds back along its own growth
// Catmull-Rom over the keys (continuous speed between keys)
float nk = B.w;
float kf = (nk - 1.0) * kp;
float k1 = min(floor(kf), nk - 2.0);
float f = saturate(kf - k1);
float k0 = max(k1 - 1.0, 0.0);
float k2 = k1 + 1.0;
float k3 = min(k1 + 2.0, nk - 1.0);
float2 t0 = (floor(Tx + 0.25) + 0.5) * Cc.xy;
float3 P0 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k0 * B.z), 0.0).xyz;
float3 P1 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k1 * B.z), 0.0).xyz;
float3 P2 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k2 * B.z), 0.0).xyz;
float3 P3 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k3 * B.z), 0.0).xyz;
float f2 = f * f;
float3 p = 0.5 * (2.0 * P1 + (P2 - P0) * f + (2.0 * P0 - 5.0 * P1 + 4.0 * P2 - P3) * f2 + (3.0 * P1 - P0 - 3.0 * P2 + P3) * f2 * f);
float3 n = lerp(Texture2DSampleLevel(TN, TNSampler, t0 + float2(0.0, k1 * B.z), 0.0).xyz,
                Texture2DSampleLevel(TN, TNSampler, t0 + float2(0.0, k2 * B.z), 0.0).xyz, f) * 2.0 - 1.0;
n = normalize(n + float3(1e-5, 0.0, 0.0));
// wilting: the rims droop (cm, before the emergence scale, so it scales with the plant)
float w = pow(saturate((Ar.y - 0.35) / 0.65), 1.5);
p.z -= G2.z * pow(saturate(Ar.y), 1.5) * ev;
// life: slow travelling sines along the normal, strongest at the rims; fades in at the end of the entry, out in the exit
float life = smoothstep(0.55, 1.0, tg) * (1.0 - smoothstep(0.0, 0.5, te));
float3 R = Rest * 0.01;
float s = sin(dot(R, float3(4.0, 2.5, 3.0)) - 0.9 * tp + h2 * 6.0) + 0.6 * sin(dot(R, float3(-2.5, 3.5, -2.0)) - 0.6 * tp + 1.3);
p += n * (B.x * w * s / 1.6 * life);
// emergence and settling: from / into its BASE on the sand (pivot = where the plant meets the ground)
float3 pv = float3(0.0, 0.0, B.y);
p = pv + (p - pv) * (0.01 + 0.99 * em * (1.0 - ex));
NOut = float4(n, h2);
return p - Rest;
