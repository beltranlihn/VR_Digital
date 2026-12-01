// AlmaShape.hlsl - comun a AlmaWPO y AlmaNrm (M_AlmaLab_SC). Traduccion 1:1 de shapeAt() rama m == 1 y place() de
// web/alma-lab/shaders.js. Todo se calcula en las coordenadas de objeto DEL WEB (x derecha, y arriba, z hacia atras):
// W() pasa del local de Unreal (X adelante, Y derecha, Z arriba) al web, U() vuelve. Los vectores que manda el BP vienen
// en local de Unreal. Sin bucles de tope variable (gotcha 399): los 8 anillos van desenrollados.
// Entradas del Custom: LP (local position), Shape, ShapeB, VA, VA2, DynA, Audio, Vdir, Vup, Stretch, Lag, RipO0..7, RipA0, RipA1
struct AlmaF {
  float3 W(float3 v) { return float3(v.y, v.z, -v.x); }
  float3 U(float3 w) { return float3(-w.z, w.x, w.y); }
  float acosF(float x) {   // |error| < 7e-5 rad
    float a = abs(x);
    float r = sqrt(max(1.0 - a, 0.0)) * (1.5707288 + a * (-0.2121144 + a * (0.0742610 - 0.0187293 * a)));
    return x >= 0.0 ? r : 3.14159265 - r;
  }
  float waves6(float3 p, float f, float t, float s) {
    float w = sin(dot(p, float3( 0.802, 0.444, 0.400)) * f        + t        + s * 1.3);
    w      += sin(dot(p, float3(-0.320, 0.866, 0.384)) * f * 1.37 - t * 0.83 + s * 2.1);
    w      += sin(dot(p, float3( 0.269,-0.358, 0.894)) * f * 0.73 + t * 1.19 + s * 0.7);
    w      += sin(dot(p, float3(-0.707,-0.164, 0.688)) * f * 1.61 - t * 0.61 + s * 3.3);
    w      += sin(dot(p, float3( 0.577, 0.577,-0.577)) * f * 2.11 + t * 1.43 + s * 1.9);
    w      += sin(dot(p, float3(-0.110,-0.770,-0.628)) * f * 0.89 - t * 0.97 + s * 2.7);
    return w * 0.3333;
  }
  // un anillo: A = amplitud ya calculada en el BP (str*react*decaimiento*corte), o = origen (web), fr = frente (rad)
  float ring(float3 p, float4 O, float A, float invW) {
    float s = 0.0;
    if (A > 0.0) {
      float x = (acosF(clamp(dot(p, W(O.xyz)), -1.0, 1.0)) - O.w) * invW;
      if (abs(x) < 3.0) s = A * exp(-x * x) * cos(x * 2.2);
    }
    return s;
  }
  // x = desplazamiento radial (fraccion del radio), y = senal de voz (los anillos)
  // det = false (literal): sin la octava de detalle (lo usan las motas); el compilador elimina esa rama
  float2 shapeAt(float3 p, float4 Shape, float4 ShapeB, float4 VA, float4 VA2, float4 DynA, float4 Audio, float3 V,
                 float4 R0, float4 R1, float4 R2, float4 R3, float4 R4, float4 R5, float4 R6, float4 R7, float4 A0, float4 A1, bool det) {
    float t = DynA.x;
    float cv = dot(p, V);
    float env = Audio.x;
    float fr = max(cv, 0.0); fr *= fr;
    float3 q = p + Shape.w * sin(p.yzx * 2.1 + float3(t * 0.7, t * 0.53, t * 0.61));
    float base = waves6(q, Shape.y, t, ShapeB.x);
    if (det) base += Shape.z * waves6(q * 2.3 + 1.7, Shape.y, t * 1.6, ShapeB.x + 5.0);
    float d = base * Shape.x * (1.0 + DynA.z);
    if (DynA.z > 0.0001) d += DynA.z * 0.03 * waves6(p * 3.1, Shape.y, t * 3.0, 9.0);
    // en silencio (las 8 amplitudes en 0 y sin envolvente) no se calcula nada de la voz: rama UNIFORME (igual para todos los vertices)
    float rp = 0.0;
    if (dot(A0, A0) + dot(A1, A1) > 0.0) {
      rp = ring(p, R0, A0.x, VA.y) + ring(p, R1, A0.y, VA.y) + ring(p, R2, A0.z, VA.y) + ring(p, R3, A0.w, VA.y)
         + ring(p, R4, A1.x, VA.y) + ring(p, R5, A1.y, VA.y) + ring(p, R6, A1.z, VA.y) + ring(p, R7, A1.w, VA.y);
      d += VA.x * rp;
    }
    if (env > 0.0001) d += env * (VA.z * (0.2 + 0.8 * fr) + VA.w);
    if (VA2.x * Audio.w > 0.00001) {
      float a = acosF(clamp(cv, -1.0, 1.0));
      d += VA2.x * Audio.w * sin(a * VA2.y - DynA.y * 9.0) * (1.0 - smoothstep(0.2, 1.3, a));
    }
    return float2(d, rp);
  }
  // place(): estiramiento con volumen constante, aplanado y gota. S/Lg en web, k = S.w, lag = Lg.w
  // quieta (k = 0, lag = 0, aplanado 1) place() es la identidad: las tres ramas son UNIFORMES y dan el mismo resultado exacto
  float3 place(float3 p, float d, float fz, float3 S, float k, float3 Lg, float lag) {
    float3 q = p * (1.0 + d);
    if (fz != 1.0) {
      fz = max(fz, 0.05);
      float rf = rsqrt(fz);
      q = float3(q.x * rf, q.y * fz, q.z * rf);
    }
    if (k != 0.0) {
      float al = dot(q, S);
      q = (q - S * al) * rsqrt(max(1.0 + k, 0.1)) + S * al * (1.0 + k);
    }
    if (lag > 0.0) {
      float back = max(-dot(p, Lg), 0.0);
      q -= Lg * back * back * lag;
    }
    return q;
  }
};
