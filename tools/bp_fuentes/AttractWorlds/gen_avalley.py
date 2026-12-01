import json, os
# gen_avalley.py (2026-11-17 noche) - M_AttractValley_SC = copia de M_BreathValley_SC (las lomas, la luz y la niebla de Breath
# tal cual, que ya andan a 72 y se ven bien) + dos Custom nuevos:
#   AttractRailVS (VERTEX) -> 3 VertexInterpolators: cuanto se enciende la trama y los rieles en cada esquina (como en V3)
#   AttractAddPS  (PIXEL)  recibe el color terminado de ValleyPS (Base) y suma: los pozos de luz de las notas que suenan
#     (en el cielo, y su reflejo en el suelo con la normal de Breath), la linea fina de la trama de sal (textura) y los
#     rieles, apagados por la niebla; la coda hacia el ambar. Los pozos: amplitud por voz calculada en el BP (WA0..2), direccion
#     fija (WX/WY = cos/sin del azimut de cada voz): por pixel solo un producto punto y un exp por voz que suena.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen_air import VOX, V2ARR, lin, NL

rail_vs = (VOX + V2ARR + [
    'V3o = float4(0, 0, 0, 0); V5o = float4(1, 0, 0, 0);',
    'if (DbgCut > 4.5) return float4(0, 0, 0, 0);',
    'if (Part > 0.5) return float4(0, 0, 0, 0);',
    'float2 p = LP.xy * 0.01;',
    'float r = length(p);',
    'if (r > LatRMax * 1.05) return float4(0, 0, 0, 0);',
    'float azP = degrees(atan2(p.y, p.x));',
    'float2 pw = p + LatWarp * r * float2(sin(azP * 0.0349 + 1.3), sin(azP * 0.0524 + 4.1));',
    'float lr = log(max(length(pw), 0.3) / RailR0);',
    'float LrBase = log(RailFar / RailR0);',
    'float rev = 0.0; float3 tint = float3(0, 0, 0); float3 railC = float3(0, 0, 0);',
    '[unroll] for (int i = 0; i < 9; i++) {',
    '  float f = i / 8.0;',
    '  bool live = (RV[i] > 0.002) || (U[i] < RailOut + 6.0 * WakeTau) || (EA[i] < RailBack) || (EB[i] < RailBack);',
    '  [branch] if (live) {',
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
    '  [unroll] for (int kk = 0; kk < 2; kk++) {',
    '    float eta = (kk == 0) ? EA[i] : EB[i];',
    '    float xi = t - eta / RailBack;',
    '    hi += ((xi < 0.0) ? exp(-(xi / PulseHead) * (xi / PulseHead)) : exp(-xi / PulseTail)) * step(eta, RailBack) * smoothstep(RailBack, RailBack - 0.3, eta);',
    '  }',
    '  float band = exp(-(da / RailBand) * (da / RailBand)) * on;',
    '  railC += wc * band * (RailLit * PulseGain * (ho + hi) + VeinGain * RV[i]);',
    '  float w = (RevW0 + RevW1 * RV[i]) * lerp(1.0, 2.2, saturate(t));',
    '  float ev = exp(-(da / w) * (da / w)) * on * (RV[i] + WakeGain * wk + 0.6 * hi);',
    '  rev += ev; tint += wc * ev; }',
    '}',
    'float nearF = smoothstep(RootR * 0.6, RootR * 1.6, r) * (1.0 - smoothstep(LatRMax * 0.8, LatRMax, r));',
    'V3o = float4(railC, nearF);',
    'V5o = float4(pw, lr * LatCells / (6.2831853 * LatStretch), 0.0);',
    'return float4(tint / max(rev, 0.001), rev);'])

WELLS = [  # pozos en la direccion d (float3 unitario); suma en cw. Lazo DESENROLLADO: con la lista indexada costaba 12 fps en el
    # Quest (57 -> 69). Sacar del lazo lo que es igual para toda la pantalla lo EMPEORO (56: mas registros vivos) -> 11-17 queda asi.
    '  { float2 hd = normalize(d.xy + float2(1e-5, 0.0));',
    '    [unroll] for (int i = 0; i < 9; i++) {',
    '      [branch] if (WA[i] >= 0.003) {',
    '      float f = i / 8.0;',
    '      float ca = dot(hd, float2(WX[i], WY[i]));',
    '      float wa = radians(lerp(WellWLo, WellWHi, f) / wdiv);',
    '      float a2 = 2.0 * (1.0 - ca) / (wa * wa);',
    '      float de = d.z - radians(lerp(WellElLo, WellElHi, f));',
    '      float hw = radians(WellH * sh);',
    '      float ve = (de > 0.0) ? de / hw : de / (0.4 * hw);',
    '      cw += lerp(WellLo, WellHi, f) * exp(-a2 - ve * ve) * WA[i]; }',
    '    } }']

add_ps = (['if (DbgCut > 0.5 && (DbgCut < 1.5 || DbgCut > 4.5)) return Base;',
           'float WA[9] = {WA0.x, WA0.y, WA0.z, WA0.w, WA1.x, WA1.y, WA1.z, WA1.w, WA2.x};',
           'float WX[9] = {WX0.x, WX0.y, WX0.z, WX0.w, WX1.x, WX1.y, WX1.z, WX1.w, WX2.x};',
           'float WY[9] = {WY0.x, WY0.y, WY0.z, WY0.w, WY1.x, WY1.y, WY1.z, WY1.w, WY2.x};',
           'float3 col = Base * lerp(StartDim, 1.0, smoothstep(0.0, DimRise, Prog));',
           'float3 V = -normalize(CamW);',
           'float wmax = max(max(max(WA0.x, WA0.y), max(WA0.z, WA0.w)), max(max(max(WA1.x, WA1.y), max(WA1.z, WA1.w)), WA2.x));',
           'if (abs(DbgCut - 3.0) < 0.5) wmax = 0.0;',
           'if (Part > 0.5) {',
           '  [branch] if (wmax > 0.003) { float3 cw = float3(0, 0, 0); float3 d = V; float sh = 1.0; float wdiv = 1.0;'] + WELLS + [
           '    col += cw * WellGain; }',
           '} else {',
           '  float dist = length(WP - CP);',
           '  float fogA = saturate(1.0 - exp(-max(dist - FogStart, 0.0) / max(FogDist, 1.0)));',
           '  float keep = 1.0 - fogA * FogMax;',
           '  [branch] if (wmax > 0.003 && keep > 0.02) {',
           '    float3 N = normalize(float3(-G.x, -G.y, 1.0));',
           '    float3 R = reflect(V, N); R.z = abs(R.z);',
           '    float fres = Wet * (0.04 + 0.96 * pow(1.0 - saturate(dot(-V, N)), 5.0));',
           '    float3 cw = float3(0, 0, 0); float3 d = R; float sh = ReflStretch; float wdiv = 1.6;'] + WELLS + [
           '    col += cw * WellGain * fres * keep;',
           '  }',
           '  [branch] if (V3.a > 0.001 && keep > 0.02 && abs(DbgCut - 2.0) > 0.5) {',
           '    float2 gl = float2(atan2(V5.y, V5.x) * LatCells / 6.2831853, V5.z);',
           '    float2 gdx = ddx(gl); gdx.x -= LatCells * round(gdx.x / LatCells);',
           '    float2 gdy = ddy(gl); gdy.x -= LatCells * round(gdy.x / LatCells);',
           '    float ed = Texture2DSampleGrad(LatTex, LatTexSampler, gl / 8.0, gdx / 8.0, gdy / 8.0).r;',
           '    float aaL = clamp(fwidth(ed), 0.004, 0.5);',
           '    float lineM = (1.0 - smoothstep(LatW - aaL, LatW + aaL, ed)) * saturate(2.0 * LatW / aaL);',
           '    float lineR = (1.0 - smoothstep(RailLineW - aaL, RailLineW + aaL, ed)) * saturate(2.0 * RailLineW / aaL);',
           '    float lhal = exp(-ed / LatHalo);',
           '    float2 gc = floor(gl * 0.5); float thr = frac(dot(gc, float2(0.7548777, 0.5698403)));',
           '    float cellOn = saturate((V2.a + LatAll * Prog * Prog - 0.45 * thr) / 0.25);',
           '    float3 lat = V2.rgb * cellOn * LatGain * (lineM + 0.25 * lhal) + V3.rgb * (lineR + HaloK * lhal);',
           '    col = col * (1.0 - 0.5 * LatMatte * lineM * V3.a) + lat * V3.a * keep;',
           '  }',
           '}',
           'col = lerp(col, FullCol, Coda * Coda * smoothstep(0.6, 1.0, Coda));',
           'float m = max(col.r, max(col.g, col.b));',
           'return col / max(1.0, m);'])

V9 = ['Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2', 'Az0', 'Az1', 'Az2']
V2V = ['Fu0', 'Fu1', 'Fu2', 'Ea0', 'Ea1', 'Ea2', 'Eb0', 'Eb1', 'Eb2', 'Rv0', 'Rv1', 'Rv2']
V2D = {'Fu': (8, 8, 8, 8), 'Ea': (99, 99, 99, 99), 'Eb': (99, 99, 99, 99), 'Rv': (0, 0, 0, 0)}
WV = ['WA0', 'WA1', 'WA2', 'WX0', 'WX1', 'WX2', 'WY0', 'WY1', 'WY2']
SCN = [('RailOut', 1.2), ('RailBack', 2.0), ('RailR0', 0.5), ('RailFar', 140.0), ('RailMeander', 5.0), ('PulseHead', 0.03),
       ('PulseTail', 0.12), ('PulseGain', 1.0), ('WakeTau', 3.0), ('WakeGain', 0.35), ('VeinGain', 0.12), ('RevW0', 3.0),
       ('RevW1', 8.0), ('RailBand', 3.5), ('RailLit', 1.8), ('RootR', 1.4), ('LatRMax', 120.0), ('LatCells', 72.0),
       ('LatStretch', 1.5), ('LatWarp', 0.02), ('LatW', 0.025), ('LatHalo', 0.2), ('RailLineW', 0.06), ('LatGain', 0.14),
       ('LatMatte', 0.25), ('LatAll', 0.25), ('HaloK', 0.1), ('Prog', 0.0), ('Coda', 0.0), ('WellWLo', 34.0), ('WellWHi', 16.0),
       ('WellElLo', 1.0), ('WellElHi', 4.0), ('WellH', 9.0), ('WellGain', 1.0), ('ReflStretch', 2.6), ('Wet', 0.85), ('DbgCut', 0.0), ('StartDim', 0.55), ('DimRise', 0.6)]
COLS = [('WellLo', lin('EA8A55')), ('WellHi', lin('FBE0B8')), ('FullCol', lin('F7CF9C'))]
RAIL_IN = (['LP', 'Part'] + V9 + V2V + ['WellLo', 'WellHi'] +
           ['RailOut', 'RailBack', 'RailR0', 'RailFar', 'RailMeander', 'PulseHead', 'PulseTail', 'PulseGain', 'WakeTau', 'WakeGain',
            'VeinGain', 'RevW0', 'RevW1', 'RailBand', 'RailLit', 'RootR', 'LatRMax', 'LatCells', 'LatStretch', 'LatWarp', 'DbgCut'])
ADD_IN = (['Base', 'G', 'CamW', 'WP', 'CP', 'Part', 'LatTex', 'V2', 'V3', 'V5'] + WV + ['WellLo', 'WellHi', 'FullCol', 'FogStart',
          'FogDist', 'FogMax'] +
          ['LatCells', 'LatW', 'LatHalo', 'RailLineW', 'LatGain', 'LatMatte', 'LatAll', 'HaloK', 'Prog', 'Coda', 'WellWLo', 'WellWHi',
           'WellElLo', 'WellElHi', 'WellH', 'WellGain', 'ReflStretch', 'Wet', 'DbgCut', 'StartDim', 'DimRise'])
SPEC = {
    'name': 'M_AttractValley_SC',
    'params': ([('LatTex', 'texture', '/SC_Sequencer/Textures/T_SaltCells_SC.T_SaltCells_SC')]
               + [(p, 'vector', (0, 0, 0, 0)) for p in V9 + WV] + [(p, 'vector', V2D[p[:2]]) for p in V2V]
               + [(n, 'vector', c) for n, c in COLS] + [(n, 'scalar', v) for n, v in SCN]),
    # nodos que ya trae la copia de Breath: se les pone Desc para cablearlos por nombre
    'existing': {'H_LP': 'MaterialExpressionLocalPosition_0', 'VIG': 'MaterialExpressionVertexInterpolator_0',
                 'H_CV': 'MaterialExpressionCameraVectorWS_0', 'H_WP': 'MaterialExpressionWorldPosition_0',
                 'H_CP': 'MaterialExpressionCameraPositionWS_0'},
    'helpers': [('VIA', 'MaterialExpressionVertexInterpolator'), ('VIB', 'MaterialExpressionVertexInterpolator'),
                ('VIC', 'MaterialExpressionVertexInterpolator')],
    'customs': [
        {'desc': 'AttractRailVS', 'otype': 'CMOT_Float4', 'out': None, 'code': NL.join(rail_vs),
         'extra': [('V3o', 'CMOT_Float4', None), ('V5o', 'CMOT_Float4', None)],
         'vi': [('', 'VIA'), ('V3o', 'VIB'), ('V5o', 'VIC')], 'inputs': RAIL_IN},
        {'desc': 'AttractAddPS', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(add_ps), 'inputs': ADD_IN}],
    'map': {'LP': 'H_LP', 'G': 'VIG', 'CamW': 'H_CV', 'WP': 'H_WP', 'CP': 'H_CP', 'V2': 'VIA', 'V3': 'VIB', 'V5': 'VIC', 'Base': '@ValleyPS'},
    'vec4': V9 + V2V + WV,
}
json.dump(SPEC, open('spec_M_AttractValley_SC.json', 'w', encoding='utf-8'))
print(SPEC['name'], 'spec ok', len(SPEC['params']), [len(c['inputs']) for c in SPEC['customs']])
