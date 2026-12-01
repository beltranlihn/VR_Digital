// AlmaPS: fs_body de shaders.js (rama m == 1) + matte.js (2026-11-21), Unlit Opaque -> Emissive. Lineal (el Quest codifica
// sRGB por hardware). Entradas: VI (normal mundo ya suavizada hacia la esfera en el vertex [normalSoft], voz), PL (posicion
// LOCAL del pixel, post-WPO), CamV, Pix, Shape, DynA, DynB (lift, rough, shadowLift, grain), Audio (env, velvet, -, high),
// Vdir (dir local, grainScale), Stretch, LightDir, Ramp, Surf, Surf2, cLight..cVoice
struct MT {
  // matteDiffuse (Oren-Nayar con luz envuelta) SIN acos/sin/tan: identidades exactas en [0, pi/2]:
  // sin(max(ti,tr)) = sqrt(1 - min(cl,cv)^2), tan(min(ti,tr)) = sqrt(1 - max(cl,cv)^2) / max(cl,cv)
  float diffuse(float3 N, float3 L, float3 V, float rough, float wrap) {
    float s2 = rough * rough;
    float A = 1.0 - 0.5 * s2 / (s2 + 0.33);
    float B = 0.45 * s2 / (s2 + 0.09);
    float nl = dot(N, L);
    float cl = saturate(nl);
    float cv = saturate(dot(N, V));
    float3 lp = L - N * nl;
    float3 vp = V - N * cv;
    float cphi = max(0.0, dot(normalize(lp + float3(1e-5, 0.0, 0.0)), normalize(vp + float3(1e-5, 0.0, 0.0))));
    float cmin = min(cl, cv);
    float cmax = max(cl, cv);
    float sn = sqrt(saturate(1.0 - cmin * cmin));
    float tn = min(sqrt(saturate(1.0 - cmax * cmax)) / max(cmax, 1e-4), 4.0);
    float on = A + B * cphi * sn * tn;
    float w = saturate((nl + wrap) / (1.0 + wrap));
    return saturate(w * on / (A + 0.25 * B));
  }
  float grain3(float3 p) {
    return sin(p.x + 1.7 * sin(p.y * 0.83)) * sin(p.y * 1.31 + 1.3 * sin(p.z * 0.71)) * sin(p.z * 1.13 + 1.1 * sin(p.x * 0.97));
  }
};
MT M;
float3 N = normalize(VI.xyz);
float3 L = LightDir.xyz;   // ya llega unitaria del BP
float3 Vv = normalize(CamV);
float env = Audio.x;
float dif = M.diffuse(N, L, Vv, DynB.y, LightDir.w);
float3 cSh = lerp(cShadow.rgb, cMid.rgb, DynB.z);
float3 c = lerp(cSh, cMid.rgb, smoothstep(0.0, Ramp.x, dif));
c = lerp(c, cLight.rgb, smoothstep(Ramp.x, 1.0, dif));
float tx = (dif - Ramp.y) / max(Ramp.z, 0.01);
c = lerp(c, cTerm.rgb, exp(-tx * tx) * Ramp.w);
// dv.x y la direccion sin deformar, reconstruidas desde la posicion local: se deshacen el estiramiento y el aplanado
float3 q = float3(PL.y, PL.z, -PL.x) / 50.0;
float3 S = float3(Stretch.y, Stretch.z, -Stretch.x);
float k = Stretch.w;
float al = dot(q, S);
q = (q - S * al) * sqrt(max(1.0 + k, 0.1)) + S * al / max(1.0 + k, 0.1);
float fz = max(DynA.w, 0.05);
float sf = sqrt(fz);
q = float3(q.x * sf, q.y / fz, q.z * sf);
float d = length(q) - 1.0;
float3 dir = q / max(length(q), 1e-4);
float dn = d / max(Shape.x * 1.6 + 0.02, 0.02);
c = lerp(c, cSh, saturate(-dn) * Surf.x * 0.55);
c = lerp(c, cLight.rgb, saturate(dn) * Surf.x * 0.2);
c = lerp(c, lerp(cAmbBot.rgb, cAmbTop.rgb, N.z * 0.5 + 0.5), Surf.w);
float3 H = normalize(L + Vv);
float hh = max(dot(N, H), 0.0); hh *= hh;
c = lerp(c, cLight.rgb, hh * hh * hh * Surf2.x);   // pow(x, 6) exacto con 3 productos
// grano fijo en la piel, se apaga con la distancia (no titila en VR)
float3 gp = dir * Vdir.w;
float gfade = 1.0 - smoothstep(0.35, 1.0, length(fwidth(gp)));
c *= 1.0 + DynB.w * M.grain3(gp) * gfade;
float3 Vd = float3(Vdir.y, Vdir.z, -Vdir.x);
float fr = max(dot(dir, Vd), 0.0); fr *= fr;
float vt = env * Surf2.z * (0.3 + 0.7 * fr) + max(VI.w, 0.0) * Surf2.z * 0.9;
c = lerp(c, cVoice.rgb, saturate(vt));
// borde de terciopelo: interpolado, nunca sumado
float r = pow(1.0 - saturate(dot(N, Vv)), Surf.y) * Surf.z * (1.0 + Surf2.w * env);
float lu = dot(c, float3(0.2126, 0.7152, 0.0722));
float3 velv = lerp(float3(lu, lu, lu), c, 0.6) * 1.12;
c = lerp(c, lerp(cRim.rgb, velv, Audio.y), saturate(r));
c = lerp(c, cLight.rgb, DynB.x);
float2 g = float2(0.7548776662, 0.5698402910);
float nz = frac(dot(Pix.xy, g)) + frac(dot(Pix.xy * 1.37 + 17.0, g)) - 1.0;
c = max(c, 0.0);
c += nz * Surf2.y / 255.0 * 2.2 * sqrt(c);   // pendiente del sRGB ~ c^0,545: sqrt basta para 1 LSB de ruido
return c;
