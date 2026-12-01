// count_run.cpp — average work per vertex of AmebaWPO.hlsl today (instrumented copy), over the 5 reference cases.
#include "../hlsl_shim.h"
#include <cstdio>
#include <cstdlib>
namespace H {
long long C_FIELD = 0, C_GAP = 0, C_PRIM = 0, C_NS = 0, C_CLAMP = 0;
float3 Skeleton(float2 UV, float Activity, float ShapeClock, float RowFlip = 0.0f) {
#include "AmebaSkeleton.hlsl"
}
float3 Wpo(Texture2D Tex, float3 WP, float3 Origin, float2 UV0, float2 UV1, float2 UV2, float ScaleCm, float3& NA) {
#include "AmebaWPO_count.hlsl"
}
}
using namespace H;
int main() {
  FILE* f = fopen("mesh_attr.f32", "rb"); fseek(f, 0, SEEK_END); long nb = ftell(f); fseek(f, 0, SEEK_SET);
  std::vector<float> attr(nb / 4); fread(attr.data(), 4, attr.size(), f); fclose(f);
  int nv = (int)attr.size() / 4; const int W = 89, HH = 15;
  float cs[5][2] = {{0, 40}, {0.35f, 57.3f}, {0.7f, 123.9f}, {1, 311.2f}, {0.5f, 1000}};
  for (int c = 0; c < 5; c++) {
    std::vector<float> rt(W * HH * 3);
    for (int y = 0; y < HH; y++) for (int x = 0; x < W; x++) {
      float3 v = Skeleton(float2((x + 0.5f) / W, (y + 0.5f) / HH), cs[c][0], cs[c][1]);
      float* p = &rt[3 * (y * W + x)]; p[0] = v.x; p[1] = v.y; p[2] = v.z; }
    Texture2D tex; tex.d = rt.data(); tex.W = W; tex.Hh = HH;
    C_FIELD = C_GAP = C_PRIM = C_NS = C_CLAMP = 0; LOADS = 0;
    for (int i = 0; i < nv; i++) { float3 NA;
      Wpo(tex, float3(0,0,0), float3(0,0,0), float2(attr[4*i], attr[4*i+1]), float2(attr[4*i+2], attr[4*i+3]), float2(0, 0.25f), 1.0f, NA); }
    printf("case %d: per vertex  loads %.0f  field %.1f  gapf %.1f  prim-evals %.0f  selected %.1f  clamped %.1f%%\n", c,
      (double)LOADS / nv, (double)C_FIELD / nv, (double)C_GAP / nv, (double)C_PRIM / nv, (double)C_NS / nv, 100.0 * C_CLAMP / nv);
  }
}
