// MoteVS (M_AlmaLabMote_SC): particle() modo 4 "Flow" de shaders.js, pero sobre el CONTORNO de la ameba (pedido de Beltran,
// 2026-11-21): la direccion de cada mota (el flujo de siempre) se evalua con el MISMO shapeAt + place del cuerpo (anillos,
// hinchazon, temblor, estiramiento y gota del viaje) y el radio del flujo multiplica ese contorno. Comparte con el cuerpo los
// parametros Shape/ShapeB/VA/VA2/DynA/Audio/Vdir/Stretch/Lag/RipO0..7/RipA0..1 (mismos nombres; el BP empuja a los dos).
// Mas: LP, UV0 (esquina -1/+1, V invertida por el FBX), UV1 (x = indice exacto), Mote (size m, alpha, voice, spread),
// MoteB (ck, t, presencia, count), BillR/BillU (derecha/arriba de la cabeza en local, por metro). Salida: offset local; Fade.
// [AlmaShape.hlsl va pegado antes de esto]
struct MF {
  float h11(float n) { return frac(sin(n * 127.1 + 1.7) * 43758.5453); }
  float3 rotAxis(float3 v, float3 ax, float a) { float c = cos(a); float s = sin(a); return v * c + cross(ax, v) * s + ax * dot(ax, v) * (1.0 - c); }
};
MF M;
AlmaF F;
float2 cq = float2(UV0.x, 1.0 - UV0.y);
float fi = floor(UV1.x + 0.5);
float h1 = M.h11(fi + 0.13); float h2 = M.h11(fi * 1.7 + 3.1); float h3 = M.h11(fi * 2.3 + 7.7); float h4 = M.h11(fi * 3.1 + 1.9);
float3 dir = normalize(float3(h1 * 2.0 - 1.0, h2 * 2.0 - 1.0, h3 * 2.0 - 1.0) + float3(1e-4, 0.0, 0.0));
float ck = MoteB.x; float t = MoteB.y; float env = Audio.x;
float3 ax = normalize(float3(h3 * 2.0 - 1.0, h4 * 2.0 - 1.0, h1 * 2.0 - 1.0) + float3(0.0, 1e-3, 0.0));
float3 dd = M.rotAxis(dir, ax, ck * (0.3 + h3));
float rr = 1.08 + Mote.w * 0.5 * (0.5 + 0.5 * sin(ck * 0.4 * (0.5 + h4) + h1 * 6.28)) + env * Mote.z * 0.15 * h2;
float2 sh = F.shapeAt(dd, Shape, ShapeB, VA, VA2, DynA, Audio, F.W(Vdir.xyz), RipO0, RipO1, RipO2, RipO3, RipO4, RipO5, RipO6, RipO7, RipA0, RipA1, false);
float3 pw = F.place(dd, sh.x, DynA.w, F.W(Stretch.xyz), Stretch.w, F.W(Lag.xyz), Lag.w) * rr;
float s = (0.6 + 0.4 * sin(t * (0.5 + h3) + h4 * 20.0)) * (0.6 + 0.4 * Mote.z * env) * MoteB.z;
float on = fi < MoteB.w ? 1.0 : 0.0;
float sz = Mote.x * (0.6 + 0.8 * h3) * (1.0 + 0.4 * env * Mote.z) * on;
float3 pl = F.U(pw) * 50.0;
pl += (BillR.xyz * cq.x + BillU.xyz * cq.y) * sz;
Fade = float2(Mote.y * s * on, h4);
return pl - LP;
