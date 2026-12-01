// AmebaWPO.hlsl — M_Ameba_SC, WORLD POSITION OFFSET (Custom node, Output Float3). The amoeba's whole per-vertex job.
// Port line by line of surface() / vs() in web/neurona-lab/shaders.js (the approved lab). Same method as Breath's metaball
// mesh (MB_ProjectVertex): every vertex starts inside its piece and slides out to the skin of the field.
//   1. origin + ray: an ico piece starts at its droplet centre along the vertex direction; a tube piece starts on its arm's
//      Bezier at u, perpendicular to it (ring framed against the arm's own reference b1).
//   2. PREFILTER: keep only the primitives whose bounds (+ smoothness + ownership slack) touch the ray (~5-15 of 89).
//   3. PROJECT: trace from inside (s += -F), 2 bounded Newton steps, then clamp to the border of the piece's ownership cell by
//      bisection (pieces meet without z-fighting). SEAM FIX: a clamped vertex near the skin is pushed back onto it.
//   4. NORMAL = gradient of the field, SMOOTHED with 4 samples in the tangent plane (erases the rings at the arm joints).
// The field is a GROUP-WISE smooth-min: each arm joins itself with tiny smoothness, then the whole arm joins the rest.
//
// FRAME: skeleton units; the amoeba's centre is the actor (Object Position), 1 unit = ScaleCm (14 cm = the lab's 0.14 m).
// The actor sits at the amoeba's place: (230, 0, -12) cm from the head. Rotation 0, scale 1. Bounds Scale ~ 4 (see LEEME).
//
// INPUTS (name = exactly this):
//   Tex      Texture Object   RT_AmebaSkeleton_SC (89 x 15 RGBA32f, written by M_AmebaSkeleton_SC this frame)
//   WP       float3           Absolute World Position, "Excluding Material Shader Offsets" (cm)
//   Origin   float3           Object Position (WS) = the amoeba's centre (cm)
//   UV0      float2           TexCoord[0]   (attr.x, attr.y)
//   UV1      float2           TexCoord[1]   (attr.z, piece)
//   UV2      float2           TexCoord[2]   (0, flip sentinel 0.25)
//   ScaleCm  float            14
// ADDITIONAL OUTPUT:  NA float3 = the shading normal -> VertexInterpolator -> AmebaPS input NA
// RETURN: the offset in cm.
// Knobs of the projection, fixed (the lab defaults): nTrace 10, nBis 10, tol 0.004, delta 0.08, oslack 0.3, thickD 0.9 Rc,
// seam reach 0.06, normal blur radius 0.10.

struct AmF
{
  int sel[48];
  int ns;
  float3 ld(Texture2D T, int x, int y)
  {
    float4 v = T.Load(int3(x, y, 0));
    return float3(v.x, v.y, v.z) - float3(64.0, 64.0, 64.0);
  }
  // distance to one primitive (rows 0..3 of column j) + its gradient direction
  float4 primDist(Texture2D T, int j, float3 p, bool own)
  {
    float3 A = own ? ld(T, j, 6) : ld(T, j, 0);
    float3 Bv = ld(T, j, 1);
    float3 rr = ld(T, j, 2);
    float3 gt = ld(T, j, 3);
    float ra = rr.x;
    float rb = rr.y;
    if (own) { float3 o5 = ld(T, j, 5); ra = o5.y; rb = o5.z; }
    if (gt.z < 0.5)
    {
      float3 v = p - A;
      float l = length(v) + 1e-9;
      return float4(l - ra, v.x / l, v.y / l, v.z / l);
    }
    float3 ba = Bv - A;
    float3 pa = p - A;
    float h = clamp(dot(pa, ba) / (dot(ba, ba) + 1e-12), 0.0, 1.0);
    float3 q = pa - ba * h;
    float l = length(q) + 1e-9;
    return float4(l - (ra + (rb - ra) * h), q.x / l, q.y / l, q.z / l);
  }
  float4 smin(float4 r, float4 d, float k)
  {
    float h = clamp(0.5 + 0.5 * (r.x - d.x) / k, 0.0, 1.0);
    float3 gr = float3(r.y, r.z, r.w) + (float3(d.y, d.z, d.w) - float3(r.y, r.z, r.w)) * h;
    return float4(r.x + (d.x - r.x) * h - k * h * (1.0 - h), gr.x, gr.y, gr.z);
  }
  // group-wise smooth-min over the selected list -> (F, grad)
  float4 field(Texture2D T, float3 p)
  {
    C_FIELD++; C_PRIM += ns;
    float4 res = float4(1e5, 0.0, 0.0, 0.0);
    float4 gd = float4(1e5, 0.0, 0.0, 0.0);
    float cg = -1.0;
    float kg = 1.0;
    for (int t = 0; t < ns; t++)
    {
      int j = sel[t];
      float3 gt = ld(T, j, 3);
      float4 d = primDist(T, j, p, false);
      if (gt.x != cg)
      {
        if (cg >= 0.0) { res = smin(res, gd, kg); }
        cg = gt.x; kg = gt.y; gd = d;
      }
      else
      {
        gd = smin(gd, d, ld(T, j, 2).z);
      }
    }
    if (cg >= 0.0) { res = smin(res, gd, kg); }
    return res;
  }
  // ownership: d(own group) - min d(other groups), with the thin-shaft primitives
  float gapf(Texture2D T, float3 p, float g)
  {
    C_GAP++; C_PRIM += ns;
    float dg = 1e9;
    float dO = 1e9;
    for (int t = 0; t < ns; t++)
    {
      int j = sel[t];
      float d = primDist(T, j, p, true).x;
      if (ld(T, j, 3).x == g) { dg = min(dg, d); } else { dO = min(dO, d); }
    }
    return dg - dO;
  }
  float3 bez(float3 c0, float3 c1, float3 c2, float3 c3, float t)
  {
    float v = 1.0 - t;
    return c0 * (v * v * v) + c1 * (3.0 * v * v * t) + c2 * (3.0 * v * t * t) + c3 * (t * t * t);
  }
  float3 bezD(float3 c0, float3 c1, float3 c2, float3 c3, float t)
  {
    float v = 1.0 - t;
    return (c1 - c0) * (3.0 * v * v) + (c2 - c1) * (6.0 * v * t) + (c3 - c2) * (3.0 * t * t);
  }
  float3 gnorm(float4 f)
  {
    return normalize(float3(f.y, f.z, f.w) + float3(1e-9, 0.0, 0.0));
  }
};

AmF F;
F.ns = 0;
// UV flip sentinel: UV2.y is written as 0.25; if the importer flipped V (V' = 1 - V) it reads 0.75: undo it on every V
float flipV = step(0.5, UV2.y);
float4 attr = float4(UV0.x, lerp(UV0.y, 1.0 - UV0.y, flipV), UV1.x, lerp(UV1.y, 1.0 - UV1.y, flipV));
int pi = (int)floor(attr.w + 0.5);
float3 pk = F.ld(Tex, pi, 7);                   // (kind, group, arm)
float3 p8 = F.ld(Tex, pi, 8);                   // (reach, Rc, 0)
float3 pc = F.ld(Tex, pi, 9);                   // centre
float g = pk.y;
float3 o;
float3 dir;
if (pk.x < 0.5)
{
  o = pc;
  dir = normalize(float3(attr.x, attr.y, attr.z));
}
else
{
  int ai = (int)floor(pk.z + 0.5);
  float3 c0 = F.ld(Tex, ai, 10); float3 c1 = F.ld(Tex, ai, 11); float3 c2 = F.ld(Tex, ai, 12); float3 c3 = F.ld(Tex, ai, 13);
  float3 rf = F.ld(Tex, ai, 14);
  o = F.bez(c0, c1, c2, c3, attr.x);
  float3 Tg = normalize(F.bezD(c0, c1, c2, c3, attr.x) + float3(1e-6, 0.0, 0.0));
  float3 nn = normalize(cross(Tg, rf));
  float3 bb = cross(Tg, nn);
  dir = nn * attr.y + bb * attr.z;
}
float thickD = 0.9 * p8.y;
float delta = 0.08;
float tol = 0.004;
float oslack = 0.3;
float sm = p8.x;
// ---- 2. prefilter
for (int j = 0; j < 89; j++)
{
  float3 C = F.ld(Tex, j, 4);
  float3 r5 = F.ld(Tex, j, 5);
  float3 gt = F.ld(Tex, j, 3);
  float kj = F.ld(Tex, j, 2).z;
  float3 c = C - o;
  float tt = clamp(dot(c, dir), -thickD, sm);
  float3 e = c - dir * tt;
  if ((gt.x == g || length(e) < r5.x + kj + oslack) && F.ns < 48) { F.sel[F.ns] = j; F.ns = F.ns + 1; }
}
// ---- 3. project
float s = 0.0;
for (int i = 0; i < 10; i++)
{
  float f = F.field(Tex, o + dir * s).x;
  if (f > -tol) { break; }
  s += -f * 0.9;
}
for (int i2 = 0; i2 < 2; i2++)
{
  float4 fg = F.field(Tex, o + dir * s);
  float st = clamp(-fg.x / max(dot(float3(fg.y, fg.z, fg.w), dir), 0.1), -4.0 * tol, 4.0 * tol);
  s = max(s + st, 0.0);
}
bool clamped = false; C_NS += F.ns;
if (F.gapf(Tex, o + dir * s, g) > delta)
{
  clamped = true; C_CLAMP++;
  float lo = 0.0;
  float hi = s;
  for (int i3 = 0; i3 < 10; i3++)
  {
    float m = 0.5 * (lo + hi);
    if (F.gapf(Tex, o + dir * m, g) > delta) { hi = m; } else { lo = m; }
  }
  s = lo;
}
float3 p = o + dir * s;
// SEAM FIX: a vertex clamped to its cell border lies a little INSIDE the body; if it is near the skin, back onto it
if (clamped)
{
  for (int k = 0; k < 3; k++)
  {
    float4 fg = F.field(Tex, p);
    float w = 1.0 - smoothstep(0.06, 0.06 * 2.5, -fg.x);
    p = p - F.gnorm(fg) * (fg.x * w);
  }
}
// ---- 4. normal, smoothed in the tangent plane (the same function on every piece: no step at the seams)
float3 nr = F.gnorm(F.field(Tex, p));
float hb = 0.10;
float3 a0 = (abs(nr.z) > 0.9) ? float3(1.0, 0.0, 0.0) : float3(0.0, 0.0, 1.0);
float3 t1 = normalize(cross(nr, a0));
float3 t2 = cross(nr, t1);
float3 acc = nr * 2.0;
acc = acc + F.gnorm(F.field(Tex, p + t1 * hb));
acc = acc + F.gnorm(F.field(Tex, p - t1 * hb));
acc = acc + F.gnorm(F.field(Tex, p + t2 * hb));
acc = acc + F.gnorm(F.field(Tex, p - t2 * hb));
NA = normalize(acc);
return Origin + p * ScaleCm - WP;
