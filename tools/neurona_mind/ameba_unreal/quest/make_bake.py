# make_bake.py â€” the amoeba for the QUEST, generated from AmebaWPO.hlsl / AmebaMotesWPO.hlsl so the maths never drift apart.
# Why (Director, 24-11): the per-vertex projection in the VS cost ~300 ms per frame in the Quest (3-4 fps): ~2,000-3,600 RT
# loads per vertex x 27.5k vertices x 2 eyes (x the binning pass), plus 8,000 mote corners doing the same.
# Here the SAME projection runs in a Draw Material pass ("the bake"), one texel per vertex and one per mote, and writes
# position + normal packed in an RGBA32f RT. The amoeba's VS and the motes' VS then do TWO loads each: they blend two
# consecutive baked states, so the bake can be SPREAD over N frames (a few rows per frame; LEEME Â§10).
# The bake does not know the mesh: the vertex / mote counts come from the sentinel texel of the data texture (export_quest.py),
# so the same material serves SM_AmebaQ_SC (27,544 vertices) and SM_AmebaQLite_SC.
#   python make_bake.py <package hlsl dir>      -> AmebaBake.hlsl, AmebaQWPO.hlsl, AmebaQMotesWPO.hlsl (+ C++ copies in quest/cpp)
import sys, os, re
D = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
AW, AH = 256, 128                                 # data / surface texture size (POT): up to 32,767 texels (full mesh: 31,544)
R = 6.0                                           # packing range: |p| <= 6 skeleton units (the lab reaches ~3.3)
src = open(os.path.join(D, 'AmebaWPO.hlsl'), encoding='utf-8').read()
L = src.split('\n')
def find(prefix, start=0):
    for i in range(start, len(L)):
        if L[i].startswith(prefix): return i
    raise SystemExit('marker not found: ' + prefix)
i_struct, i_F, i_pi, i_nend = find('struct AmF'), find('AmF F;'), find('int pi'), find('NA = normalize(acc);')
struct = '\n'.join(L[i_struct:i_F])

# ---- the struct: bit masks instead of the index list, and loops over the SET bits only (ascending = the same order as the
# list, so the group-wise smooth-min gives the same result) -> no local array, and no 89-step loop per field evaluation.
def rep(s, a, b, n=1):
    assert s.count(a) == n, (a, s.count(a))
    return s.replace(a, b)
struct = rep(struct, '  int sel[48];\n  int ns;\n', '  uint m0;\n  uint m1;\n  uint m2;\n  int cnt;\n')
HEAD = ('    [loop] for (int w = 0; w < 3; w++)\n    {\n'
        '      uint m = (w == 0) ? m0 : ((w == 1) ? m1 : m2);\n'
        '      [loop] while (m != 0u)\n      {\n'
        '      int j = w * 32 + (int)firstbitlow(m);\n'
        '      m = m & (m - 1u);\n')
struct = rep(struct, '    for (int t = 0; t < ns; t++)\n    {\n      int j = sel[t];\n', HEAD, 2)
struct = rep(struct, '    }\n    if (cg >= 0.0) { res = smin(res, gd, kg); }\n    return res;',
             '      }\n    }\n    if (cg >= 0.0) { res = smin(res, gd, kg); }\n    return res;')
struct = rep(struct, '    }\n    return dg - dO;', '      }\n    }\n    return dg - dO;')
# every row of a primitive loaded ONCE per visit (the lab's code reloads rows 2 and 3; a compiler may or may not merge them):
# 4 loads per primitive in field() (rows 0 1 2 3) and in gapf() (rows 6 1 3 5). Same maths.
struct = rep(struct, '  float4 smin(float4 r, float4 d, float k)',
             '  float4 primDistL(float3 A, float3 Bv, float ra, float rb, float typ, float3 p)\n  {\n'
             '    if (typ < 0.5)\n    {\n      float3 v = p - A;\n      float l = length(v) + 1e-9;\n'
             '      return float4(l - ra, v.x / l, v.y / l, v.z / l);\n    }\n'
             '    float3 ba = Bv - A;\n    float3 pa = p - A;\n'
             '    float h = clamp(dot(pa, ba) / (dot(ba, ba) + 1e-12), 0.0, 1.0);\n'
             '    float3 q = pa - ba * h;\n    float l = length(q) + 1e-9;\n'
             '    return float4(l - (ra + (rb - ra) * h), q.x / l, q.y / l, q.z / l);\n  }\n'
             '  float4 smin(float4 r, float4 d, float k)')
struct = rep(struct, '      float3 gt = ld(T, j, 3);\n      float4 d = primDist(T, j, p, false);\n',
             '      float3 gt = ld(T, j, 3);\n      float3 rr = ld(T, j, 2);\n'
             '      float4 d = primDistL(ld(T, j, 0), ld(T, j, 1), rr.x, rr.y, gt.z, p);\n')
struct = rep(struct, '        gd = smin(gd, d, ld(T, j, 2).z);', '        gd = smin(gd, d, rr.z);')
struct = rep(struct, '      float d = primDist(T, j, p, true).x;\n      if (ld(T, j, 3).x == g)',
             '      float3 gt = ld(T, j, 3);\n      float3 o5 = ld(T, j, 5);\n'
             '      float d = primDistL(ld(T, j, 6), ld(T, j, 1), o5.y, o5.z, gt.z, p).x;\n      if (gt.x == g)')
proj = '\n'.join(L[i_pi:i_nend])
proj = rep(proj, '&& F.ns < 48) { F.sel[F.ns] = j; F.ns = F.ns + 1; }',
           '&& F.cnt < 48)\n  {\n    uint bit = 1u << (uint)(j & 31);\n'
           '    if (j < 32) { F.m0 = F.m0 | bit; } else if (j < 64) { F.m1 = F.m1 | bit; } else { F.m2 = F.m2 | bit; }\n'
           '    F.cnt = F.cnt + 1;\n  }')
proj = rep(proj, 'for (int j = 0; j < 89; j++)\n{\n  float3 C = F.ld(Tex, j, 4);', '[loop] for (int j = 0; j < 89; j++)\n{\n  float3 C = F.ld(Tex, j, 4);')
proj = rep(proj, 'int pi = (int)floor(attr.w + 0.5);', 'int pi = (int)floor(attr.w + 0.25);')
assert not re.search(r'sel\[|\.ns\b|\bns;', struct + proj)
# ---- SEVERAL POINTS PER PASS over the primitives (each primitive loaded once, evaluated at 3-4 points): the same operations
# in the same order per point -> bit-identical results, ~30 % fewer loads.
#   normal: the 4 blur samples in one pass (was 4 passes) Â· bisection: 2 levels per pass with 3 points (was 10 passes, now 5)
#   motes: the "buried" test reuses the centre evaluation of the normal.
F4 = '''  Q4 field4(Texture2D T, float3 p0, float3 p1, float3 p2, float3 p3)
  {
    float4 r0 = float4(1e5, 0.0, 0.0, 0.0); float4 r1 = r0; float4 r2 = r0; float4 r3 = r0;
    float4 g0 = r0; float4 g1 = r0; float4 g2 = r0; float4 g3 = r0;
    float cg = -1.0;
    float kg = 1.0;
''' + HEAD + '''      float3 gt = ld(T, j, 3);
      float3 rr = ld(T, j, 2);
      float3 A = ld(T, j, 0);
      float3 Bv = ld(T, j, 1);
      float4 d0 = primDistL(A, Bv, rr.x, rr.y, gt.z, p0);
      float4 d1 = primDistL(A, Bv, rr.x, rr.y, gt.z, p1);
      float4 d2 = primDistL(A, Bv, rr.x, rr.y, gt.z, p2);
      float4 d3 = primDistL(A, Bv, rr.x, rr.y, gt.z, p3);
      if (gt.x != cg)
      {
        if (cg >= 0.0) { r0 = smin(r0, g0, kg); r1 = smin(r1, g1, kg); r2 = smin(r2, g2, kg); r3 = smin(r3, g3, kg); }
        cg = gt.x; kg = gt.y; g0 = d0; g1 = d1; g2 = d2; g3 = d3;
      }
      else
      {
        g0 = smin(g0, d0, rr.z); g1 = smin(g1, d1, rr.z); g2 = smin(g2, d2, rr.z); g3 = smin(g3, d3, rr.z);
      }
      }
    }
    if (cg >= 0.0) { r0 = smin(r0, g0, kg); r1 = smin(r1, g1, kg); r2 = smin(r2, g2, kg); r3 = smin(r3, g3, kg); }
    Q4 q;
    q.a = r0; q.b = r1; q.c = r2; q.d = r3;
    return q;
  }
  float3 gapf3(Texture2D T, float3 p0, float3 p1, float3 p2, float g)
  {
    float3 dg = float3(1e9, 1e9, 1e9);
    float3 dO = float3(1e9, 1e9, 1e9);
''' + HEAD + '''      float3 gt = ld(T, j, 3);
      float3 o5 = ld(T, j, 5);
      float3 A = ld(T, j, 6);
      float3 Bv = ld(T, j, 1);
      float3 d = float3(primDistL(A, Bv, o5.y, o5.z, gt.z, p0).x, primDistL(A, Bv, o5.y, o5.z, gt.z, p1).x,
                        primDistL(A, Bv, o5.y, o5.z, gt.z, p2).x);
      if (gt.x == g) { dg = float3(min(dg.x, d.x), min(dg.y, d.y), min(dg.z, d.z)); }
      else { dO = float3(min(dO.x, d.x), min(dO.y, d.y), min(dO.z, d.z)); }
      }
    }
    return dg - dO;
  }
'''
struct = rep(struct, '  float3 bez(float3 c0', F4 + '  float3 bez(float3 c0')
struct = 'struct Q4\n{\n  float4 a;\n  float4 b;\n  float4 c;\n  float4 d;\n};\n' + struct
proj = rep(proj, '''  for (int i3 = 0; i3 < 10; i3++)
  {
    float m = 0.5 * (lo + hi);
    if (F.gapf(Tex, o + dir * m, g) > delta) { hi = m; } else { lo = m; }
  }''', '''  [loop] for (int i3 = 0; i3 < 5; i3++)                // 2 bisection levels per pass: exactly the 10 halvings of the lab
  {
    float m2 = 0.5 * (lo + hi);
    float m1 = 0.5 * (lo + m2);
    float m3 = 0.5 * (m2 + hi);
    float3 gq = F.gapf3(Tex, o + dir * m1, o + dir * m2, o + dir * m3, g);
    if (gq.y > delta) { hi = m2; if (gq.x > delta) { hi = m1; } else { lo = m1; } }
    else { lo = m2; if (gq.z > delta) { hi = m3; } else { lo = m3; } }
  }''')
proj = rep(proj, 'float3 nr = F.gnorm(F.field(Tex, p));', 'float4 fc = F.field(Tex, p);\nfloat3 nr = F.gnorm(fc);')
proj = rep(proj, '''acc = acc + F.gnorm(F.field(Tex, p + t1 * hb));
acc = acc + F.gnorm(F.field(Tex, p - t1 * hb));
acc = acc + F.gnorm(F.field(Tex, p + t2 * hb));
acc = acc + F.gnorm(F.field(Tex, p - t2 * hb));''', '''Q4 q4 = F.field4(Tex, p + t1 * hb, p - t1 * hb, p + t2 * hb, p - t2 * hb);   // the 4 blur samples in one pass
acc = acc + F.gnorm(q4.a);
acc = acc + F.gnorm(q4.b);
acc = acc + F.gnorm(q4.c);
acc = acc + F.gnorm(q4.d);''')
# optional knob for experiments (default = the lab's exact algorithm):  --trace N   (only into quest/cpp)
KN = dict(zip(sys.argv[2::2], sys.argv[3::2]))
EXP = bool(KN)
if '--trace' in KN:
    proj = rep(proj, 'for (int i = 0; i < 10; i++)\n{\n  float f = F.field', 'for (int i = 0; i < %d; i++)\n{\n  float f = F.field' % int(KN['--trace']))

# the particle drift of the approved motes (vs_p), verbatim from gen_motes_hlsl.py
gm = open(os.path.join(os.path.dirname(HERE), 'gen_motes_hlsl.py'), encoding='utf-8').read()
drift = gm.split("particle_attr = '''")[1].split("'''")[0]
drift = drift[drift.index('{\n  int pi0'):]           # the block in braces (without the per-corner lines)
drift = drift.replace('\n', '\n  ')

bake = f'''// AmebaBake.hlsl â€” M_AmebaBake_SC, the amoeba's SURFACE PASS for the Quest (Custom node -> Emissive, Output Float3).
// GENERATED by tools/neurona_mind/ameba_unreal/quest/make_bake.py from AmebaWPO.hlsl: do not edit by hand, regenerate.
// Draws into RT_AmebaSurface<A|B|C>_SC ({AW} x {AH}, RGBA32f), after M_AmebaSkeleton_SC (LEEME Â§10: the schedule).
// One texel = one vertex of the mesh (slots 0..NV-1) or one contour mote (slots 28672..28672+NM-1): the SAME projection as AmebaWPO.hlsl
// (prefilter, trace, Newton, ownership clamp, seam fix, smoothed normal), done once per state instead of per vertex x per eye x
// per binning pass. Texel index = from the PIXEL POSITION (no UV: works for a full draw and for a canvas draw of a few rows).
// The selected primitives are 3 bit masks walked with firstbitlow (no local array: the pattern that drew Breath in ONE eye).
// OUTPUT per channel: (position quantised to 14 bits over [-{R:g}, {R:g}] skeleton units) * 1024 + (normal quantised to 10 bits):
// < 2^24, so float32 stores it EXACTLY. The material MUST be Full Precision (on mobile a half breaks it completely).
// Motes: the normal is written as (0,0,0) when the mote is buried in the body (the VS hides it).
//
// MATERIAL: Unlit, Opaque, Floating Point Precision = FULL. Emissive = this Custom. Nothing else.
// INPUTS (name = exactly this):
//   Tex    Texture Object   RT_AmebaSkeleton_SC (89 x 15 RGBA32f) of the state being baked
//   Attr   Texture Object   T_AmebaAttr_SC or T_AmebaAttrLite_SC ({AW} x {AH} float, written by export_quest.py):
//                           slots 0..NV-1 = (attr.xyz, piece) of each vertex; 28672..28672+NM-1 = the same of each mote's
//                           source vertex; then NM slots (seed, 0, 0, 0); the LAST texel = (7, NV / 256, NV % 256, NM), the sentinel.
//                           (slot -> texel: 8 x 8 tiles of 64 consecutive slots, tile t at tile-row t % 16, column t / 16)
//                           Import: see the LEEME (no sRGB, no mips, Nearest, no compression)
//   Clock  float            the ShapeClock of the state being baked (the motes drift with it, like the lab)
// RETURN: the packed float3.

{struct}

AmF F;
F.m0 = 0u; F.m1 = 0u; F.m2 = 0u; F.cnt = 0;
int2 px = int2((int)floor(Parameters.SvPosition.x), (int)floor(Parameters.SvPosition.y));
// SLOT of this texel: the texture is cut in 8 x 8 tiles of 64 consecutive slots (a GPU wave works on a block like that), and
// layout.py puts NEIGHBOURING vertices in consecutive slots: the lanes of a wave do similar work and wait less. Tile t sits at
// tile-row t % 16, tile-column t / 16: every band of rows holds the same share of the work (for the spread bake, LEEME §10).
int vi = ((px.x / 8) * {AH // 8} + (px.y / 8)) * 64 + (px.y - (px.y / 8) * 8) * 8 + (px.x - (px.x / 8) * 8);
// the sentinel (7, NV / 256, NV % 256, NM) is in the LAST texel. If the importer stored the rows the other way round, it is in
// the last texel of the FIRST row: then read every row flipped.
float4 sn = Attr.Load(int3({AW - 1}, {AH - 1}, 0));
float tflip = 1.0 - step(3.0, sn.x);
if (tflip > 0.5) {{ sn = Attr.Load(int3({AW - 1}, 0, 0)); }}
int NV = (int)floor(sn.y * 256.0 + sn.z + 0.5);
int NM = (int)floor(sn.w + 0.5);
bool isMote = vi >= 28672;                                  // the motes start at the fixed slot 28672 (layout.py)
if ((vi >= NV && !isMote) || vi >= 28672 + NM) {{ return float3(0.0, 0.0, 0.0); }}
int ay = (tflip > 0.5) ? ({AH - 1} - px.y) : px.y;
float4 attr = Attr.Load(int3(px.x, ay, 0));
float seed = 0.0;
if (isMote)
{{
  int si = vi + NM;                                    // the mote's seed lives NM slots further on (x = seed)
  int st = si / 64;
  int sw = si - st * 64;
  int sx = (st / {AH // 8}) * 8 + (sw - (sw / 8) * 8);
  int sy = (st - (st / {AH // 8}) * {AH // 8}) * 8 + sw / 8;
  seed = Attr.Load(int3(sx, (tflip > 0.5) ? ({AH - 1} - sy) : sy, 0)).x;
  float tm = Clock;
  {drift}
}}
{proj}
float3 nOut = normalize(acc);
if (isMote)
{{
  if (fc.x < -0.015) {{ nOut = float3(0.0, 0.0, 0.0); }}      // buried (a collapsed vertex inside the body)
}}
float3 q = floor(saturate((p + {R:.1f}) / {2 * R:.1f}) * 16383.0 + 0.5);
float3 qn = floor(saturate(nOut * 0.5 + 0.5) * 1023.0 + 0.5);
return q * 1024.0 + qn;
'''

# two consecutive baked states A (older) and B, blended: Blend 0 = A ... 1 = B (the BP moves it over a cycle; LEEME Â§10)
LOAD2 = f'''float fv = step(0.5, UV1.y);
float ty = lerp(UV0.y, 1.0 - UV0.y, fv);
int3 tc = int3((int)floor(UV0.x + 0.5), (int)floor(ty + 0.5), 0);
float4 va4 = SurfA.Load(tc);
float4 vb4 = SurfB.Load(tc);
float3 va = float3(va4.x, va4.y, va4.z);
float3 vb = float3(vb4.x, vb4.y, vb4.z);
float3 qa = floor(va / 1024.0);
float3 qb = floor(vb / 1024.0);
float3 pA = qa * ({2 * R:.1f} / 16383.0) - {R:.1f};
float3 pB = qb * ({2 * R:.1f} / 16383.0) - {R:.1f};
float3 nA = (va - qa * 1024.0) * (2.0 / 1023.0) - 1.0;
float3 nB = (vb - qb * 1024.0) * (2.0 / 1023.0) - 1.0;
float bl = saturate(Blend);
float3 p = lerp(pA, pB, bl);
float3 nraw = lerp(nA, nB, bl);'''

qwpo = f'''// AmebaQWPO.hlsl â€” M_AmebaQ_SC, WORLD POSITION OFFSET for the Quest (Custom node, Output Float3). GENERATED by make_bake.py.
// The whole projection already happened in M_AmebaBake_SC: two loads per vertex (two consecutive states), unpack, blend.
// Material: Unlit, Opaque, TWO SIDED (like M_Ameba_SC), Full Precision. PS = AmebaPS.hlsl (unchanged), its NA from this node.
// Mesh: SM_AmebaQ_SC or SM_AmebaQLite_SC (the bake must use THAT mesh's data texture).
// INPUTS: SurfA  Texture Object  the older baked state      SurfB  Texture Object  the newer one
//         Blend  float  0..1 (LEEME Â§10; with the whole bake every frame: SurfA = SurfB = the RT, Blend 0)
//         WP     float3 Absolute World Position, "Excluding Material Shader Offsets" (cm)
//         Origin float3 Object Position (WS) = the amoeba's centre (cm)
//         UV0    float2 TexCoord[0] = (texel x, texel y) of this vertex (integers)
//         UV1    float2 TexCoord[1] = (0, flip sentinel 0.25)
//         ScaleCm float 14
// ADDITIONAL OUTPUT: NA float3 -> VertexInterpolator -> AmebaPS input NA.   RETURN: the offset in cm.
{LOAD2}
NA = normalize(nraw + float3(1e-6, 0.0, 0.0));
return Origin + p * ScaleCm - WP;
'''

mm = open(os.path.join(D, 'AmebaMotesWPO.hlsl'), encoding='utf-8').read()
post = mm[mm.index('float3 nS = normalize(acc);'):]
post = rep(post, 'float3 nS = normalize(acc);\nfloat fS = F.field(Tex, p).x;\n',
           'float3 nS = normalize(nraw + float3(1e-6, 0.0, 0.0));\n'
           'float vis = lerp(step(0.25, dot(nA, nA)), step(0.25, dot(nB, nB)), bl);   // 0 = buried in that state\n')
post = rep(post, 'if (fS < -0.015) { alpha = 0.0; }               // buried (a collapsed vertex inside the body): hide',
           'alpha = alpha * vis;                           // buried (a collapsed vertex inside the body): hide')
qmotes = f'''// AmebaQMotesWPO.hlsl â€” M_AmebaQMotes_SC, WORLD POSITION OFFSET for the Quest (Custom node, Output Float3). GENERATED by
// make_bake.py. The approved contour particles: their drift over the skin and the projection already happened in
// M_AmebaBake_SC (one texel per mote); here: two loads, blend, float out along the normal, show only where the skin is edge-on.
// Material: Unlit, TRANSLUCENT, Two Sided, no depth write, Full Precision. PS = AmebaMotesPS.hlsl (unchanged).
// INPUTS: SurfA SurfB Texture Object Â· Blend float (the same as the amoeba) Â· WP float3 (Absolute World Position, excluding
//         offsets) Â· Origin float3 Â· Cam float3 Â· CamR float3 Â· CamU float3 (as in AmebaMotesWPO) Â·
//         UV0 float2 = (texel x, texel y) of this mote Â· UV1 float2 = (seed, flip sentinel 0.25) Â· UV2 float2 = (corner x, y)
//         ScaleCm float 14 Â· Clock float (the LIVE ShapeClock: twinkle and breathing) Â· Amount 0.35 Â· SizeU 0.03 Â· DistU 0.06 Â·
//         Twinkle 0.6
// ADDITIONAL OUTPUT: MC float3 = (corner x, corner y, alpha) -> VertexInterpolator -> AmebaMotesPS input MC
float seed = UV1.x;
float tm = Clock;
{LOAD2}
float2 corner = float2(UV2.x, lerp(UV2.y, 1.0 - UV2.y, fv));
{post}'''

for name, txt in (('AmebaBake.hlsl', bake), ('AmebaQWPO.hlsl', qwpo), ('AmebaQMotesWPO.hlsl', qmotes)):
    if not EXP: open(os.path.join(D, name), 'w', encoding='utf-8').write(txt)
    os.makedirs(os.path.join(HERE, 'cpp'), exist_ok=True)
    open(os.path.join(HERE, 'cpp', name), 'w', encoding='utf-8').write(txt.replace('[loop] ', '').replace('[unroll] ', ''))
    print('ok', name, txt.count('\n'), 'lines')
