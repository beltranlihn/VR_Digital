struct FLand
{
  // Un bulto (heroe) del campo: MPC Lump<i>A = (cx, cy, sx, sy) cm . B = (yaw, H cm, apexU, apexV) . C = (rim2, rim3, ondulacion, familia + semilla)
  // Perfil (1 - e^2)^2: pendiente 0 en el borde -> se funde con el llano. bb = forma normalizada 0..1 (para el reparto de familias)
  float Lump(float2 P, int i, float Tt, out float bb)
  {
    bb = 0.0;
    float4 A = MaterialCollection0.Vectors[32 + 3 * i];
    float4 B = MaterialCollection0.Vectors[33 + 3 * i];
    float4 C = MaterialCollection0.Vectors[34 + 3 * i];
    float2 d = P - A.xy;
    float R = 1.45 * max(A.z, A.w);
    [branch] if (B.y <= 0.0 || dot(d, d) > R * R) { return 0.0; }
    float sn, cs;
    sincos(radians(B.x), sn, cs);
    float2 p = float2(cs * d.x + sn * d.y, -sn * d.x + cs * d.y) / max(A.zw, 1.0);
    float r2 = dot(p, p);
    float sd = frac(C.w);
    float ang = atan2(p.y, p.x);
    float rr = 1.0 + C.x * cos(2.0 * ang + 6.2831853 * sd) + C.y * cos(3.0 * ang + 2.1 + 10.68 * sd);
    float t0 = saturate(1.0 - 0.5 * r2);
    t0 *= t0;
    float2 w = p - B.zw * t0;
    float e2 = dot(w, w) / (rr * rr);
    float tt = saturate(1.0 - e2);
    bb = tt * tt;
    float und = 1.0 + C.z * tt * sin(6.2831853 * (1.3 * w.x + 0.7 * w.y) + 6.2831853 * sd + 6.2831853 * Tt / (27.0 + 20.0 * sd));
    return B.y * bb * und;
  }
  // Suma de los 10 bultos + el llano ondulado. W = peso de cada familia (x duna, y terciopelo A, z terciopelo B, w veta); arena = base
  // LumpG = (alto del llano cm, ruido de la transicion, ancho de la banda de fundido, -)
  float Land(float2 P, float Tt, out float4 W)
  {
    W = float4(0.0, 0.0, 0.0, 0.0);
    float4 G = MaterialCollection0.Vectors[62];
    float h = 0.0;
    [unroll] for (int i = 0; i < 10; i++)
    {
      float bb;
      h += Lump(P, i, Tt, bb);
      float f = floor(MaterialCollection0.Vectors[34 + 3 * i].w + 0.001);
      float wl = smoothstep(0.0, max(G.z, 0.01), bb);
      W = max(W, wl * float4(f == 0.0, f == 1.0, f == 2.0, f == 3.0));
    }
    float r = length(P);
    float pf = saturate((r - 900.0) / 2500.0);
    float u = sin(P.x * 0.0011 + 1.3 * sin(P.y * 0.0007 + 0.4)) * sin(P.y * 0.0016 - 0.9 + 0.8 * sin(P.x * 0.0005));
    h += G.x * pf * u;
    return h;
  }
};
