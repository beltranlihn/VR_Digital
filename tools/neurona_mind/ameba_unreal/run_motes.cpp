// run_motes.cpp — runs AmebaMotesWPO.hlsl on the CPU for the lab's 2000 particle quads (same LCG picks) and the RT that
// run_port wrote (port_rt_<c>.f32). Writes port_motes_<c>.f32: per corner (world cm xyz, alpha).
//   run_motes <case count> T0 T1 ...
#include "hlsl_shim.h"
#ifndef MOTES_FILE
#define MOTES_FILE "AmebaMotesWPO.hlsl"
#endif
#ifndef OUT_TAG
#define OUT_TAG "port"
#endif
#include <cstdio>
#include <cstdlib>
#include <string>
namespace H {
float3 Motes(Texture2D Tex, float3 WP, float3 Origin, float3 Cam, float3 CamR, float3 CamU, float2 UV0, float2 UV1, float2 UV2,
             float2 UV3, float ScaleCm, float Clock, float Amount, float SizeU, float DistU, float Twinkle, float3& MC) {
#include MOTES_FILE
}
}  // namespace H
using namespace H;
int main(int argc, char** argv) {
  int nc = atoi(argv[1]);
  FILE* f = fopen("mesh_attr.f32", "rb"); fseek(f, 0, SEEK_END); long nb = ftell(f); fseek(f, 0, SEEK_SET);
  std::vector<float> attr(nb / 4); fread(attr.data(), 4, attr.size(), f); fclose(f);
  int nV = (int)attr.size() / 4;
  unsigned int seedR = 12345u;
  auto rr = [&]() { seedR = seedR * 1664525u + 1013904223u; return seedR / 4294967296.0; };
  std::vector<int> src; std::vector<float> sd;
  for (int i = 0; i < 4000; i++) { int v = (int)(rr() * nV); double s = rr(); src.push_back(v); sd.push_back((float)s); }
  const int CX[4] = {-1, 1, 1, -1}, CY[4] = {-1, -1, 1, 1};
  for (int c = 0; c < nc; c++) {
    float T = (float)atof(argv[2 + c]);
    std::string n1 = "port_rt_" + std::to_string(c) + ".f32";
    FILE* r = fopen(n1.c_str(), "rb"); std::vector<float> rt(89 * 15 * 3); fread(rt.data(), 4, rt.size(), r); fclose(r);
    for (auto& x : rt) x += 64.0f;
    Texture2D tex; tex.d = rt.data(); tex.W = 89; tex.Hh = 15;
    std::vector<float> out;
    for (int i = 0; i < 2000; i++) for (int k = 0; k < 4; k++) {
      int v = src[i]; float3 MC;
      float2 UV0(attr[4 * v], attr[4 * v + 1]), UV1(attr[4 * v + 2], attr[4 * v + 3]), UV2(sd[i], 0.25f), UV3((float)CX[k], (float)CY[k]);
      float3 o = Motes(tex, float3(0, 0, 0), float3(230, 0, -12), float3(0, 0, 0), float3(0, 1, 0), float3(0, 0, 1), UV0, UV1, UV2, UV3,
                       14.0f, T, 0.35f, 0.03f, 0.06f, 0.6f, MC);
      out.push_back(o.x); out.push_back(o.y); out.push_back(o.z); out.push_back(MC.z);
    }
    std::string n2 = std::string(OUT_TAG) + "_motes_" + std::to_string(c) + ".f32";
    FILE* o = fopen(n2.c_str(), "wb"); fwrite(out.data(), 4, out.size(), o); fclose(o);
    printf("case %d done\n", c);
  }
  return 0;
}
