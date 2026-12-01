// hlsl_shim.h â€” just enough HLSL in C++ to RUN the amoeba's Custom-node bodies on the CPU and compare them with the lab.
// Everything lives in namespace H so the HLSL names (sin, min, abs, length...) never clash with the C library.
#pragma once
#include <cmath>
#include <cstdint>
#include <vector>
namespace H {
typedef unsigned int uint;
struct float2 { float x, y; float2() : x(0), y(0) {} float2(float a, float b) : x(a), y(b) {} };
struct float3 {
  float x, y, z;
  float3() : x(0), y(0), z(0) {}
  float3(float a, float b, float c) : x(a), y(b), z(c) {}
  float3& operator+=(const float3& o) { x += o.x; y += o.y; z += o.z; return *this; }
  float3& operator-=(const float3& o) { x -= o.x; y -= o.y; z -= o.z; return *this; }
};
struct float4 { float x, y, z, w; float4() : x(0), y(0), z(0), w(0) {} float4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {} };
struct int3 { int x, y, z; int3(int a, int b, int c) : x(a), y(b), z(c) {} };
struct int2;

inline float3 operator+(float3 a, float3 b) { return float3(a.x + b.x, a.y + b.y, a.z + b.z); }
inline float3 operator-(float3 a, float3 b) { return float3(a.x - b.x, a.y - b.y, a.z - b.z); }
inline float3 operator-(float3 a) { return float3(-a.x, -a.y, -a.z); }
inline float3 operator*(float3 a, float s) { return float3(a.x * s, a.y * s, a.z * s); }
inline float3 operator*(float s, float3 a) { return float3(a.x * s, a.y * s, a.z * s); }
inline float3 operator*(float3 a, float3 b) { return float3(a.x * b.x, a.y * b.y, a.z * b.z); }
inline float3 operator+(float3 a, float s) { return float3(a.x + s, a.y + s, a.z + s); }
inline float3 operator-(float3 a, float s) { return float3(a.x - s, a.y - s, a.z - s); }
inline float3 operator/(float3 a, float s) { return float3(a.x / s, a.y / s, a.z / s); }
inline float sin(float x) { return std::sin(x); }
inline float cos(float x) { return std::cos(x); }
inline float exp(float x) { return std::exp(x); }
inline float sqrt(float x) { return std::sqrt(x); }
inline float pow(float a, float b) { return std::pow(a, b); }
inline float abs(float x) { return std::fabs(x); }
inline float floor(float x) { return std::floor(x); }
inline float frac(float x) { return x - std::floor(x); }
inline float min(float a, float b) { return a < b ? a : b; }
inline float max(float a, float b) { return a > b ? a : b; }
inline int clamp(int x, int a, int b) { return x < a ? a : (x > b ? b : x); }
template <class X, class A, class B> inline float clamp(X x0, A a0, B b0) { float x = (float)x0, a = (float)a0, b = (float)b0; return x < a ? a : (x > b ? b : x); }
inline float saturate(float x) { return x < 0 ? 0.0f : (x > 1 ? 1.0f : x); }
inline float step(float e, float x) { return x >= e ? 1.0f : 0.0f; }
inline float smoothstep(float a, float b, float x) { float t = saturate((x - a) / (b - a)); return t * t * (3 - 2 * t); }
inline float lerp(float a, float b, float t) { return a + (b - a) * t; }
inline float3 lerp(float3 a, float3 b, float t) { return a + (b - a) * t; }
inline uint firstbitlow(uint m) { uint i = 0; while (!((m >> i) & 1u)) i++; return i; }
struct int2 { int x, y; int2(int a, int b) : x(a), y(b) {} };
struct FParams { float4 SvPosition; };
inline float3 floor(float3 a) { return float3(std::floor(a.x), std::floor(a.y), std::floor(a.z)); }
inline float3 saturate(float3 a) { return float3(saturate(a.x), saturate(a.y), saturate(a.z)); }
inline float radians(float d) { return d * 3.14159265358979f / 180.0f; }
inline float dot(float3 a, float3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline float3 cross(float3 a, float3 b) { return float3(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x); }
inline float length(float3 a) { return std::sqrt(dot(a, a)); }
inline float3 normalize(float3 a) { return a / length(a); }
inline long long LOADS = 0;            // instrumentation: texture loads (count_cost)
struct Texture2D {
  const float* d = nullptr; int W = 0, Hh = 0, C = 3;   // C = 3: RGB per texel (the RT's alpha is not used) · 4: RGBA
  float4 Load(int3 c) const { LOADS++; const float* p = d + C * (c.y * W + c.x); return float4(p[0], p[1], p[2], C == 4 ? p[3] : 1.0f); }
};
}  // namespace H
