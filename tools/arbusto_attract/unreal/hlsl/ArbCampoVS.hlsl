// ArbCampoVS - one bush of the FIELD (TK-71, 2026-11-24): ArbVS (VAT growth + life + closing) driven by a WAVE over the field.
// Same VAT textures for every distance tier (UV1 = texel of the full sim vertex). Field knobs live in MPC_ArbCampo_SC.
// Inputs: TP/TN VAT textures, Tx = UV1, Rest = local position (cm), Ar = UV0 (ao, rim), IP = instance pivot (world cm),
//         A = GrowA (only .w Manual: <0 = the wave; 0..1 frozen in the entry; 1..2 frozen in the exit),
//         G2 = GrowB (-, Close 0..1, Droop cm, Stagger 0..1) of the v2 growth, B = (WpoAmp, Pivot cm, KeyStep, NK), Cc = (1/W, 1/H),
//         PG = petal grid (NT, NR, Layers, Discs) of the full sim mesh,
//         MPC: Spd (wave m/s), Mode (0 radial from the user, 1 sweep along +X), XDir (exit wave: 1 outwards, -1 back to the user),
//              Jit (s of random delay), Ent / Hld / Ext / Rst (s: entry, open, exit, closed),
//              Den (0..1 share of plants shown), Rad (m), PM (0 = v2 growth, 1 = v3 petals), Brt (v3 birth), Stg (v3 petal stagger).
float tp = View.GameTime;
float h1 = frac(sin(dot(IP.xy * 0.01, float2(12.9898, 78.233))) * 43758.5453);
float h2 = frac(sin(dot(IP.xy * 0.01, float2(39.3468, 11.1352))) * 24634.6345);
float h3 = frac(sin(dot(IP.xy * 0.01, float2(26.6514, 61.7831))) * 51735.2391);
float3 pv = float3(0.0, 0.0, B.y);
float dm = length(IP.xy) * 0.01;
float R = max(Rad, 1.0);
NOut = float4(0.0, 0.0, 1.0, h2);
if (h3 > Den || dm > R) { return pv - Rest; }
// ---- the wave: each plant runs the same timeline, delayed by its distance along the wave
float spd = max(Spd, 0.05);
float sw = step(0.5, Mode);
float Rw = R * (1.0 + sw);
float dw = lerp(dm, clamp(IP.x * 0.01 + R, 0.0, 2.0 * R), sw);
float jm = max(Jit, 0.0);
float jit = jm * h1;
float ent = max(Ent, 0.5); float hld = max(Hld, 0.0); float ext = max(Ext, 0.5); float rst = max(Rst, 0.0);
float tr = Rw / spd;
float cyc = 2.0 * tr + 2.0 * jm + ent + hld + ext + rst;
float T = fmod(tp, cyc);
float de = dw / spd + jit;
float dx = (XDir >= 0.0 ? dw : Rw - dw) / spd + jit;
float tg = saturate((T - de) / ent);
float te = saturate((T - (tr + jm + ent + hld) - dx) / ext);
if (A.w >= 0.0) { tg = saturate(A.w); te = saturate(A.w - 1.0); }
// ---- growth: which key (kp), which rows of the petal (ua/ub, fr), the emergence scale (sc), the droop (dz)
float2 tx = floor(Tx + 0.25);
float2 ua = (tx + 0.5) * Cc.xy;
float2 ub = ua;
float fr = 0.0;
float kp; float sc; float dz;
if (PM < 0.5) {
    // v2 (= ArbVS of Test_Arbustos)
    float u = tg * tg * (6.0 - 8.0 * tg + 3.0 * tg * tg);
    float st = saturate(G2.w);
    float ev = saturate((te - st * (1.0 - Ar.y)) / max(1.0 - st, 0.05));
    ev = ev * ev * ev * (ev * (ev * 6.0 - 15.0) + 10.0);
    float ex = saturate((te - 0.40) / 0.60);
    ex = ex * ex * ex * (ex * (ex * 6.0 - 15.0) + 10.0);
    kp = u * (1.0 - saturate(G2.y) * ev);
    sc = 0.01 + 0.99 * u * (1.0 - ex);
    dz = G2.z * pow(saturate(Ar.y), 1.5) * ev;
} else {
    // v3: every petal (cloth disc) is born on its own, centre/top first, growing from its base (reads row*Lp of the same petal)
    float W = round(1.0 / Cc.x);
    float iv = tx.y * W + tx.x;
    float nt = PG.x; float nr = PG.y;
    float disc = floor((iv + 0.5) / (nr * nt * PG.z));
    float lf = disc / max(PG.w - 1.0, 1.0);
    float ST = clamp(Stg, 0.0, 0.95);
    float a1 = saturate((tg - ST * lf) / (1.0 - ST));
    float sp = a1 * a1 * (6.0 - 8.0 * a1 + 3.0 * a1 * a1);
    float a2 = saturate((te - ST * (1.0 - lf)) / (1.0 - ST));
    float ep = a2 * a2 * a2 * (a2 * (a2 * 6.0 - 15.0) + 10.0);
    kp = sp * (1.0 - ep);
    float Lp = smoothstep(0.0, max(Brt, 0.05), kp);
    float row = floor((iv + 0.5) / nt);
    row = row - nr * floor((row + 0.5) / nr);
    float reff = row * Lp;
    float ra = floor(reff);
    fr = reff - ra;
    float rb = min(ra + 1.0, nr - 1.0);
    float ia = iv + (ra - row) * nt;
    float ib = iv + (rb - row) * nt;
    float ya = floor((ia + 0.5) / W); float yb = floor((ib + 0.5) / W);
    ua = (float2(ia - ya * W, ya) + 0.5) * Cc.xy;
    ub = (float2(ib - yb * W, yb) + 0.5) * Cc.xy;
    sc = (0.25 + 0.75 * smoothstep(0.0, 0.4, tg) * (1.0 - smoothstep(0.75, 1.0, te))) * smoothstep(0.0, 0.05, tg) * (1.0 - smoothstep(0.95, 1.0, te));
    dz = G2.z * pow(saturate(Ar.y), 1.5) * 4.0 * ep * (1.0 - ep);
}
// ---- Catmull-Rom over the keys, for one or two rows
float nk = B.w;
float kf = (nk - 1.0) * kp;
float k1 = min(floor(kf), nk - 2.0);
float f = saturate(kf - k1);
float k0 = max(k1 - 1.0, 0.0);
float k2 = k1 + 1.0;
float k3 = min(k1 + 2.0, nk - 1.0);
float f2 = f * f;
float3 p = float3(0.0, 0.0, 0.0);
float3 n = float3(0.0, 0.0, 0.0);
[loop] for (int j = 0; j < 2; j++) {
    float wj = (j == 0) ? 1.0 - fr : fr;
    float2 t0 = (j == 0) ? ua : ub;
    if (wj > 0.0) {
        float3 P0 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k0 * B.z), 0.0).xyz;
        float3 P1 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k1 * B.z), 0.0).xyz;
        float3 P2 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k2 * B.z), 0.0).xyz;
        float3 P3 = Texture2DSampleLevel(TP, TPSampler, t0 + float2(0.0, k3 * B.z), 0.0).xyz;
        p += wj * 0.5 * (2.0 * P1 + (P2 - P0) * f + (2.0 * P0 - 5.0 * P1 + 4.0 * P2 - P3) * f2 + (3.0 * P1 - P0 - 3.0 * P2 + P3) * f2 * f);
        n += wj * (lerp(Texture2DSampleLevel(TN, TNSampler, t0 + float2(0.0, k1 * B.z), 0.0).xyz,
                        Texture2DSampleLevel(TN, TNSampler, t0 + float2(0.0, k2 * B.z), 0.0).xyz, f) * 2.0 - 1.0);
    }
}
n = normalize(n + float3(1e-5, 0.0, 0.0));
p.z -= dz;
// life: slow travelling sines along the normal, strongest at the rims; fades in at the end of the entry, out in the exit
float w = pow(saturate((Ar.y - 0.35) / 0.65), 1.5);
float life = smoothstep(0.55, 1.0, tg) * (1.0 - smoothstep(0.0, 0.5, te));
float3 Rm = Rest * 0.01;
float s = sin(dot(Rm, float3(4.0, 2.5, 3.0)) - 0.9 * tp + h2 * 6.0) + 0.6 * sin(dot(Rm, float3(-2.5, 3.5, -2.0)) - 0.6 * tp + 1.3);
p += n * (B.x * w * s / 1.6 * life);
p = pv + (p - pv) * sc;
NOut = float4(n, h2);
return p - Rest;
