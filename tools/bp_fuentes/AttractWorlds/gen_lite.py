import json, os
# gen_lite.py (2026-11-17 noche) - M_AttractLite_SC: Contraluz V2 reescrito para el Quest como las etapas que andan a 72
# (valle de Breath, mar de Draw, membrana de Heart): TODO lo pesado en el VERTEX shader y pasado por VertexInterpolators;
# el pixel solo lee la trama de sal (una textura) y mezcla.
#   LiteW  (VS -> WPO)  las lomas (y el pliegue de la mitad baja del cielo)
#   LiteVS (VS)         V1 = suelo ya iluminado con reflejo, raiz y niebla (rgb) + (1 - niebla) | cielo: color del cielo, 0
#                       V2 = tinte de la trama (rgb) + revelado ; V3 = luz de los rieles sobre la linea (rgb) + cercania
#                       V4 = halo de los rieles (rgb)
#   LitePS (PS)         trama de sal (textura log-polar) x V2/V3/V4 + V1, coda, tope, dither
# Mismos parametros de voces que M_AttractAir_SC (Ch, Fl, Fa, Az, Fu, Ea, Eb, Rv, Prog, Coda): el director no cambia.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen_air import VOX, AGE, V2ARR, V9, VA, V2V, V2D, hfunc, lin, NL, COLS

lite_w = (['if (Part > 0.5) return float3(0, 0, max(WP.z, OP.z - SkyCut) - WP.z);'] + VOX
          + ['float2 p = LP.xy * 0.01;', 'float h = 0.0;'] + hfunc('p', 'h') + ['return float3(0, 0, h * 100.0);'])

SKY = [  # cielo en la direccion d (sh = estiramiento del reflejo, wdiv = afinado en azimut)
    '  float el = degrees(asin(clamp(d.z, -1.0, 1.0)));',
    '  float az = degrees(atan2(d.y, d.x));',
    '  float3 c = lerp(hor, zen, pow(saturate(el / SkyH), SkyPow));',
    '  c = lerp(gnd, c, smoothstep(-6.0, 0.4, el));',
    '  c += HorGlow * hor * exp(-abs(el) / 1.6) * (0.3 + pr);',
    '  for (int i = 0; i < 9; i++) {',
    '    float f = i / 8.0;',
    '    float da = az - Z[i]; da -= 360.0 * round(da / 360.0);',
    '    float wa = lerp(WellWLo, WellWHi, f) / wdiv;',
    '    if (abs(da) > 3.0 * wa) continue;',
    '    float de = el - lerp(WellElLo, WellElHi, f);',
    '    float ve = (de > 0.0) ? de / (WellH * sh) : de / (WellH * 0.4 * sh);',
    '    float wf = smoothstep(RailOut - 0.25, RailOut, U[i]) * exp(-max(U[i] - RailOut, 0.0) / 1.8);',
    '    float fl = 0.2 * Fv[i] + wf;',
    '    float xa = RailBack - EA[i]; float xb = RailBack - EB[i];',
    '    float br = ((xa > 0.0 && EA[i] < 90.0) ? (xa / 0.35) * exp(1.0 - xa / 0.35) : 0.0) + ((xb > 0.0 && EB[i] < 90.0) ? (xb / 0.35) * exp(1.0 - xb / 0.35) : 0.0);',
    '    float amp = S[i] * Glow + fl * FlashGain + br * EchoBreath;',
    '    if (amp < 0.003) continue;',
    '    c += lerp(WellLo, WellHi, f) * exp(-(da / wa) * (da / wa) - ve * ve) * amp;',
    '  }',
    '  c *= lerp(0.55, 1.0, pr);']

lite_vs = (VOX + AGE + V2ARR + [
    'float pr = Prog; float cd = Coda;',
    'float3 zen = lerp(Zen0, Zen1, pr); float3 hor = lerp(Hor0, Hor1, pr); float3 gnd = lerp(Gnd0, Gnd1, pr);',
    'V2o = float4(0, 0, 0, 0); V3o = float4(0, 0, 0, 0); V4o = float4(0, 0, 0, 0); V5o = float4(1, 0, 0, 0);',
    'if (Part > 0.5) {',
    '  float3 d = normalize(WP - CP); float sh = 1.0; float wdiv = 1.0;'] + SKY + [
    '  return float4(c, 0.0);',
    '}',
    'float3 lp = WP - OP;',
    'float2 p = lp.xy * 0.01;',
    'float r = length(p);',
    'float azP = degrees(atan2(p.y, p.x));',
    'float h0 = 0.0, hx = 0.0, hy = 0.0; float2 px = p + float2(1.5, 0.0); float2 py = p + float2(0.0, 1.5);']
    + hfunc('p', 'h0') + hfunc('px', 'hx') + hfunc('py', 'hy') + [
    'float3 N = normalize(float3(-(hx - h0) / 1.5, -(hy - h0) / 1.5, 1.0));',
    'float3 Pw = OP + float3(lp.xy, h0 * 100.0);',
    'float3 V = normalize(Pw - CP);',
    'float3 R = reflect(V, N); R.z = abs(R.z);',
    'float3 refl = float3(0, 0, 0);',
    '{ float3 d = R; float sh = ReflStretch; float wdiv = 1.6;'] + SKY + ['  refl = c;', '}',
    'float dif = dot(N, normalize(float3(0.35, 0.0, 1.0))) * 0.5 + 0.5;',
    'float3 base = gnd * lerp(0.55, 1.0, dif) * GroundLit;',
    'float fres = Wet * (0.04 + 0.96 * pow(1.0 - saturate(dot(-V, N)), 5.0));',
    'float3 lit = lerp(base, refl, saturate(fres));',
    # rieles y trama (cuanto se enciende cada lugar; la linea fina la pone el pixel)
    'float2 pw = p + LatWarp * r * float2(sin(azP * 0.0349 + 1.3), sin(azP * 0.0524 + 4.1));',
    'float lr = log(max(length(pw), 0.3) / RailR0);',
    'float LrBase = log(RailFar / RailR0);',
    'float rev = 0.0; float3 tint = float3(0, 0, 0); float3 railC = float3(0, 0, 0); float3 haloC = float3(0, 0, 0); float fsum = 0.0;',
    'for (int i = 0; i < 9; i++) {',
    '  float f = i / 8.0; fsum += Fv[i];',
    '  bool live = (RV[i] > 0.002) || (U[i] < RailOut + 6.0 * WakeTau) || (EA[i] < RailBack) || (EB[i] < RailBack);',
    '  if (!live) continue;',
    '  float3 wc = lerp(WellLo, WellHi, f);',
    '  float t = lr / (LrBase + log(lerp(1.0, 0.45, f)));',
    '  float on = step(0.0, t) * (1.0 - smoothstep(1.0, 1.15, t));',
    '  float da = azP - Z[i] - RailMeander * smoothstep(0.05, 0.35, t) * (sin(2.1 * lr + 1.7 * i) + 0.5 * sin(4.3 * lr + 2.9 * i));',
    '  da -= 360.0 * round(da / 360.0);',
    '  float x = saturate(U[i] / RailOut); float to = 1.0 - (1.0 - x) * (1.0 - x);',
    '  float xo = t - to;',
    '  float ho = ((xo > 0.0) ? exp(-(xo / PulseHead) * (xo / PulseHead)) : exp(xo / PulseTail)) * (1.0 - smoothstep(RailOut, RailOut + 0.3, U[i]));',
    '  float tp = U[i] - RailOut * (1.0 - sqrt(max(1.0 - min(t, 1.0), 0.0)));',
    '  float wk = step(0.0, tp) * exp(-tp / WakeTau);',
    '  float hi = 0.0;',
    '  for (int kk = 0; kk < 2; kk++) {',
    '    float eta = (kk == 0) ? EA[i] : EB[i];',
    '    float xi = t - eta / RailBack;',
    '    hi += ((xi < 0.0) ? exp(-(xi / PulseHead) * (xi / PulseHead)) : exp(-xi / PulseTail)) * step(eta, RailBack) * smoothstep(RailBack, RailBack - 0.3, eta);',
    '  }',
    '  float band = exp(-(da / RailBand) * (da / RailBand)) * on;',
    '  railC += wc * band * (RailLit * PulseGain * (ho + hi) + VeinGain * RV[i]);',
    '  haloC += wc * band * 0.18 * PulseGain * (ho + hi);',
    '  float w = (RevW0 + RevW1 * RV[i]) * lerp(1.0, 2.2, saturate(t));',
    '  float ev = exp(-(da / w) * (da / w)) * on * (RV[i] + WakeGain * wk + 0.6 * hi);',
    '  rev += ev; tint += wc * ev;',
    '}',
    'lit += lerp(WellLo, WellHi, 0.5) * exp(-(r / RootR) * (r / RootR)) * (RootGain * min(fsum, 1.5) + 0.15 * pr);',
    'float dist = length(Pw - CP) * 0.01;',
    'float fs0 = FogStart * (1.0 - cd);',
    'float fg = saturate(1.0 - exp(-max(dist - fs0, 0.0) * FogDens * (1.0 + 6.0 * cd)));',
    'float nearF = smoothstep(RootR * 0.6, RootR * 1.6, r) * (1.0 - smoothstep(LatRMax * 0.8, LatRMax, r));',
    'V2o = float4(tint / max(rev, 0.001), rev);',
    'V3o = float4(railC, nearF);',
    'V4o = float4(haloC, 0.0);',
    'V5o = float4(pw, lr * LatCells / (6.2831853 * LatStretch), 0.0);',
    'return float4(lerp(lit, refl, fg), 1.0 - fg);'])

lite_ps = [
    'float3 col = V1.rgb;',
    '[branch] if (Part < 0.5 && V1.a > 0.002 && V3.a > 0.001) {',
    '  float2 gl = float2(atan2(V5.y, V5.x) * LatCells / 6.2831853, V5.z);',
    '  float ed = Texture2DSample(LatTex, LatTexSampler, gl / 8.0).r;',
    '  float aaL = clamp(fwidth(ed), 0.004, 0.5);',
    '  float lineM = (1.0 - smoothstep(LatW - aaL, LatW + aaL, ed)) * saturate(2.0 * LatW / aaL);',
    '  float lineR = (1.0 - smoothstep(RailLineW - aaL, RailLineW + aaL, ed)) * saturate(2.0 * RailLineW / aaL);',
    '  float lhal = exp(-ed / LatHalo);',
    '  float2 gc = floor(gl * 0.5); float thr = frac(dot(gc, float2(0.7548777, 0.5698403)) + 0.13 * gc.x * gc.y * 0.01);',
    '  float cellOn = saturate((V2.a + LatAll * Prog * Prog - 0.45 * thr) / 0.25);',
    '  float3 lat = V2.rgb * cellOn * LatGain * (lineM + 0.25 * lhal) + V3.rgb * lineR + V4.rgb * lhal;',
    '  col = col * (1.0 - 0.5 * LatMatte * lineM) + lat * V3.a * V1.a;',
    '}',
    'col = lerp(col, FullCol, Coda * Coda * smoothstep(0.6, 1.0, Coda));',
    'float m = max(col.r, max(col.g, col.b));',
    'col /= max(1.0, m);',
    'float dn = frac(sin(dot(WP.xy + WP.z, float2(12.9898, 78.233))) * 43758.5453) - 0.5;',
    'return max(col + dn / 255.0, 0.0);']

SCN = [('Part', 0.0), ('Prog', 0.0), ('Coda', 0.0), ('CalmR0', 35.0), ('CalmR1', 150.0), ('HNear', 8.0), ('HFar', 60.0), ('Lift', 0.6),
       ('WinDeg', 30.0), ('SkyCut', 500.0), ('SkyH', 38.0), ('SkyPow', 0.7), ('HorGlow', 0.25), ('WellWLo', 34.0), ('WellWHi', 16.0),
       ('WellElLo', 1.0), ('WellElHi', 4.0), ('WellH', 9.0), ('Glow', 0.65), ('FlashGain', 0.8), ('EchoBreath', 0.6), ('ReflStretch', 2.6),
       ('GroundLit', 1.0), ('Wet', 0.85), ('FogStart', 40.0), ('FogDens', 0.0035), ('RailOut', 1.2), ('RailBack', 2.0), ('RailR0', 0.5),
       ('RailFar', 140.0), ('RailMeander', 5.0), ('PulseHead', 0.03), ('PulseTail', 0.12), ('PulseGain', 1.0), ('WakeTau', 3.0),
       ('WakeGain', 0.35), ('VeinGain', 0.12), ('RevW0', 3.0), ('RevW1', 8.0), ('RailBand', 3.5), ('RailLit', 1.8), ('RootR', 1.4),
       ('RootGain', 0.6), ('LatRMax', 120.0), ('LatCells', 72.0), ('LatStretch', 1.5), ('LatWarp', 0.02), ('LatW', 0.025),
       ('LatHalo', 0.2), ('RailLineW', 0.06), ('LatGain', 0.14), ('LatMatte', 0.25), ('LatAll', 0.25)]
LCOLS = [c for c in COLS if c[0] in ('Zen0', 'Hor0', 'Gnd0', 'Zen1', 'Hor1', 'Gnd1', 'FullCol', 'WellLo', 'WellHi')]
VS_IN = (['WP', 'OP', 'CP', 'T'] + V9 + VA + V2V + [n for n, _ in LCOLS if n != 'FullCol']
         + [n for n, _ in SCN if n not in ('LatW', 'LatHalo', 'RailLineW', 'LatGain', 'LatMatte', 'LatAll', 'SkyCut')])
LITE = {
    'name': 'M_AttractLite_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': ([('LatTex', 'texture', '/SC_Sequencer/Textures/T_SaltCells_SC.T_SaltCells_SC')]
               + [(p, 'vector', (0, 0, 0, 0)) for p in V9 + VA] + [(p, 'vector', V2D[p[:2]]) for p in V2V]
               + [(n, 'vector', c) for n, c in LCOLS] + [(n, 'scalar', v) for n, v in SCN]),
    'helpers': [('H_LP', 'MaterialExpressionLocalPosition'), ('H_WP', 'MaterialExpressionWorldPosition'),
                ('H_OP', 'MaterialExpressionObjectPositionWS'), ('H_CP', 'MaterialExpressionCameraPositionWS'), ('H_T', 'MaterialExpressionTime'),
                ('VI1', 'MaterialExpressionVertexInterpolator'), ('VI2', 'MaterialExpressionVertexInterpolator'),
                ('VI3', 'MaterialExpressionVertexInterpolator'), ('VI4', 'MaterialExpressionVertexInterpolator'), ('VI5', 'MaterialExpressionVertexInterpolator')],
    'customs': [
        {'desc': 'LiteW', 'otype': 'CMOT_Float3', 'out': 'MP_WorldPositionOffset', 'code': NL.join(lite_w),
         'inputs': ['LP', 'WP', 'OP', 'T', 'Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2', 'Az0', 'Az1', 'Az2', 'Part', 'CalmR0', 'CalmR1', 'HNear',
                    'HFar', 'Lift', 'WinDeg', 'SkyCut']},
        {'desc': 'LiteVS', 'otype': 'CMOT_Float4', 'out': None, 'code': NL.join(lite_vs),
         'extra': [('V2o', 'CMOT_Float4', None), ('V3o', 'CMOT_Float4', None), ('V4o', 'CMOT_Float4', None), ('V5o', 'CMOT_Float4', None)],
         'vi': [('', 'VI1'), ('V2o', 'VI2'), ('V3o', 'VI3'), ('V4o', 'VI4'), ('V5o', 'VI5')],
         'inputs': VS_IN},
        {'desc': 'LitePS', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(lite_ps),
         'inputs': ['WP', 'LatTex', 'V1', 'V2', 'V3', 'V4', 'V5', 'Part', 'Prog', 'Coda', 'FullCol', 'LatCells',
                    'LatW', 'LatHalo', 'RailLineW', 'LatGain', 'LatMatte', 'LatAll']}],
    'map': {'LP': 'H_LP', 'WP': 'H_WP', 'OP': 'H_OP', 'CP': 'H_CP', 'T': 'H_T', 'V1': 'VI1', 'V2': 'VI2', 'V3': 'VI3', 'V4': 'VI4', 'V5': 'VI5'},
    'vec4': V9 + VA + V2V,
}
json.dump(LITE, open('spec_' + LITE['name'] + '.json', 'w', encoding='utf-8'))
print(LITE['name'], 'spec ok', len(LITE['params']), 'params', [len(c['inputs']) for c in LITE['customs']])
