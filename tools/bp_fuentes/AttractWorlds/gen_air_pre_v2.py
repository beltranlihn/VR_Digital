import json, os
# gen_air.py (2026-11-17) - materiales de la SEGUNDA ronda de Attracting (analisis Fable, AttractWorlds2/ANALISIS.md):
#   M_AttractAir_SC   el entorno de D/E/F. Una malla de suelo (SM_BreathValleyV2_SC, Part 0) y una esfera de cielo (Part 1)
#                     con el MISMO material: el cielo es analitico, asi el suelo lo refleja exacto y gratis.
#                     Style 0 D Contraluz: lomas de bruma que ruedan (WPO) + pozos de luz detras de la bruma por voz + camino de luz.
#                     Style 1 E Velos: tres velos de luz sobre el horizonte que se levantan y pliegan por voz + espejo de agua.
#                     Style 2 F Astro (entorno): el espejo y el cielo, con el resplandor del cuerpo (BodyGain).
#   M_AttractAstro_SC el cuerpo de F: 9 gotas metaball (raymarch, centros C0..C8 relativos al actor, w = radio).
# Las voces (9, hang) llegan empaquetadas: Ch0..2 = Shown, Fl0..2 = Flash, Fa0..2 = edad desde el ultimo toque (s, tope 8),
# Az0..2 = azimut de mundo de cada voz (grados, 0 = +X al frente, + = derecha).
os.chdir(os.path.dirname(os.path.abspath(__file__)))
NL = '\n'

def lin(h):
    h = h.lstrip('#')
    return tuple(round((int(h[i:i + 2], 16) / 255.0) ** 2.2, 4) for i in (0, 2, 4)) + (1.0,)

VOX = ['float S[9] = {Ch0.x, Ch0.y, Ch0.z, Ch0.w, Ch1.x, Ch1.y, Ch1.z, Ch1.w, Ch2.x};',
       'float Fv[9] = {Fl0.x, Fl0.y, Fl0.z, Fl0.w, Fl1.x, Fl1.y, Fl1.z, Fl1.w, Fl2.x};',
       'float Z[9] = {Az0.x, Az0.y, Az0.z, Az0.w, Az1.x, Az1.y, Az1.z, Az1.w, Az2.x};']
AGE = ['float A[9] = {Fa0.x, Fa0.y, Fa0.z, Fa0.w, Fa1.x, Fa1.y, Fa1.z, Fa1.w, Fa2.x};']

# Altura de las lomas (metros) en pp (metros desde el centro). Misma funcion en el vertice y en el pixel.
def hfunc(pp, out):
    return ['{',
            '  float rr = length(%s);' % pp,
            '  float az = degrees(atan2(%s.y, %s.x));' % (pp, pp),
            '  float n = sin(dot(%s, float2(0.0151, 0.0063)) + T * 0.052 + 1.3)' % pp,
            '          + sin(dot(%s, float2(-0.0089, 0.0172)) + T * 0.071 + 4.1)' % pp,
            '          + 0.6 * sin(dot(%s, float2(0.0243, -0.0121)) - T * 0.043 + 2.2)' % pp,
            '          + 0.5 * sin(dot(%s, float2(-0.0302, -0.0187)) + T * 0.089 + 0.7)' % pp,
            '          + 0.35 * sin(dot(%s, float2(0.0517, 0.0291)) + T * 0.113 + 5.3);' % pp,
            '  n = saturate(0.5 + n / 6.0); n = n * n * (3.0 - 2.0 * n);',
            '  float m = smoothstep(CalmR0, CalmR1, rr);',
            '  float Hr = lerp(HNear, HFar, smoothstep(60.0, 600.0, rr));',
            '  float lift = 1.0;',
            '  for (int i = 0; i < 9; i++) { float d = az - Z[i]; d -= 360.0 * round(d / 360.0); lift += Lift * S[i] * exp(-(d / WinDeg) * (d / WinDeg)); }',
            '  %s = m * Hr * n * lift * (1.0 - smoothstep(600.0, 640.0, rr));' % out,
            '}']

air_wpo = (['if (Part > 0.5 || Style > 0.5) return float3(0, 0, 0);'] + VOX
           + ['float2 p = LP.xy * 0.01;', 'float h = 0.0;'] + hfunc('p', 'h')
           + ['return float3(0, 0, h * 100.0);'])

# El aire: una funcion evaluada dos veces (vista y reflejo) con un bucle de 2 pasadas; Q[0] = vista, Q[1] = reflejo.
air_ps = (VOX + AGE + [
    'float pr = Prog; float cd = Coda;',
    'float3 zen = lerp(Zen0, Zen1, pr); float3 hor = lerp(Hor0, Hor1, pr); float3 gnd = lerp(Gnd0, Gnd1, pr);',
    'float3 V = normalize(WP - CP);',
    'float2 p = (WP.xy - OP.xy) * 0.01;',
    'float r = length(p);',
    'float azP = degrees(atan2(p.y, p.x));',
    'float3 N = float3(0, 0, 1);',
    'bool isG = Part < 0.5;',
    'if (isG && Style < 0.5) {',
    '  float h0 = 0.0, hx = 0.0, hy = 0.0; float2 px = p + float2(1.5, 0.0); float2 py = p + float2(0.0, 1.5);'] + hfunc('p', 'h0') + hfunc('px', 'hx') + hfunc('py', 'hy') + [
    '  N = normalize(float3(-(hx - h0) / 1.5, -(hy - h0) / 1.5, 1.0));',
    '}',
    'if (isG && Style > 0.5) {',
    '  float2 rd2 = p / max(r, 0.01);',
    '  float g = 0.0;',
    '  for (int i = 0; i < 9; i++) { float rp = r - A[i] * RingSpd; g += exp(-A[i] / RingTau) * sin(rp * RingK) * exp(-(rp / RingW) * (rp / RingW)) * (0.4 + Fv[i]); }',
    '  float2 sw = float2(sin(dot(p, float2(0.21, 0.08)) + T * 0.35), sin(dot(p, float2(-0.07, 0.17)) - T * 0.27));',
    '  N = normalize(float3(rd2 * g * RingAmp + sw * SwellAmp, 1.0));',
    '}',
    'float3 R = reflect(V, N); R.z = abs(R.z);',
    'float3 Q[2] = {float3(0, 0, 0), float3(0, 0, 0)};',
    'for (int ps = 0; ps < 2; ps++) {',
    '  float3 d = (ps == 0) ? V : R;',
    '  float sh = (ps == 0) ? 1.0 : ReflStretch;',
    '  float el = degrees(asin(clamp(d.z, -1.0, 1.0)));',
    '  float az = degrees(atan2(d.y, d.x));',
    '  float3 c = lerp(hor, zen, pow(saturate(el / SkyH), SkyPow));',
    '  c = lerp(gnd, c, smoothstep(-6.0, 0.4, el));',
    '  c += HorGlow * hor * exp(-abs(el) / 1.6) * (0.3 + pr);',
    # D: pozos de luz detras de la bruma
    '  for (int i = 0; i < 9; i++) {',
    '    float f = i / 8.0;',
    '    float da = az - Z[i]; da -= 360.0 * round(da / 360.0);',
    '    float wa = lerp(WellWLo, WellWHi, f) / lerp(1.0, 1.6, ps);',
    '    float de = el - lerp(WellElLo, WellElHi, f);',
    '    float ve = (de > 0.0) ? de / (WellH * sh) : de / (WellH * 0.4 * sh);',
    '    float lobe = exp(-(da / wa) * (da / wa) - ve * ve);',
    '    c += lerp(WellLo, WellHi, f) * lobe * (S[i] * Glow + Fv[i] * FlashGain);',
    '  }',
    # E: velos
    '  if (VeilGain > 0.0 && el > -0.5) {',
    '    float azr = radians(az); float elr = radians(max(el, 0.0));',
    '    for (int k = 0; k < 3; k++) {',
    '      float u = azr; float du = 1.0 + IdleFold * cos(1.5 * azr + 0.05 * T + 2.1 * k); float Hn = 0.0; float run = 0.0;',
    '      for (int jj = 0; jj < 3; jj++) {',
    '        int i = k * 3 + jj; float f = i / 8.0;',
    '        float da = radians(az - Z[i]); da -= 6.2831853 * round(da / 6.2831853);',
    '        float w = exp(-(da / VeilWin) * (da / VeilWin));',
    '        float a = (S[i] * FoldAmp + Fv[i] * FoldKick) * w;',
    '        float M = lerp(FoldMLo, FoldMHi, f);',
    '        float ph = M * azr + lerp(0.25, 0.9, f) * T + 1.7 * k + 0.9 * jj;',
    '        u += a * sin(ph) / M; du += a * cos(ph);',
    '        Hn += w * (S[i] * VeilHGain + Fv[i] * VeilHKick);',
    '        float rr = (abs(da) - A[i] * RunSpd) / RunW; run += Fv[i] * exp(-rr * rr);',
    '      }',
    '      float dens = 1.0 / (0.4 + sqrt(du * du + 0.03));',
    '      float H0 = (k == 0) ? VeilH0.x : ((k == 1) ? VeilH0.y : VeilH0.z);',
    '      float Hp = (k == 0) ? VeilHP.x : ((k == 1) ? VeilHP.y : VeilHP.z);',
    '      float H = radians(H0 + Hn + Hp * pr) * (1.0 + 0.12 * sin(2.0 * u + 0.1 * T + k));',
    '      H = lerp(H, 1.7, cd * cd);',
    '      float x = elr / max(H, 0.002);',
    '      float body = exp(-x * VeilFall) * (1.0 - smoothstep(0.55, 1.15, x));',
    '      float3 vc = (k == 0) ? VeilCol0 : ((k == 1) ? VeilCol1 : VeilCol2);',
    '      c += vc * body * (dens * VeilGain * (0.35 + pr) + run * RunGain);',
    '    }',
    '  }',
    # F: el resplandor del cuerpo
    '  if (BodyGain > 0.0) {',
    '    float3 bd = float3(cos(radians(BodyEl)) * cos(radians(BodyAz)), cos(radians(BodyEl)) * sin(radians(BodyAz)), sin(radians(BodyEl)));',
    '    float ca = saturate(dot(d, bd));',
    '    float bw = BodyW * (0.6 + pr) * lerp(1.0, 0.7, ps);',
    '    float fs = 0.0; for (int i = 0; i < 9; i++) fs += Fv[i];',
    '    c += BodyCol * exp((ca - 1.0) * (1.0 / (bw * bw)) * 3.0) * BodyGain * (0.15 + pr + 0.15 * fs);',
    '    float3 bdh = normalize(float3(bd.xy, 0.0)); float ch = saturate(dot(normalize(float3(d.xy, 0.0)), bdh));',
    '    c += BodyCol * 0.25 * BodyGain * pr * pow(ch, 6.0) * exp(-abs(el) / 4.0);',
    '  }',
    '  c *= lerp(0.55, 1.0, pr);',
    '  Q[ps] = c;',
    '}',
    'float3 air = Q[0];',
    'float3 col;',
    'if (!isG) { col = air; }',
    'else {',
    '  float dif = dot(N, normalize(float3(0.35, 0.0, 1.0))) * 0.5 + 0.5;',
    '  float3 base = gnd * lerp(0.55, 1.0, dif) * GroundLit;',
    '  float cosv = saturate(dot(-V, N));',
    '  float fres = Wet * (0.04 + 0.96 * pow(1.0 - cosv, 5.0));',
    '  col = lerp(base, Q[1], saturate(fres));',
    # camino de luz que viene hacia el usuario
    '  for (int i = 0; i < 9; i++) {',
    '    float f = i / 8.0;',
    '    float da = azP - Z[i]; da -= 360.0 * round(da / 360.0);',
    '    float pos = SheenFar * lerp(1.0, 0.45, f) - A[i] * SheenSpd;',
    '    float sr = (r - pos) / SheenW;',
    '    float wa = SheenWin * lerp(1.3, 0.7, f) * (0.25 + 0.75 * saturate(r / 60.0));',
    '    col += lerp(WellLo, WellHi, f) * SheenGain * exp(-A[i] / 2.2) * exp(-sr * sr) * exp(-(da / wa) * (da / wa)) * step(0.0, pos);',
    '  }',
    '  float dist = length(WP - CP) * 0.01;',
    '  float fs0 = FogStart * (1.0 - cd);',
    '  float fg = 1.0 - exp(-max(dist - fs0, 0.0) * FogDens * (1.0 + 6.0 * cd));',
    '  col = lerp(col, air, saturate(fg));',
    '}',
    'col = lerp(col, FullCol, cd * cd * smoothstep(0.6, 1.0, cd));',
    'float m = max(col.r, max(col.g, col.b));',
    'col /= max(1.0, m);',
    'float dn = frac(sin(dot(WP.xy + WP.z, float2(12.9898, 78.233))) * 43758.5453) - 0.5;',
    'return max(col + dn / 255.0, 0.0);'])

V9 = ['Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2', 'Az0', 'Az1', 'Az2']
VA = ['Fa0', 'Fa1', 'Fa2']
SC = [('Part', 0.0), ('Style', 0.0), ('Prog', 0.0), ('Coda', 0.0),
      ('CalmR0', 35.0), ('CalmR1', 150.0), ('HNear', 8.0), ('HFar', 60.0), ('Lift', 0.6), ('WinDeg', 30.0),
      ('SkyH', 38.0), ('SkyPow', 0.7), ('HorGlow', 0.35),
      ('WellWLo', 34.0), ('WellWHi', 16.0), ('WellElLo', 1.0), ('WellElHi', 4.0), ('WellH', 9.0), ('Glow', 0.9), ('FlashGain', 0.8),
      ('ReflStretch', 2.6), ('GroundLit', 1.0), ('Wet', 0.85), ('FogStart', 40.0), ('FogDens', 0.0035),
      ('SheenFar', 140.0), ('SheenSpd', 110.0), ('SheenW', 7.0), ('SheenWin', 7.0), ('SheenGain', 0.5),
      ('SwellAmp', 0.012), ('RingSpd', 3.0), ('RingTau', 2.5), ('RingK', 2.2), ('RingW', 2.5), ('RingAmp', 0.0),
      ('VeilGain', 0.0), ('IdleFold', 0.25), ('VeilWin', 0.9), ('FoldAmp', 1.6), ('FoldKick', 1.4), ('FoldMLo', 2.5), ('FoldMHi', 12.0),
      ('VeilHGain', 9.0), ('VeilHKick', 5.0), ('RunSpd', 0.7), ('RunW', 0.12), ('RunGain', 0.6), ('VeilFall', 1.6),
      ('BodyGain', 0.0), ('BodyAz', 0.0), ('BodyEl', 8.0), ('BodyW', 0.16)]
COLS = [('Zen0', lin('241C2E')), ('Hor0', lin('5E3F52')), ('Gnd0', lin('2B2130')),
        ('Zen1', lin('5A3F5E')), ('Hor1', lin('F0AA78')), ('Gnd1', lin('4A3346')),
        ('FullCol', lin('F7CF9C')), ('WellLo', lin('EA8A55')), ('WellHi', lin('FBE0B8')),
        ('VeilCol0', lin('D9706A')), ('VeilCol1', lin('F4AE6E')), ('VeilCol2', lin('FCE6C8')), ('BodyCol', lin('FBD9A6'))]
AIR = {
    'name': 'M_AttractAir_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': ([(p, 'vector', (0, 0, 0, 0)) for p in V9 + VA] + [('VeilH0', 'vector', (3.0, 2.2, 1.4, 0)), ('VeilHP', 'vector', (14.0, 9.0, 5.0, 0))]
               + [(n, 'vector', c) for n, c in COLS] + [(n, 'scalar', v) for n, v in SC]),
    'helpers': [('H_LP', 'MaterialExpressionLocalPosition'), ('H_WP', 'MaterialExpressionWorldPosition'),
                ('H_OP', 'MaterialExpressionObjectPositionWS'), ('H_CP', 'MaterialExpressionCameraPositionWS'), ('H_T', 'MaterialExpressionTime')],
    'customs': [
        {'desc': 'AirW', 'otype': 'CMOT_Float3', 'out': 'MP_WorldPositionOffset', 'code': NL.join(air_wpo),
         'inputs': ['LP', 'T', 'Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2', 'Az0', 'Az1', 'Az2', 'Part', 'Style', 'CalmR0', 'CalmR1', 'HNear', 'HFar', 'Lift', 'WinDeg']},
        {'desc': 'AirE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(air_ps),
         'inputs': ['WP', 'CP', 'OP', 'T'] + V9 + VA + ['VeilH0', 'VeilHP'] + [n for n, _ in COLS] + [n for n, _ in SC]}],
    'map': {'LP': 'H_LP', 'WP': 'H_WP', 'OP': 'H_OP', 'CP': 'H_CP', 'T': 'H_T'},
    'vec4': V9 + VA + ['VeilH0', 'VeilHP'],
}

# ---------- F: el cuerpo (raymarch de 9 gotas, base M_BreathBlob_SC) ----------
astro = ['float3 ro = CP - OP;', 'float3 rd = normalize(WP - CP);',
         'float pixA = max(length(fwidth(rd)), 0.00001);',
         'float4 C[9] = {C0, C1, C2, C3, C4, C5, C6, C7, C8};',
         'float Fv[9] = {Fl0.x, Fl0.y, Fl0.z, Fl0.w, Fl1.x, Fl1.y, Fl1.z, Fl1.w, Fl2.x};',
         'float bR = 0.0;',
         'for (int j = 0; j < 9; j++) bR = max(bR, length(C[j].xyz) + C[j].w);',
         'float bRad = bR + Smth;',
         'float bb = dot(ro, rd); float cc = dot(ro, ro) - bRad * bRad; float disc = bb * bb - cc;',
         'if (disc < 0.0) { Op = 0.0; return float3(0, 0, 0); }',
         'float sq = sqrt(disc); float t = max(-bb - sq, 0.0); float maxT = -bb + sq;',
         'float eps = 0.6; float hit = 0.0; float3 pos = ro; float minR = 100000.0; float3 bpos = ro;',
         'for (int i = 0; i < 48; i++) {',
         '  pos = ro + rd * t; float res = 100000.0;',
         '  for (int j = 0; j < 9; j++) { float ds = length(pos - C[j].xyz) - C[j].w; float h = saturate(0.5 + 0.5 * (res - ds) / Smth); res = lerp(res, ds, h) - Smth * h * (1.0 - h); }',
         '  float rr = (res - eps) / max(t * pixA, 0.0001);',
         '  if (rr < minR) { minR = rr; bpos = pos; }',
         '  if (res < eps) { hit = 1.0; break; }',
         '  t += max(res, eps); if (t > maxT) break;',
         '}',
         'float cov = (hit > 0.5) ? 1.0 : 1.0 - smoothstep(0.0, EdgeAA, minR);',
         'if (cov < 0.002) { Op = 0.0; return float3(0, 0, 0); }',
         'float3 np = (hit > 0.5) ? pos : bpos;',
         'float o = 1.5; float dc = 1e5, dx = 1e5, dy = 1e5, dz = 1e5; float wsum = 0.0001; float fl = 0.0;',
         'for (int j = 0; j < 9; j++) {',
         '  float a0 = length(np - C[j].xyz) - C[j].w; float h0 = saturate(0.5 + 0.5 * (dc - a0) / Smth); dc = lerp(dc, a0, h0) - Smth * h0 * (1.0 - h0);',
         '  float a1 = length(np + float3(o, 0, 0) - C[j].xyz) - C[j].w; float h1 = saturate(0.5 + 0.5 * (dx - a1) / Smth); dx = lerp(dx, a1, h1) - Smth * h1 * (1.0 - h1);',
         '  float a2 = length(np + float3(0, o, 0) - C[j].xyz) - C[j].w; float h2 = saturate(0.5 + 0.5 * (dy - a2) / Smth); dy = lerp(dy, a2, h2) - Smth * h2 * (1.0 - h2);',
         '  float a3 = length(np + float3(0, 0, o) - C[j].xyz) - C[j].w; float h3 = saturate(0.5 + 0.5 * (dz - a3) / Smth); dz = lerp(dz, a3, h3) - Smth * h3 * (1.0 - h3);',
         '  float wj = exp(-max(a0, 0.0) / max(C[j].w * 0.5, 1.0)); wsum += wj; fl += wj * Fv[j];',
         '}',
         'float3 nrm = normalize(float3(dx - dc, dy - dc, dz - dc) + 0.00001);',
         'float3 q = np * FlowScale;',
         'float3 fw = float3(sin(q.y * 1.3 + T * 0.35 + 1.7 * sin(q.z * 0.8 - T * 0.2)), sin(q.z * 1.1 - T * 0.25 + 1.7 * sin(q.x * 1.2 + T * 0.3)), sin(q.x * 0.9 + T * 0.45 + 1.7 * sin(q.y - T * 0.15)));',
         'nrm = normalize(nrm + FlowAmt * fw);',
         'fl /= wsum;',
         'float lt = saturate(dot(nrm, normalize(float3(-0.6, 0.0, 0.8))) * 0.5 + 0.5);',
         'float rim = pow(1.0 - saturate(dot(nrm, -rd)), 3.0);',
         'float3 col = lerp(ColorShadow, ColorLight, lt * lt) * (0.5 + 0.35 * Prog) + ColorLight * (rim * RimGain + fl * FlashGain);',
         'col = lerp(col, ColorLight * 1.08, Coda * Coda);',
         'Op = cov * (1.0 - 0.85 * Coda * Coda);',
         'float m = max(col.r, max(col.g, col.b));',
         'return col / max(1.0, m);']
ASTRO = {
    'name': 'M_AttractAstro_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Translucent', 'twoSided': False, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': ([(p, 'vector', (0, 0, 0, 0)) for p in ['C%d' % i for i in range(9)] + ['Fl0', 'Fl1', 'Fl2']]
               + [('ColorShadow', 'vector', lin('8E4F5E')), ('ColorLight', 'vector', lin('F6D2B0'))]
               + [(n, 'scalar', v) for n, v in [('Smth', 28.0), ('EdgeAA', 1.5), ('FlowScale', 0.02), ('FlowAmt', 0.35), ('RimGain', 0.35),
                                                ('FlashGain', 0.6), ('Prog', 0.0), ('Coda', 0.0)]]),
    'helpers': [('H_WP', 'MaterialExpressionWorldPosition'), ('H_OP', 'MaterialExpressionObjectPositionWS'),
                ('H_CP', 'MaterialExpressionCameraPositionWS'), ('H_T', 'MaterialExpressionTime')],
    'customs': [
        {'desc': 'AstroE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(astro),
         'extra': [('Op', 'CMOT_Float1', 'MP_Opacity')],
         'inputs': ['WP', 'OP', 'CP', 'T'] + ['C%d' % i for i in range(9)] + ['Fl0', 'Fl1', 'Fl2', 'ColorShadow', 'ColorLight',
                                                                               'Smth', 'EdgeAA', 'FlowScale', 'FlowAmt', 'RimGain', 'FlashGain', 'Prog', 'Coda']}],
    'map': {'WP': 'H_WP', 'OP': 'H_OP', 'CP': 'H_CP', 'T': 'H_T'},
    'vec4': ['C%d' % i for i in range(9)] + ['Fl0', 'Fl1', 'Fl2'],
}

for spec in (AIR, ASTRO):
    json.dump(spec, open('spec_' + spec['name'] + '.json', 'w', encoding='utf-8'))
    print(spec['name'], 'spec ok', len(spec['params']), 'params', [len(c['inputs']) for c in spec['customs']], 'inputs')

# ---------- G: Skyspace (la sorpresa; 11-17) ----------
# Un recinto: una esfera de ~6 m alrededor del usuario (la boveda), unlit opaca vista desde adentro. Cada voz abre una apertura de
# borde de cuchillo (Turrell) en su azimut de mundo; el ding es el oculo del cenit. Por la apertura se ve un cielo indigo que parece
# pintado; la luz que entra baña la pared opuesta y el piso; cada nota manda una onda de luz que corre por la boveda. En la coda las
# aperturas crecen hasta disolver la boveda en el campo ambar.
sky_ps = VOX + AGE + [
    'float pr = Prog; float cd = Coda;',
    'float3 n = normalize(WP - OP);',
    'float3 V = normalize(WP - CP);',
    'float aa = degrees(length(fwidth(n))) * 0.75 + 0.03;',
    'float th = degrees(acos(clamp(n.z, -1.0, 1.0)));',
    'float ph = degrees(atan2(n.y, n.x));',
    'float el = 90.0 - th;',
    # el contorno del oculo: base + un lobulo por voz en su azimut (la melodia es la silueta)
    'float rOc = OcR0 + OcProg * pr; float hS = 0.0; float3 wave = float3(0, 0, 0);',
    'for (int i = 0; i < 9; i++) {',
    '  float f = (i == 0) ? 0.5 : (i - 1) / 7.0;',
    '  float d = ph - Z[i]; d -= 360.0 * round(d / 360.0);',
    '  float w = exp(-(d / LobeW) * (d / LobeW));',
    '  float k = (i == 0) ? 0.35 : 1.0;',
    '  rOc += (OcDing * ((i == 0) ? S[i] + 0.5 * Fv[i] : 0.0)) + k * w * (S[i] * LobeGain + Fv[i] * LobeKick);',
    '  hS += w * (S[i] * SlitGain + Fv[i] * SlitKick);',
    '  float3 vc = lerp(VoiceLo, VoiceHi, f);',
    '  float tw = A[i] * WaveSpd;',
    '  float x = (th - tw) / WaveW;',
    '  wave += vc * exp(-A[i] / WaveTau) * exp(-x * x) * exp(-(d / WaveWin) * (d / WaveWin)) * (0.3 + Fv[i] + 0.4 * S[i]);',
    '}',
    'rOc += 200.0 * cd * cd * cd;',
    'float hSl = max(SlitMax * smoothstep(SlitFrom, 1.0, pr) + hS * smoothstep(SlitFrom * 0.5, SlitFrom, pr), 0.0) + 120.0 * cd * cd * cd;',
    'float mOc = 1.0 - smoothstep(rOc - aa, rOc + aa, th);',
    'float mSl = (1.0 - smoothstep(hSl - aa, hSl + aa, el)) * smoothstep(-aa, aa, el) * step(0.001, hSl);',
    'float open = max(mOc, mSl);',
    # el cielo (vista): cobalto arriba, banda de amanecer en el horizonte
    'float elv = degrees(asin(clamp(V.z, -1.0, 1.0)));',
    'float g = pow(saturate(elv / 75.0), 0.6);',
    'float3 zen = lerp(SkyZen0, SkyZen1, pr); float3 hor = lerp(SkyHor0, SkyHor1, pr);',
    'float3 sky = lerp(hor, zen, g);',
    'sky += DawnCol * exp(-max(elv, 0.0) / DawnW) * pr * DawnGain;',
    # la pared: penumbra tibia; la luz del oculo baja por la pared y dibuja su forma en el piso
    'float ocA = 1.0 - cos(radians(min(rOc, 90.0)));',
    'float slA = sin(radians(min(hSl, 60.0)));',
    'float down = saturate(-n.z);',
    'float nad = 180.0 - th;',
    'float pool = (1.0 - smoothstep(rOc * PoolScale - 1.5, rOc * PoolScale + 1.5, nad)) * step(0.0, -n.z);',
    'float3 skyLight = lerp(zen, hor, 0.3);',
    'float3 wall = WallDark * (1.0 + Breathe * sin(T * 0.21) * sin(T * 0.13 + 1.0));',
    'wall += WallLit * (ocA * OcLight * (0.35 + 0.65 * down) + slA * SlitLight * exp(-abs(el) / 25.0));',
    'wall += skyLight * ocA * WallSky;',
    'wall += lerp(WallLit, skyLight, 0.4) * pool * PoolGain * (0.4 + ocA * 3.0);',
    'wall *= lerp(1.0, FloorDim, smoothstep(-0.02, -0.3, n.z));',
    'wall += wave * WaveGain * (1.0 - open);',
    'float3 col = lerp(wall, sky, open);',
    'col = lerp(col, FullCol, smoothstep(0.6, 1.0, cd));',
    'float mx = max(col.r, max(col.g, col.b));',
    'col /= max(1.0, mx);',
    'float dn = frac(sin(dot(WP.xy + WP.z, float2(12.9898, 78.233))) * 43758.5453) - 0.5;',
    'return max(col + dn / 255.0, 0.0);']
SKYC = [('VoiceLo', lin('F2A065')), ('VoiceHi', lin('FBE2C2')), ('SkyHor0', lin('2A2A66')), ('SkyZen0', lin('0D1238')),
        ('SkyHor1', lin('6E86D6')), ('SkyZen1', lin('1F43B8')), ('DawnCol', lin('F4A27C')), ('WallDark', lin('1E171D')),
        ('WallLit', lin('D9B49A')), ('FullCol', lin('F7CF9C'))]
SKYS = [('Prog', 0.0), ('Coda', 0.0), ('OcR0', 1.2), ('OcProg', 4.0), ('OcDing', 7.0), ('LobeW', 30.0), ('LobeGain', 9.0), ('LobeKick', 2.5),
        ('SlitMax', 7.0), ('SlitFrom', 0.35), ('SlitGain', 3.0), ('SlitKick', 1.0), ('DawnW', 7.0), ('DawnGain', 0.9),
        ('OcLight', 2.6), ('SlitLight', 0.9), ('WallSky', 0.5), ('PoolScale', 0.8), ('PoolGain', 0.55), ('FloorDim', 0.7),
        ('WaveSpd', 70.0), ('WaveW', 9.0), ('WaveWin', 38.0), ('WaveTau', 1.8), ('WaveGain', 0.45), ('Breathe', 0.06)]
SKY = {
    'name': 'M_AttractSkyspace_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': ([(p, 'vector', (0, 0, 0, 0)) for p in V9 + VA] + [(n, 'vector', c) for n, c in SKYC] + [(n, 'scalar', v) for n, v in SKYS]),
    'helpers': [('H_WP', 'MaterialExpressionWorldPosition'), ('H_OP', 'MaterialExpressionObjectPositionWS'),
                ('H_CP', 'MaterialExpressionCameraPositionWS'), ('H_T', 'MaterialExpressionTime')],
    'customs': [{'desc': 'SkyspaceE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(sky_ps),
                 'inputs': ['WP', 'OP', 'CP', 'T'] + V9 + VA + [n for n, _ in SKYC] + [n for n, _ in SKYS]}],
    'map': {'WP': 'H_WP', 'OP': 'H_OP', 'CP': 'H_CP', 'T': 'H_T'},
    'vec4': V9 + VA,
}
json.dump(SKY, open('spec_' + SKY['name'] + '.json', 'w', encoding='utf-8'))
print(SKY['name'], 'spec ok', len(SKY['params']), 'params')
