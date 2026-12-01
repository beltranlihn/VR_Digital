// run_port.cpp — runs the Unreal Custom-node bodies (AmebaSkeleton.hlsl + AmebaWPO.hlsl, included verbatim) on the CPU.
// For each case: fills the 89 x 15 RT texel by texel with the skeleton body, then runs the WPO body on every mesh vertex.
// Writes port_rt_<c>.f32 (decoded RT, 89*15*3) and port_surf_<c>.f32 (per vertex: p.xyz, n.xyz).
//   run_port <hlsl dir> <case count> a0 T0 a1 T1 ...
#include "hlsl_shim.h"
#ifndef WPO_FILE
#define WPO_FILE "AmebaWPO.hlsl"
#endif
#ifndef OUT_TAG
#define OUT_TAG "port"
#endif
#include <cstdio>
#include <cstdlib>
#include <string>
namespace H {
float3 Skeleton(float2 UV, float Activity, float ShapeClock, float RowFlip = 0.0f) {
#include "AmebaSkeleton.hlsl"
}
float3 Wpo(Texture2D Tex, float3 WP, float3 Origin, float2 UV0, float2 UV1, float2 UV2, float ScaleCm, float3& NA) {
#include WPO_FILE
}
}  // namespace H
using namespace H;

int main(int argc, char** argv) {
  int nc = atoi(argv[1]);
  FILE* f = fopen("mesh_attr.f32", "rb"); fseek(f, 0, SEEK_END); long nb = ftell(f); fseek(f, 0, SEEK_SET);
  std::vector<float> attr(nb / 4); fread(attr.data(), 4, attr.size(), f); fclose(f);
  int nv = (int)attr.size() / 4;
  const int W = 89, HH = 15;
  for (int c = 0; c < nc; c++) {
    float a = (float)atof(argv[2 + 2 * c]), T = (float)atof(argv[3 + 2 * c]);
    std::vector<float> rt(W * HH * 3);
    for (int y = 0; y < HH; y++) for (int x = 0; x < W; x++) {
      float3 v = Skeleton(float2((x + 0.5f) / W, (y + 0.5f) / HH), a, T);
      float* p = &rt[3 * (y * W + x)]; p[0] = v.x; p[1] = v.y; p[2] = v.z;
    }
    std::vector<float> dec(rt.size()); for (size_t i = 0; i < rt.size(); i++) dec[i] = rt[i] - 64.0f;
    std::string n1 = std::string(OUT_TAG) + "_rt_" + std::to_string(c) + ".f32";
    FILE* o = fopen(n1.c_str(), "wb"); fwrite(dec.data(), 4, dec.size(), o); fclose(o);
    Texture2D tex; tex.d = rt.data(); tex.W = W; tex.Hh = HH;
    std::vector<float> surf(nv * 6);
    for (int i = 0; i < nv; i++) {
      float3 NA;
      // the V of every pair goes through the flip path on odd vertices (as if the importer had flipped V)
      bool flip = (i & 1) == 1;
      float v0 = attr[4 * i + 1], v1 = attr[4 * i + 3];
      float2 UV0(attr[4 * i + 0], flip ? 1.0f - v0 : v0), UV1(attr[4 * i + 2], flip ? 1.0f - v1 : v1), UV2(0.0f, flip ? 0.75f : 0.25f);
      float3 off = Wpo(tex, float3(0, 0, 0), float3(0, 0, 0), UV0, UV1, UV2, 1.0f, NA);
      surf[6 * i] = off.x; surf[6 * i + 1] = off.y; surf[6 * i + 2] = off.z;
      surf[6 * i + 3] = NA.x; surf[6 * i + 4] = NA.y; surf[6 * i + 5] = NA.z;
    }
    std::string n2 = std::string(OUT_TAG) + "_surf_" + std::to_string(c) + ".f32";
    o = fopen(n2.c_str(), "wb"); fwrite(surf.data(), 4, surf.size(), o); fclose(o);
    printf("case %d a=%.2f T=%.1f done\n", c, a, T);
  }
  return 0;
}
