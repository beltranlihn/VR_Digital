// run_bake.cpp â€” the Quest chain on the CPU, with the Unreal Custom bodies included verbatim:
//   skeleton RT (AmebaSkeleton.hlsl) -> data texture (as written by export_quest.py) -> bake pass (AmebaBake.hlsl, one texel per
//   vertex / mote, texel from SvPosition) -> AmebaQWPO.hlsl per vertex and AmebaQMotesWPO.hlsl per mote corner.
// Writes q<tag>_surf_<c>.f32 (p.xyz, n.xyz, skeleton units) and q<tag>_motes_<c>.f32 (cm xyz, alpha): compare with port_*.
// Also counts the work of the bake (loads and primitive evaluations per frame).
//   run_bake <mesh dir> <out tag> [half]   half = the data texture quantised to float16 (if Unreal imports it as RGBA16F)
// Work estimate: loads per texel, and the GPU-like cost = per 8x8 tile, 64 x the slowest texel (SIMD lanes wait for the worst).
#include "../hlsl_shim.h"
#include <immintrin.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
namespace H {
float3 Skeleton(float2 UV, float Activity, float ShapeClock, float RowFlip = 0.0f) {
#include "AmebaSkeleton.hlsl"
}
float3 Bake(FParams Parameters, Texture2D Tex, Texture2D Attr, float Clock) {
#include "cpp/AmebaBake.hlsl"
}
float3 QWpo(Texture2D SurfA, Texture2D SurfB, float Blend, float3 WP, float3 Origin, float2 UV0, float2 UV1, float ScaleCm, float3& NA) {
#include "cpp/AmebaQWPO.hlsl"
}
float3 QMotes(Texture2D SurfA, Texture2D SurfB, float Blend, float3 WP, float3 Origin, float3 Cam, float3 CamR, float3 CamU, float2 UV0, float2 UV1, float2 UV2,
              float ScaleCm, float Clock, float Amount, float SizeU, float DistU, float Twinkle, float3& MC) {
#include "cpp/AmebaQMotesWPO.hlsl"
}
}  // namespace H
using namespace H;
static float h16(float x) { if (x == 0.0f) return 0.0f; int e; float m = std::frexp(x, &e); if (e < -13) { float q = std::ldexp(1.0f, -24); return std::round(x / q) * q; } return std::ldexp(std::round(std::ldexp(m, 11)), e - 11); }  // round to float16 (normal range)
int main(int argc, char** argv) {
  std::string dir = argv[1]; const char* tag = argv[2];
  bool half = argc > 3 && !strcmp(argv[3], "half");
  FILE* f = fopen((dir + "/mesh_attr.f32").c_str(), "rb"); fseek(f, 0, SEEK_END); long nb = ftell(f); fseek(f, 0, SEEK_SET);
  std::vector<float> attr(nb / 4); fread(attr.data(), 4, attr.size(), f); fclose(f);
  const int NV = (int)attr.size() / 4, NM = 2000, AW = 256, AH = 128;
  // the layout written by layout.py (the SAME file export_quest.py turns into the EXR): data texture, vertex slots, motes
  auto rd = [&](const char* nm) { FILE* g = fopen((dir + "/" + nm).c_str(), "rb"); fseek(g, 0, SEEK_END); long n = ftell(g); fseek(g, 0, SEEK_SET);
                                  std::vector<char> b(n); fread(b.data(), 1, n, g); fclose(g); return b; };
  std::vector<char> b1 = rd("layout_attr.f32"), b2 = rd("layout_vslot.u32"), b3 = rd("layout_motes.f32");
  std::vector<float> at((float*)b1.data(), (float*)b1.data() + b1.size() / 4);
  const unsigned* vslot = (const unsigned*)b2.data(); const float* ml = (const float*)b3.data();   // per mote: slot, seed, src
  if (half) for (auto& x : at) x = h16(x);
  auto tx_of = [](int s) { int t = s / 64, w = s % 64; return (t / 16) * 8 + w % 8; };
  auto ty_of = [](int s) { int t = s / 64, w = s % 64; return (t % 16) * 8 + w / 8; };
  Texture2D atex; atex.d = at.data(); atex.W = AW; atex.Hh = AH; atex.C = 4;
  float cs[5][2] = {{0, 40}, {0.35f, 57.3f}, {0.7f, 123.9f}, {1, 311.2f}, {0.5f, 1000}};
  const int CX[4] = {-1, 1, 1, -1}, CY[4] = {-1, -1, 1, 1};
  for (int c = 0; c < 5; c++) {
    std::vector<float> rt(89 * 15 * 3);
    for (int y = 0; y < 15; y++) for (int x = 0; x < 89; x++) {
      float3 v = Skeleton(float2((x + 0.5f) / 89, (y + 0.5f) / 15), cs[c][0], cs[c][1]);
      float* p = &rt[3 * (y * 89 + x)]; p[0] = v.x; p[1] = v.y; p[2] = v.z; }
    Texture2D tex; tex.d = rt.data(); tex.W = 89; tex.Hh = 15;
    // ---- the bake pass
    std::vector<float> surf(AW * AH * 3);
    std::vector<long long> per(AW * AH);
    long long bakeLoads = 0;
    for (int y = 0; y < AH; y++) for (int x = 0; x < AW; x++) {
      FParams P; P.SvPosition = float4(x + 0.5f, y + 0.5f, 0, 1);
      LOADS = 0;
      float3 o = Bake(P, tex, atex, cs[c][1]);
      per[y * AW + x] = LOADS; bakeLoads += LOADS;
      float* q = &surf[3 * (y * AW + x)]; q[0] = o.x; q[1] = o.y; q[2] = o.z; }
    long long waveCost = 0;
    for (int ty = 0; ty < AH; ty += 8) for (int tx = 0; tx < AW; tx += 8) {
      long long mx = 0; for (int y = ty; y < ty + 8; y++) for (int x = tx; x < tx + 8; x++) mx = per[y * AW + x] > mx ? per[y * AW + x] : mx;
      waveCost += 64 * mx; }
    Texture2D stex; stex.d = surf.data(); stex.W = AW; stex.Hh = AH;
    // ---- the amoeba's VS (odd vertices through the V-flip path, as in run_port)
    std::vector<float> out(NV * 6);
    for (int i = 0; i < NV; i++) {
      bool flip = (i & 1) == 1; float tx = (float)tx_of((int)vslot[i]), ty = (float)ty_of((int)vslot[i]);
      float3 NA; float3 o = QWpo(stex, stex, 0.0f, float3(0, 0, 0), float3(0, 0, 0), float2(tx, flip ? 1.0f - ty : ty), float2(0, flip ? 0.75f : 0.25f), 1.0f, NA);
      out[6 * i] = o.x; out[6 * i + 1] = o.y; out[6 * i + 2] = o.z; out[6 * i + 3] = NA.x; out[6 * i + 4] = NA.y; out[6 * i + 5] = NA.z; }
    std::string n = dir + "/" + std::string(tag) + "_surf_" + std::to_string(c) + ".f32";
    FILE* o = fopen(n.c_str(), "wb"); fwrite(out.data(), 4, out.size(), o); fclose(o);
    // ---- the motes' VS (same camera as run_motes.cpp)
    std::vector<float> mo;
    for (int m = 0; m < NM; m++) for (int k = 0; k < 4; k++) {
      int ms = (int)ml[3 * m]; float tx = (float)tx_of(ms), ty = (float)ty_of(ms); float3 MC;
      float3 r = QMotes(stex, stex, 0.0f, float3(0, 0, 0), float3(230, 0, -12), float3(0, 0, 0), float3(0, 1, 0), float3(0, 0, 1),
                        float2(tx, ty), float2(ml[3 * m + 1], 0.25f), float2((float)CX[k], (float)CY[k]), 14.0f, cs[c][1], 0.35f, 0.03f, 0.06f, 0.6f, MC);
      mo.push_back(r.x); mo.push_back(r.y); mo.push_back(r.z); mo.push_back(MC.z); }
    n = dir + "/" + std::string(tag) + "_motes_" + std::to_string(c) + ".f32";
    o = fopen(n.c_str(), "wb"); fwrite(mo.data(), 4, mo.size(), o); fclose(o);
    // the spread bake: N frames, 128 / N rows each -> the costliest band of rows (tile-max) for N = 8 and 16
    double band[2] = {0, 0}; int NN[2] = {8, 16};
    for (int k = 0; k < 2; k++) for (int b = 0; b < NN[k]; b++) {
      long long cb = 0; int r0 = b * AH / NN[k], r1 = (b + 1) * AH / NN[k];
      for (int ty = r0; ty < r1; ty += 8) for (int tx = 0; tx < AW; tx += 8) {
        long long mx = 0; for (int y = ty; y < ty + 8; y++) for (int x = tx; x < tx + 8; x++) mx = per[y * AW + x] > mx ? per[y * AW + x] : mx;
        cb += 64 * mx; }
      band[k] = cb > band[k] ? (double)cb : band[k]; }
    printf("case %d: bake loads %.2f M per state (%.0f per texel) · tile-max cost %.2f M · worst frame with N=8: %.2f M, N=16: %.2f M\n",
           c, bakeLoads / 1e6, (double)bakeLoads / (NV + NM), waveCost / 1e6, band[0] / 1e6, band[1] / 1e6);
  }
  return 0;
}
