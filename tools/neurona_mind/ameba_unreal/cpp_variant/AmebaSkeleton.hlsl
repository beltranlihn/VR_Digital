// AmebaSkeleton.hlsl — M_AmebaSkeleton_SC: the amoeba's SKELETON, written each frame into a small Render Target.
// Port line by line of skeleton() in web/neurona-lab/neuron.js (the approved lab; itself from tools/neurona_mind/nr_neuron3.py).
// The BP draws this material into RT_AmebaSkeleton_SC every Tick (Draw Material to Render Target) after writing the two
// scalars. Every texel recomputes only what it needs (the body + at most one arm): ~1.3k texels, a few microseconds.
//
// RENDER TARGET: 89 x 15, RTF_RGBA32f, no mips, Clamp, Nearest. Only RGB is used. Every value is written + 64 (OFS):
// the RT never holds a negative number (whatever the canvas does with negative emissive); AmebaWPO subtracts it.
// LAYOUT (texel x = column, y = row; values in skeleton units, 1 unit = 14 cm at the lab scale 0.14):
//   rows 0..6, x = primitive j (0..88): 0 a.xyz · 1 b.xyz · 2 (ra, rb, k) · 3 (group, kgroup, type 0 sphere / 1 segment)
//                                       4 bounds centre · 5 (bounds R, own ra, own rb) · 6 own a.xyz (ownership shaft start)
//   rows 7..9, x = piece q (0..18):     7 (kind 0 ico / 1 tube, group, arm) · 8 (reach, Rc, 0) · 9 centre
//   rows 10..14, x = arm i (0..6):      10..13 the 4 Bezier control points · 14 the ring reference b1
//   other texels: 0 (+OFS).
// Primitive order: 0..4 body droplets; then per arm i (j = 5 + 12 i + s): s 0..7 segments, 8 neck, 9 tip, 10..11 satellites.
// Piece order: 0..4 body icos; then per arm i: 5 + 2 i tube, 6 + 2 i tip ico. Groups: body j -> j; arm tube 5 + 2 i, tip 6 + 2 i.
//
// MATERIAL: Unlit, Opaque (or Domain = Surface, used only by Draw Material to Render Target). Emissive = this Custom.
// INPUTS: UV float2 = TexCoord[0] (the canvas quad: 0,0 top-left) · Activity float (smoothed 0..1, the BP spring)
//         ShapeClock float (seconds, integrated in the BP: ShapeClock += dt * Tempo; Tempo 1.7; starts at 40)
//         RowFlip float (0; 1 only if the RT comes out upside down: the amoeba then looks scrambled - see LEEME)
// OUTPUT: Float3.

struct SkF
{
  float3 tumble(float3 v, float T)
  {
    // slow tumble of the whole amoeba: rotation by 0.07 * T around an axis that drifts on the sphere
    float3 k = normalize(float3(sin(T * 0.031 + 0.4), cos(T * 0.023 + 1.1), sin(T * 0.027 + 2.3) + 0.3));
    float an = 0.07 * T;
    float c = cos(an);
    float s = sin(an);
    float kv = dot(k, v);
    float3 kx = cross(k, v);
    return v * c + kx * s + k * (kv * (1.0 - c));
  }
  float3 perp(float3 d, float3 v)
  {
    float3 w = v - d * dot(v, d);
    float l = length(w);
    return (l > 1e-9) ? w / l : float3(0.0, 0.0, 0.0);
  }
  float3 warp(float3 p, float amt, float nkf, float tn, float namp)
  {
    float x = p.x * nkf;
    float y = p.y * nkf;
    float z = p.z * nkf;
    float3 c = float3(1.3 * cos(1.3 * y + tn * 0.171) - cos(z + tn * 0.137 + 0.7),
                      1.3 * cos(1.3 * z + tn * 0.193 + 1.3) - cos(x + tn * 0.151),
                      1.3 * cos(1.3 * x + tn * 0.127 + 3.3) - cos(y + tn * 0.163 + 5.2));
    return c * (namp * amt / 1.8);
  }
};

static const float3 ARMD[7] = { float3(0.1408900, 0.6262651, 0.7667738), float3(-0.9392245, 0.3066016, 0.1544436), float3(0.6234913, 0.7128432, -0.3211124), float3(-0.1052248, -0.5164243, 0.8498433), float3(-0.4747809, 0.0170002, -0.8799398), float3(0.9241256, -0.3807044, -0.0324977), float3(-0.2068436, -0.9499536, -0.2341023) };
static const float3 BDIR[5] = { float3(-0.8195533, -0.0744564, -0.5681448), float3(0.3078163, -0.8233359, -0.4768304), float3(-0.6306331, 0.3131319, 0.7101058), float3(0.8289470, -0.4069333, -0.3837344), float3(0.5774506, 0.7043224, 0.4128931) };
static const float PH[42] = { 0.7158737, 1.8385093, 5.9888422, 4.3621819, 3.9842512, 3.2628022, 2.0123751, 0.9058684, 5.5814049, 2.0819466, 2.2476331, 5.6951812, 5.1255543, 0.8531777, 1.3251052, 1.8039002, 0.0421407, 1.6562552, 5.9010806, 4.2965055, 0.1238520, 0.7660021, 1.4823208, 0.0605575, 4.2321979, 1.5068787, 4.9846814, 5.5834365, 1.3743870, 3.2428977, 3.8653949, 1.9724173, 2.0836318, 0.6450149, 2.0503297, 5.0326391, 0.3148459, 0.8959411, 2.2096242, 2.5266772, 6.2278381, 3.2580134 };
static const float GAINS[7] = { 1.5, 0.65, 1.15, 0.5, 1.3, 0.8, 0.95 };

// ---- the shape's parameters (PAR in neuron.js; Seed 5, 5 body droplets, 7 arms, 8 segments)
const float Core = 0.60; const float CoreHi = 0.08;
const float BodySpread = 0.40; const float BodyCurl = 0.36; const float BodyR = 0.60; const float BodyK = 0.48;
const float BodySpeed = 0.42; const float Attract = 0.35; const float AttractSpeed = 0.18;
const float Len = 0.7; const float LenHi = 2.5; const float LenBreath = 0.40; const float LenSpeed = 0.21;
const float Drift = 0.55; const float DriftSpeed = 0.11;
const float Base = 0.17; const float BaseHi = 0.38; const float Neck = 0.055; const float NeckHi = 0.03; const float Taper = 1.6;
const float Bulb = 0.17; const float BulbHi = 0.30; const float BulbBreath = 0.20;
const float TipFlare = 0.80; const float TipK = 0.55;
const float KArm = 0.20; const float KArmHi = 0.45; const float KBulb = 0.12;
const float Warp = 0.28; const float WarpHi = 0.40; const float WarpFreq = 0.55; const float WarpSpeed = 2.2;
const float Stretch = 1.5;
const float OFS = 64.0;
const float PI = 3.14159265;

SkF F;
int ix = clamp((int)floor(UV.x * 89.0), 0, 88);
int iy = clamp((int)floor(UV.y * 15.0), 0, 14);
if (RowFlip > 0.5) { iy = 14 - iy; }      // insurance: if the canvas UV runs bottom-up, RowFlip = 1 (see LEEME)
float a = saturate(Activity);
float T = ShapeClock;
float Rc = Core + CoreHi * a;
float namp = Rc * (Warp + WarpHi * a);
float nkf = WarpFreq / Rc;
float tn = T * WarpSpeed;

// ---- which texel is this
int kindT = 0;            // 0 nothing, 1 primitive, 2 piece, 3 arm curve
int idx = 0;
if (iy <= 6) { kindT = 1; idx = ix; }
else if (iy <= 9) { if (ix < 19) { kindT = 2; idx = ix; } }
else { if (ix < 7) { kindT = 3; idx = ix; } }
int arm = -1;
if (kindT == 1 && idx >= 5) { arm = (idx - 5) / 12; }
if (kindT == 2 && idx >= 5) { arm = (idx - 5) / 2; }
if (kindT == 3) { arm = idx; }

// ---- body: droplets orbiting like Breath's metaball (every texel needs it: roots, ownership, bounds)
float att = Attract * (0.5 + 0.5 * sin(T * AttractSpeed)) * (1.0 - 0.5 * a);
float3 bodyC[5];
float bodyR[5];
float3 bc0 = float3(0.0, 0.0, 0.0);
for (int j = 0; j < 5; j++)
{
  float fj = (float)j;
  float3 cc = float3(sin(T * BodySpeed + fj * 1.7), cos(T * BodySpeed * 0.83 + fj * 2.3), sin(T * BodySpeed * 1.31 + fj * 0.9));
  bodyC[j] = F.tumble(BDIR[j], T) * (Rc * BodySpread * (1.0 + 0.5 * a) * (1.0 - att)) + cc * (Rc * BodyCurl * (0.7 + 0.5 * a));
  bodyR[j] = Rc * BodyR * (1.0 + 0.25 * sin(T * 0.3 + PH[j * 6])) * (0.9 + 0.2 * a);
  bc0 = bc0 + bodyC[j];
}
bc0 = bc0 * 0.2;

// ---- kmax (the biggest smoothness of all primitives: it pads every piece's reach). The tips dominate; computed exactly.
float kmax = max(BodyK + 0.15 * a, max(KArm + KArmHi * a, KBulb * Rc));
for (int i2 = 0; i2 < 7; i2++)
{
  float g2 = 1.0 + (GAINS[i2] - 1.0) * (0.4 + 0.6 * a);
  float Rb2 = Rc * (Bulb + BulbHi * a * pow(g2, 1.2)) * (1.0 + BulbBreath * sin(T * 0.37 + PH[i2 * 6 + 5]));
  kmax = max(kmax, TipFlare * Rb2);
}
// (segments 1..7 use 0.12 * their radius: always far below these)

// ---- the arm this texel needs (one smooth curve, migrating around the body; a metaball tip at the end)
float3 cps[4];
float3 pts[9];
float rad[9];
float3 b1 = float3(0.0, 0.0, 0.0);
float rB = 0.0;
float Rb = 0.0;
float gapT = 0.0;
float3 bcen = float3(0.0, 0.0, 0.0);
float3 tdir = float3(1.0, 0.0, 0.0);
float rneck = 0.0;
float3 satC[2];
float satR[2];
for (int z0 = 0; z0 < 4; z0++) { cps[z0] = float3(0.0, 0.0, 0.0); }
for (int z1 = 0; z1 < 9; z1++) { pts[z1] = float3(0.0, 0.0, 0.0); rad[z1] = 0.0; }
satC[0] = float3(0.0, 0.0, 0.0); satC[1] = float3(0.0, 0.0, 0.0); satR[0] = 0.0; satR[1] = 0.0;
if (arm >= 0)
{
  int i = arm;
  float g = 1.0 + (GAINS[i] - 1.0) * (0.4 + 0.6 * a);
  float ph0 = PH[i * 6]; float ph1 = PH[i * 6 + 1]; float ph2 = PH[i * 6 + 2];
  float ph3 = PH[i * 6 + 3]; float ph4 = PH[i * 6 + 4]; float ph5 = PH[i * 6 + 5];
  float3 D0 = ARMD[i];
  float3 e1 = F.perp(D0, float3(ph0 - 3.0, ph1 - 3.0, ph2 - 3.0));
  float3 e2 = cross(D0, e1);
  float wa = Drift * sin(T * DriftSpeed + ph0) + 0.5 * Drift * sin(T * DriftSpeed * 2.3 + ph1);
  float wb = Drift * sin(T * DriftSpeed * 1.3 + ph2) + 0.5 * Drift * sin(T * DriftSpeed * 1.9 + ph3);
  float3 d = F.tumble(normalize(D0 + e1 * wa + e2 * wb), T);
  float breathe = 1.0 + LenBreath * sin(T * LenSpeed * (0.8 + 0.4 * (float)i / 7.0) + ph3);
  float L = Rc * (Len + LenHi * a * g) * breathe;
  float ws = 0.0;
  float3 root = float3(0.0, 0.0, 0.0);
  for (int j2 = 0; j2 < 5; j2++)
  {
    float e = exp(dot(bodyC[j2] - bc0, d) / (0.25 * Rc));
    ws += e;
    root = root + bodyC[j2] * e;
  }
  root = root * (1.0 / ws);
  root = root * 0.6 + bc0 * 0.4;
  b1 = F.perp(d, float3(sin(ph4), cos(ph5), 0.6));
  float bend = L * (0.15 + 0.25 * a) * sin(T * 0.23 + ph4);
  float Ltot = Rc * 0.45 + L;
  for (int c = 0; c < 4; c++)
  {
    float u = (float)c / 3.0;
    float3 p = root + d * (Rc * 0.45 + L * u) + b1 * (bend * sin(PI * u));
    cps[c] = p + F.warp(p, 0.25 + 1.1 * u, nkf, tn, namp);
  }
  for (int k = 0; k <= 8; k++)
  {
    float u = (float)k / 8.0;
    float v = 1.0 - u;
    pts[k] = cps[0] * (v * v * v) + cps[1] * (3.0 * v * v * u) + cps[2] * (3.0 * v * u * u) + cps[3] * (u * u * u);
  }
  float arc = 0.0;
  for (int k2 = 0; k2 < 8; k2++) { arc += length(pts[k2 + 1] - pts[k2]); }
  float thin = min(1.0, Stretch * Ltot / max(arc, 1e-6));
  rB = Rc * (Base + BaseHi * a) * (0.6 + 0.4 * g);
  float rN = Rc * (Neck + NeckHi * a) * (0.75 + 0.3 * g) * thin;
  for (int k3 = 0; k3 <= 8; k3++) { rad[k3] = rN + (rB - rN) * pow(max(1.0 - (float)k3 / 8.0, 0.0), Taper); }
  // tip: drifts on its own; the neck stretches and thins (never snaps); 2 satellites make it a metaball
  Rb = Rc * (Bulb + BulbHi * a * pow(g, 1.2)) * (1.0 + BulbBreath * sin(T * 0.37 + ph5));
  tdir = normalize(pts[8] - pts[7]);
  float3 wob = float3(sin(T * 0.31 + ph0), sin(T * 0.27 + ph2), sin(T * 0.35 + ph4));
  gapT = Rb * (0.45 + 0.55 * (0.5 + 0.5 * sin(T * 0.19 + ph3)));
  bcen = pts[8] + tdir * gapT + wob * (Rb * 0.35);
  float nl = length(bcen - pts[8]) / max(Rb, 1e-6);
  rneck = rad[8] * max(pow(min(1.0, 1.0 / max(nl, 1e-6)), 0.5), 0.55);
  for (int q = 0; q < 2; q++)
  {
    float fq = (float)q;
    float3 wq = float3(sin(T * 0.55 + PH[i * 6 + q] + 1.3 * fq), cos(T * 0.47 + PH[i * 6 + q + 2]), sin(T * 0.61 + PH[i * 6 + q + 4] - 0.7 * fq));
    float3 dq = normalize(normalize(wq) + tdir * 0.6);
    float off = Rb * (0.52 + 0.20 * sin(T * 0.43 + PH[i * 6 + q + 1]));
    satC[q] = bcen + dq * off;
    satR[q] = Rb * (0.58 - 0.14 * fq) * (1.0 + 0.15 * sin(T * 0.71 + PH[i * 6 + q + 3]));
  }
}

float3 outv = float3(0.0, 0.0, 0.0);
if (kindT == 1)
{
  // ---- one primitive: (type, a, b, ra, rb, k, group, kgroup) + bounds + ownership
  float type = 0.0;
  float3 A = float3(0.0, 0.0, 0.0);
  float3 B = float3(0.0, 0.0, 0.0);
  float ra = 0.0; float rb = 0.0; float kk = 0.0; float grp = 0.0; float kgrp = 0.0;
  if (idx < 5)
  {
    A = bodyC[idx]; ra = bodyR[idx]; kk = BodyK + 0.15 * a; grp = (float)idx; kgrp = kk;
  }
  else
  {
    int s = (idx - 5) - arm * 12;
    float ga = 5.0 + 2.0 * (float)arm;
    if (s < 8)
    {
      type = 1.0; A = pts[s]; B = pts[s + 1]; ra = rad[s]; rb = rad[s + 1];
      kk = (s == 0) ? (KArm + KArmHi * a) : 0.12 * min(rad[s], rad[s + 1]);
      grp = ga; kgrp = KArm + KArmHi * a;
    }
    else
    {
      grp = ga + 1.0; kgrp = KBulb * Rc;
      if (s == 8) { type = 1.0; A = pts[8]; B = bcen; ra = rneck; rb = rneck * 1.3; kk = KBulb * Rc; }
      else if (s == 9) { A = bcen; ra = Rb; kk = TipFlare * Rb; }
      else { A = satC[s - 10]; ra = satR[s - 10]; kk = TipK * Rb; }
    }
  }
  float3 C = A;
  float R = ra;
  if (type > 0.5) { C = (A + B) * 0.5; R = 0.5 * length(B - A) + max(ra, rb); }
  // ownership: a segment counts as a thin shaft (its smaller radius) and, if it starts inside the body, from where it leaves
  float3 oA = A; float ora = ra; float orb = rb;
  if (type > 0.5 && idx >= 5)
  {
    float r = min(ra, rb); ora = r; orb = r;
    float dA = 1e9; float dB = 1e9;
    for (int j3 = 0; j3 < 5; j3++) { dA = min(dA, length(A - bodyC[j3]) - bodyR[j3]); dB = min(dB, length(B - bodyC[j3]) - bodyR[j3]); }
    if (dA < 0.0 && dB > 0.0)
    {
      float lo = 0.0; float hi = 1.0;
      for (int it = 0; it < 22; it++)
      {
        float m = 0.5 * (lo + hi);
        float3 pm = A + (B - A) * m;
        float dm = 1e9;
        for (int j4 = 0; j4 < 5; j4++) { dm = min(dm, length(pm - bodyC[j4]) - bodyR[j4]); }
        if (dm < 0.0) { lo = m; } else { hi = m; }
      }
      oA = A + (B - A) * hi;
    }
  }
  if (iy == 0) outv = A;
  else if (iy == 1) outv = B;
  else if (iy == 2) outv = float3(ra, rb, kk);
  else if (iy == 3) outv = float3(grp, kgrp, type);
  else if (iy == 4) outv = C;
  else if (iy == 5) outv = float3(R, ora, orb);
  else outv = oA;
}
else if (kindT == 2)
{
  // ---- one piece: (kind, group, arm) (reach, Rc) centre
  float kind = 0.0; float grp = 0.0; float armf = -1.0; float reach = 0.0;
  float3 C = float3(0.0, 0.0, 0.0);
  if (idx < 5) { grp = (float)idx; reach = bodyR[idx] * 1.6 * 1.3; C = bodyC[idx]; }
  else if (((idx - 5) & 1) == 0) { kind = 1.0; grp = 5.0 + 2.0 * (float)arm; armf = (float)arm; reach = rB * 1.3 * 1.3; }
  else { grp = 6.0 + 2.0 * (float)arm; reach = (Rb + gapT) * 1.3; C = bcen; }
  reach += kmax;
  if (iy == 7) outv = float3(kind, grp, armf);
  else if (iy == 8) outv = float3(reach, Rc, 0.0);
  else outv = C;
}
else if (kindT == 3)
{
  // ---- one arm curve: the 4 Bezier control points + the ring reference
  int r = iy - 10;
  if (r == 0) outv = cps[0];
  else if (r == 1) outv = cps[1];
  else if (r == 2) outv = cps[2];
  else if (r == 3) outv = cps[3];
  else outv = b1;
}
return outv + float3(OFS, OFS, OFS);
