import json, os
# gen_cocoon.py (2026-11-17) - H Capullo: M_AttractCocoon_SC. Una capa cercana (esfera de ~1,8 m alrededor del usuario,
# enmascarada) hecha de celdas de luz (Voronoi sobre azimut/elevacion, ~9 grados = 28 cm). Cada voz llena las celdas de su lado:
# nacen desde abajo y suben (rank = elevacion + azar) y crecen desde su centro con un destello; la onda de cada nota corre por la
# capa. Con el progreso se cierra; en la coda es una linterna tibia. Mismos parametros de voces que M_AttractAir_SC.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from gen_air import VOX, AGE, V9, VA, lin, NL
coc = VOX + AGE + [
    'float pr = Prog; float cd = Coda;',
    'float3 n = normalize(WP - OP);',
    'float el = degrees(asin(clamp(n.z, -1.0, 1.0)));',
    'float ph = degrees(atan2(n.y, n.x));',
    'float ws = 0.35; float fs = 0.35 * S[0];',
    'float3 wave = float3(0, 0, 0);',
    'for (int i = 0; i < 9; i++) {',
    '  float f = (i == 0) ? 0.5 : (i - 1) / 7.0;',
    '  float d = ph - Z[i]; d -= 360.0 * round(d / 360.0);',
    '  if (i > 0) { float w = exp(-(d / SecW) * (d / SecW)); ws += w; fs += w * S[i]; }',
    '  float az = radians(Z[i]); float3 a = float3(cos(az), sin(az), 0.0);',
    '  float ang = degrees(acos(clamp(dot(n, a), -1.0, 1.0)));',
    '  float x = (ang - A[i] * WaveSpd) / WaveW;',
    '  wave += lerp(VoiceLo, VoiceHi, f) * exp(-A[i] / WaveTau) * exp(-x * x) * (0.3 + Fv[i]);',
    '}',
    'float fill = FillBase + FillGain * (fs / ws) + FillProg * pr + 1.3 * cd;',
    'float3 g = n * (57.29578 / CellDeg);',
    'g += WarpAmp * float3(sin(g.y * 0.71 + 1.3) + 0.5 * sin(g.z * 1.9 + g.x * 0.4), sin(g.z * 0.63 + 2.1) + 0.5 * sin(g.x * 1.7 - g.y * 0.5), sin(g.x * 0.67 + 0.4) + 0.5 * sin(g.y * 1.5 + g.z * 0.6));',
    'float3 ip = floor(g); float3 fp = frac(g);',
    'float d1 = 9.0; float d2 = 9.0; float3 best = ip; float3 bpt = float3(0, 0, 0);',
    'for (int j = -1; j <= 1; j++) { for (int k = -1; k <= 1; k++) { for (int l = -1; l <= 1; l++) {',
    '  float3 o = float3(k, j, l); float3 c = ip + o;',
    '  float3 h = frac(sin(float3(dot(c, float3(127.1, 311.7, 74.7)), dot(c, float3(269.5, 183.3, 246.1)), dot(c, float3(113.5, 271.9, 124.6)))) * 43758.5453);',
    '  float3 pt = o + 0.5 + (h - 0.5) * Jitter;',
    '  float dd = length(fp - pt);',
    '  if (dd < d1) { d2 = d1; d1 = dd; best = c; bpt = ip + pt; } else if (dd < d2) { d2 = dd; }',
    '}}}',
    'float rnd = frac(sin(dot(best, float3(41.3, 289.1, 97.7))) * 15731.743);',
    'float elc = degrees(asin(clamp(normalize(bpt).z, -1.0, 1.0)));',
    'float rank = RankEl * saturate((elc + 90.0) / 180.0) + (1.0 - RankEl) * rnd;',
    'float b = saturate((fill - rank) / Grow);',
    'float aa = length(fwidth(g)) * 0.6 + 0.01;',
    'float r = CellR * (1.0 - (1.0 - b) * (1.0 - b));',
    'float inside = (1.0 - smoothstep(r - aa, r + aa, d1)) * step(0.001, b);',
    'Op = inside;',
    'float edge = d2 - d1;',
    'float wallL = 1.0 - smoothstep(0.0, SeamW, edge);',
    'float front = exp(-((d1 - r) / 0.06) * ((d1 - r) / 0.06)) * (1.0 - b);',
    'float3 pane = lerp(CellA, CellB, rnd) * (PaneLo + PaneHi * saturate(d1 / 0.7)) * (BackLit0 + BackLit1 * pr);',
    'float pop = 4.0 * b * (1.0 - b);',
    'float3 col = pane + WallCol * (wallL * (WallLo + WallHi * pr) + front * FrontGain) + PopCol * pop * PopGain + wave * WaveGain;',
    'col = lerp(col, FullCol * lerp(0.85, 1.05, wallL), smoothstep(0.55, 1.0, cd));',
    'float mx = max(col.r, max(col.g, col.b));',
    'return col / max(1.0, mx);']
COCC = [('VoiceLo', lin('F2A065')), ('VoiceHi', lin('FBE2C2')), ('CellA', lin('B8616A')), ('CellB', lin('E39A70')),
        ('WallCol', lin('FFE3C2')), ('PopCol', lin('FFE6C4')), ('FullCol', lin('F7CF9C'))]
COCS = [('Prog', 0.0), ('Coda', 0.0), ('SecW', 38.0), ('FillBase', 0.02), ('FillGain', 0.75), ('FillProg', 0.25),
        ('CellDeg', 6.0), ('WarpAmp', 0.35), ('PaneLo', 0.35), ('PaneHi', 0.45), ('WallLo', 0.55), ('WallHi', 0.5), ('FrontGain', 0.9), ('Jitter', 0.8), ('RankEl', 0.6), ('Grow', 0.06), ('CellR', 0.95), ('SeamW', 0.1),
        ('BackLit0', 0.45), ('BackLit1', 0.55), ('PopGain', 0.25), ('WaveSpd', 70.0), ('WaveW', 10.0), ('WaveTau', 1.6), ('WaveGain', 0.35)]
COC = {
    'name': 'M_AttractCocoon_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Masked', 'twoSided': True, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': ([(p, 'vector', (0, 0, 0, 0)) for p in V9 + VA] + [(n, 'vector', c) for n, c in COCC] + [(n, 'scalar', v) for n, v in COCS]),
    'helpers': [('H_WP', 'MaterialExpressionWorldPosition'), ('H_OP', 'MaterialExpressionObjectPositionWS')],
    'customs': [{'desc': 'CocoonE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(coc),
                 'extra': [('Op', 'CMOT_Float1', 'MP_OpacityMask')],
                 'inputs': ['WP', 'OP'] + V9 + VA + [n for n, _ in COCC] + [n for n, _ in COCS]}],
    'map': {'WP': 'H_WP', 'OP': 'H_OP'},
    'vec4': V9 + VA,
}
json.dump(COC, open('spec_' + COC['name'] + '.json', 'w', encoding='utf-8'))
print(COC['name'], 'spec ok', len(COC['params']), 'params')
