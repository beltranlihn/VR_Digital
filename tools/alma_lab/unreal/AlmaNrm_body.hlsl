// AlmaNrm: normal deformada (local de Unreal, sin normalizar al final del Transform) + Voice (los anillos en p)
// vs_body de shaders.js: shapeAt en p y en dos vecinos a e = 0,012 sobre la esfera, place() de los tres, producto cruz.
AlmaF F;
float3 p = F.W(normalize(LP));
float3 V = F.W(Vdir.xyz);
float3 S = F.W(Stretch.xyz);
float3 Lg = F.W(Lag.xyz);
float3 t1 = cross(p, float3(0.0, 1.0, 0.0));
t1 = dot(t1, t1) < 1e-4 ? cross(p, float3(1.0, 0.0, 0.0)) : t1;
t1 = normalize(t1);
float3 t2 = cross(p, t1);
float e = 0.012;
float3 pb = normalize(p + t1 * e);
float3 pc = normalize(p + t2 * e);
float2 fa = F.shapeAt(p, Shape, ShapeB, VA, VA2, DynA, Audio, V, RipO0, RipO1, RipO2, RipO3, RipO4, RipO5, RipO6, RipO7, RipA0, RipA1, true);
float2 fb = F.shapeAt(pb, Shape, ShapeB, VA, VA2, DynA, Audio, V, RipO0, RipO1, RipO2, RipO3, RipO4, RipO5, RipO6, RipO7, RipA0, RipA1, true);
float2 fc = F.shapeAt(pc, Shape, ShapeB, VA, VA2, DynA, Audio, V, RipO0, RipO1, RipO2, RipO3, RipO4, RipO5, RipO6, RipO7, RipA0, RipA1, true);
float3 a = F.place(p, fa.x, DynA.w, S, Stretch.w, Lg, Lag.w);
float3 b = F.place(pb, fb.x, DynA.w, S, Stretch.w, Lg, Lag.w);
float3 c = F.place(pc, fc.x, DynA.w, S, Stretch.w, Lg, Lag.w);
float3 n = normalize(cross(b - a, c - a));
n = dot(n, a) < 0.0 ? -n : n;
n = normalize(lerp(n, p, VA2.z));   // matte.js normalSoft: la normal de sombreado se acerca a la de la esfera
Voice = fa.y;
return F.U(n);
