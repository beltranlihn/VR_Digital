// ElegAireVS (E8, Entorno Elegante) = BreathAirVS (Breath, 2026-09-28/29) + ESTELAS en la misma malla.
// Copia de M_BreathAir_SC: mismas trayectorias, mismo confort, mismas entradas 1-45 + Trail (46) + Trail2 (47).
//   Trail  = (TrailAmount 0..1 fraccion de quads que son estela, DotAmount 0..1 cuantos de los demas quedan como
//             puntito, TrailSec s de historia que dibuja la estela, TrailW cm de ancho)
//   Trail2 = (PlumeCurl cm de rizo de la pluma, TrailAlpha, CurlScale cm, TrailThin afinado al entrar a la boca)
// La estela = la trayectoria entre s - ds y s, ds = TrailSec * InRate|OutRate (largo proporcional a la velocidad;
// 0 si se sostiene el aire). El rizo usa la fase integrada Tout (AirT.y): se frena en las pausas. Sin estado, sin bucles.
struct EALib
{
    float3 PIn(float s, float u, float2 ab, float ph, float3 Mx, float3 Mg, float3 A0, float3 R0, float3 U0,
               float InTilt, float InNear, float InFar, float InSpreadH, float InSpreadV, float InAccel, float InSwirl,
               float InFocus, float FocusDist, float FocusTilt)
    {
        float ti = radians(InTilt);
        float3 Ai = cos(ti) * A0 - sin(ti) * U0;
        float3 Ui = cos(ti) * U0 + sin(ti) * A0;
        float d0 = InNear + (InFar - InNear) * pow(max(u, 1.0e-4), 0.8);
        float w = pow(max(s, 1.0e-4), InAccel);
        float sw = radians(InSwirl) * w * (2.0 * step(0.5, ph) - 1.0);
        float ca = cos(sw);
        float sa = sin(sw);
        float a2 = ab.x * ca - ab.y * sa;
        float b2 = ab.x * sa + ab.y * ca;
        float3 st = Mg + Ai * d0 + R0 * (d0 * tan(radians(InSpreadH)) * a2) + Ui * (d0 * tan(radians(InSpreadV)) * b2);
        float3 en = Mx + float3(ab.x, ab.y, 2.0 * u - 1.0);
        float tf = radians(FocusTilt);
        float3 fp = Mg + (cos(tf) * A0 - sin(tf) * U0) * FocusDist;
        float3 cp = 0.5 * (st + en) + (fp - 0.5 * (st + en)) * InFocus;
        float iw = 1.0 - w;
        return (iw * iw) * st + (2.0 * iw * w) * cp + (w * w) * en;
    }
    float3 POut(float s, float2 ab, float ph, float tout, float3 Mx, float3 Mg, float3 A0, float3 R0, float3 U0, float3 UpL,
                float OutTilt, float PlumeLen, float OutStart, float OutDecel, float OutSpread, float OutFlat, float Buoy, float Turb)
    {
        float to = radians(OutTilt);
        float3 Ao = cos(to) * A0 - sin(to) * U0;
        float3 Uo = cos(to) * U0 + sin(to) * A0;
        float kk = 1.0 - pow(max(1.0 - s, 1.0e-4), OutDecel);
        float x = OutStart + (PlumeLen - OutStart) * kk;
        float rad = 1.5 + x * tan(radians(OutSpread));
        float3 bs = Mx + (Mg - Mx) * smoothstep(0.0, 0.6, s);
        float tu = 6.2831853 * tout;
        float3 tb = Turb * s * float3(sin(3.0 * tu + 6.2831853 * ph), sin(2.0 * tu + 6.2831853 * frac(ph * 7.13 + 0.37)), sin(3.0 * tu + 6.2831853 * frac(ph * 13.7 + 0.71)));
        return bs + Ao * x + R0 * (rad * ab.x) + Uo * (rad * OutFlat * ab.y) + UpL * (Buoy * s * s) + tb;
    }
    float3 Curl(float3 p, float t)
    {
        return float3(sin(p.y + t) + 0.5 * sin(p.z * 1.37 + t * 0.71 + 2.1),
                      sin(p.z * 1.13 + t * 1.21 + 1.7) + 0.5 * sin(p.x * 1.51 + t * 0.83 + 0.4),
                      sin(p.x * 0.91 + t * 0.83 + 3.1) + 0.5 * sin(p.y * 1.29 + t * 1.07 + 5.2));
    }
};
EALib EA;
float isOut = step(0.5, Sc.x);
float e = Sa.x;
float u = Sa.y;
float2 ab = float2(Sb.x, 2.0 * Sb.y - 1.0);
float ph = Sc.y;
float3 Mx = MouthL;
float3 Mg = LagM;
float3 A0 = LagA;
float3 R0 = LagR;
float3 U0 = LagU;
// ---- estela o puntito (hash de las semillas; los puntitos sobrantes se apagan con DotAmount) ----
float hsh = frac(e * 17.31 + u * 7.13 + ph * 3.71 + Sb.x * 5.17 + Sb.y * 2.39);
float isTr = step(hsh, Trail.x) * step(1.0e-4, Trail.x);
float keep = lerp(step((hsh - Trail.x) / max(1.0 - Trail.x, 1.0e-4), Trail.y), 1.0, isTr);
float3 P = Mx;
float3 P2 = Mx;
float3 tg = A0;
float spd = 0.0;
float al = 0.0;
float sz = 0.0;
float mxd = MaxDeg;
[branch]
if (isOut < 0.5)
{
    float s = frac(e + AirT.x);
    P = EA.PIn(s, u, ab, ph, Mx, Mg, A0, R0, U0, InTilt, InNear, InFar, InSpreadH, InSpreadV, InAccel, InSwirl, InFocus, FocusDist, FocusTilt);
    float ds = min(Trail.z * AirE.z, 0.3) * isTr;
    P2 = EA.PIn(max(s - ds, 0.0), u, ab, ph, Mx, Mg, A0, R0, U0, InTilt, InNear, InFar, InSpreadH, InSpreadV, InAccel, InSwirl, InFocus, FocusDist, FocusTilt);
    float3 Pe = EA.PIn(min(s + 0.002, 1.0), u, ab, ph, Mx, Mg, A0, R0, U0, InTilt, InNear, InFar, InSpreadH, InSpreadV, InAccel, InSwirl, InFocus, FocusDist, FocusTilt);
    tg = (Pe - P) / 0.002;
    spd = AirE.z;
    al = InAlpha * smoothstep(0.0, 0.2, s) * AirE.x;
    sz = lerp(InSizeCm, Trail.w * (1.0 - Trail2.w * s * s), isTr);
}
[branch]
if (isOut > 0.5)
{
    float s = frac(e + AirT.y);
    P = EA.POut(s, ab, ph, AirT.y, Mx, Mg, A0, R0, U0, UpL, OutTilt, PlumeLen, OutStart, OutDecel, OutSpread, OutFlat, Buoy, Turb);
    float ds = min(Trail.z * AirE.w, 0.3) * isTr;
    float s2 = max(s - ds, 0.0);
    P2 = EA.POut(s2, ab, ph, AirT.y, Mx, Mg, A0, R0, U0, UpL, OutTilt, PlumeLen, OutStart, OutDecel, OutSpread, OutFlat, Buoy, Turb);
    float3 Pe = EA.POut(min(s + 0.002, 1.0), ab, ph, AirT.y, Mx, Mg, A0, R0, U0, UpL, OutTilt, PlumeLen, OutStart, OutDecel, OutSpread, OutFlat, Buoy, Turb);
    tg = (Pe - P) / 0.002;
    // rizo suave de la pluma (solo estelas): crece con s, fase = Tout integrado
    float cph = 6.2831853 * AirT.y;
    float cs = 1.0 / max(Trail2.z, 1.0);
    P += isTr * Trail2.x * s * EA.Curl(P * cs, cph);
    P2 += isTr * Trail2.x * s2 * EA.Curl(P2 * cs, cph);
    spd = AirE.w;
    float fr = saturate((AirT.z - s) / 0.08);
    al = OutAlpha * fr * smoothstep(0.02, 0.12, s) * (1.0 - smoothstep(0.5, 1.0, s)) * AirE.y;
    sz = lerp(OutSizeCm * (1.0 + OutGrow * s), Trail.w * (1.0 + s), isTr);
    mxd = MaxDegOut;
}
// ---- confort y tamano (igual que Breath; la estela usa el extremo mas cercano al ojo) ----
float3 Pm = lerp(P, 0.5 * (P + P2), isTr);
float3 D = P - CamL;
float dist = max(length(D), 1.0e-3);
float dist2 = max(length(P2 - CamL), 1.0e-3);
float dn = lerp(dist, min(dist, dist2), isTr);
float3 Dn = D / dist;
al = al * smoothstep(NearMin, NearFull, dn);
float se0 = sin(radians(ElevMax - ElevSoft));
float se1 = sin(radians(ElevMax));
al = al * (1.0 - smoothstep(se0, se1, Dn.z));
float tl = max(length(tg), 1.0e-4);
float om = degrees(spd * tl * length(cross(tg / tl, Dn)) / dist);
al = al * (1.0 - smoothstep(SpeedFade0, SpeedFade1, om));
al = al * AirT.w * keep;
float szn = dist * tan(radians(0.2));
float kq = saturate(sz / szn);
al = al * lerp(kq * kq, kq * Trail2.y, isTr);
float szw = clamp(sz, szn, dist * tan(radians(mxd)));
float hsz = 0.5 * szw * step(0.002, al);
// ---- sprite (puntito) o trazo estirado sobre la velocidad vista (estela), hacia la camara de este ojo ----
float3 f = normalize(CamL - Pm + float3(1.0e-4, 0.0, 0.0));
float3 rt = normalize(cross(float3(0.0, 0.0, 1.0), f) + float3(0.0, 1.0e-4, 0.0));
float3 up = cross(f, rt);
float3 v = P - P2;
v = v - f * dot(v, f);
float lv = min(length(v), 30.0);
float3 ax = (lv > 1.0e-3) ? v / max(length(v), 1.0e-4) : rt;
float3 pe = normalize(cross(f, ax) + float3(0.0, 0.0, 1.0e-5));
float2 c = Crn * 2.0 - 1.0;
float3 dstD = P + (rt * c.x + up * c.y) * hsz;
float3 dstT = Pm + ax * (c.x * (0.5 * lv + hsz)) + pe * (c.y * hsz);
float3 dst = lerp(dstD, dstT, isTr);
AirV = float4(c.x, c.y, al, isOut + 2.0 * isTr);
float3 offs = dst - LP;
if (!(dot(offs, offs) < 1.0e8)) { offs = float3(0.0, 0.0, 0.0); }
return offs;
