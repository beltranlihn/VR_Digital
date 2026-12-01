import os
# patch_air_v2.py (2026-11-17) - Contraluz V2 en M_AttractAir_SC (todo detras de RailMode > 0.5; V1 y los demas estilos no cambian):
# la trama de sal en log-polar (Voronoi periodico) revelada por voz (Rv), los 9 rieles con el pulso de ida (Fu) y el de vuelta
# (Ea/Eb, llega cuando suena el eco), la estela, el pozo raiz bajo el hang, y en el cielo: el pozo florece al llegar el pulso
# y exhala al lanzar el eco. Plan: tools/bp_fuentes/AttractWorlds/PLAN-CONTRALUZ-V2.md §3.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
s = open('gen_air.py', encoding='utf-8').read()
if 'RailMode' in s:
    raise SystemExit('ya aplicado')
def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)
rep("air_ps = (VOX + AGE + [", "air_ps = (VOX + AGE + V2ARR + [")
rep("AGE = ['float A[9] = {Fa0.x, Fa0.y, Fa0.z, Fa0.w, Fa1.x, Fa1.y, Fa1.z, Fa1.w, Fa2.x};']",
    "AGE = ['float A[9] = {Fa0.x, Fa0.y, Fa0.z, Fa0.w, Fa1.x, Fa1.y, Fa1.z, Fa1.w, Fa2.x};']\n"
    "V2ARR = ['float U[9] = {Fu0.x, Fu0.y, Fu0.z, Fu0.w, Fu1.x, Fu1.y, Fu1.z, Fu1.w, Fu2.x};',\n"
    "         'float EA[9] = {Ea0.x, Ea0.y, Ea0.z, Ea0.w, Ea1.x, Ea1.y, Ea1.z, Ea1.w, Ea2.x};',\n"
    "         'float EB[9] = {Eb0.x, Eb0.y, Eb0.z, Eb0.w, Eb1.x, Eb1.y, Eb1.z, Eb1.w, Eb2.x};',\n"
    "         'float RV[9] = {Rv0.x, Rv0.y, Rv0.z, Rv0.w, Rv1.x, Rv1.y, Rv1.z, Rv1.w, Rv2.x};']")
rep("""    '    c += lerp(WellLo, WellHi, f) * lobe * (S[i] * Glow + Fv[i] * FlashGain);',""",
    """    '    float fl = Fv[i]; float br = 0.0;',
    '    if (RailMode > 0.5) {',
    '      float wf = smoothstep(RailOut - 0.25, RailOut, U[i]) * exp(-max(U[i] - RailOut, 0.0) / 1.8);',
    '      fl = 0.2 * Fv[i] + wf;',
    '      float xa = RailBack - EA[i]; float xb = RailBack - EB[i];',
    '      br = ((xa > 0.0 && EA[i] < 90.0) ? (xa / 0.35) * exp(1.0 - xa / 0.35) : 0.0) + ((xb > 0.0 && EB[i] < 90.0) ? (xb / 0.35) * exp(1.0 - xb / 0.35) : 0.0);',
    '    }',
    '    c += lerp(WellLo, WellHi, f) * lobe * (S[i] * Glow + fl * FlashGain + br * EchoBreath);',""")
rep("""    '  col = lerp(base, Q[1], saturate(fres));',""", """    '  float3 v2add = float3(0, 0, 0);',
    '  if (RailMode > 0.5) {',
    '    float2 pw = p + LatWarp * r * float2(sin(azP * 0.0349 + 1.3), sin(azP * 0.0524 + 4.1));',
    '    float lr = log(max(length(pw), 0.3) / RailR0);',
    '    float2 gl = float2(atan2(pw.y, pw.x) * LatCells / 6.2831853, lr * LatCells / (6.2831853 * LatStretch));',
    '    float2 ipl = floor(gl); float2 fpl = frac(gl);',
    '    float d1 = 9.0; float d2 = 9.0; float2 bc = ipl;',
    '    for (int jy = -1; jy <= 1; jy++) { for (int kx = -1; kx <= 1; kx++) {',
    '      float2 o = float2(kx, jy); float2 cc = ipl + o; cc.x -= LatCells * floor(cc.x / LatCells);',
    '      float2 h = frac(sin(float2(dot(cc, float2(127.1, 311.7)), dot(cc, float2(269.5, 183.3)))) * 43758.5453);',
    '      float dd = length(fpl - (o + 0.5 + (h - 0.5) * 0.85));',
    '      if (dd < d1) { d2 = d1; d1 = dd; bc = cc; } else if (dd < d2) { d2 = dd; }',
    '    }}',
    '    float ed = d2 - d1;',
    '    float aaL = clamp(fwidth(ed), 0.004, 0.5);',
    '    float lineM = (1.0 - smoothstep(LatW - aaL, LatW + aaL, ed)) * saturate(2.0 * LatW / aaL);',
    '    float lhal = exp(-ed / LatHalo);',
    '    float thr = frac(sin(dot(bc, float2(41.3, 289.1))) * 15731.743);',
    '    float kang = r / sqrt(r * r + 1.44);',
    '    float rev = 0.0; float3 tint = float3(0, 0, 0); float3 rail = float3(0, 0, 0); float fsum = 0.0;',
    '    for (int i = 0; i < 9; i++) {',
    '      float f = i / 8.0; float3 wc = lerp(WellLo, WellHi, f); fsum += Fv[i];',
    '      float t = lr / log(RailFar * lerp(1.0, 0.45, f) / RailR0);',
    '      float on = step(0.0, t) * (1.0 - smoothstep(1.0, 1.15, t));',
    '      float da = azP - Z[i] - RailMeander * smoothstep(0.05, 0.35, t) * (sin(2.1 * lr + 1.7 * i) + 0.5 * sin(4.3 * lr + 2.9 * i));',
    '      da -= 360.0 * round(da / 360.0);',
    '      float dl = abs(da) * 0.01745 * kang;',
    '      float core = exp(-(dl / RailCore) * (dl / RailCore)); float halo = exp(-dl / RailHalo);',
    '      float x = saturate(U[i] / RailOut); float to = 1.0 - (1.0 - x) * (1.0 - x);',
    '      float xo = t - to;',
    '      float ho = ((xo > 0.0) ? exp(-(xo / PulseHead) * (xo / PulseHead)) : exp(xo / PulseTail)) * (1.0 - smoothstep(RailOut, RailOut + 0.3, U[i]));',
    '      float tp = U[i] - RailOut * (1.0 - sqrt(max(1.0 - min(t, 1.0), 0.0)));',
    '      float wk = step(0.0, tp) * exp(-tp / WakeTau);',
    '      float hi = 0.0;',
    '      for (int kk = 0; kk < 2; kk++) {',
    '        float eta = (kk == 0) ? EA[i] : EB[i];',
    '        float xi = t - eta / RailBack;',
    '        hi += ((xi < 0.0) ? exp(-(xi / PulseHead) * (xi / PulseHead)) : exp(-xi / PulseTail)) * step(eta, RailBack) * smoothstep(RailBack, RailBack - 0.3, eta);',
    '      }',
    '      rail += wc * on * (core * (PulseGain * (ho + hi) + VeinGain * RV[i]) + halo * 0.35 * PulseGain * (ho + hi));',
    '      float w = (RevW0 + RevW1 * RV[i]) * lerp(1.0, 2.2, saturate(t));',
    '      float ev = exp(-(da / w) * (da / w)) * on * (RV[i] + WakeGain * wk + 0.6 * hi);',
    '      rev += ev; tint += wc * ev;',
    '    }',
    '    float cellOn = saturate((rev + LatAll * pr * pr - 0.45 * thr) / 0.25);',
    '    float nearF = smoothstep(RootR * 0.6, RootR * 1.6, r);',
    '    float3 lcol = tint / max(rev, 0.001);',
    '    fres *= 1.0 - LatMatte * lineM * nearF;',
    '    v2add = lcol * cellOn * nearF * LatGain * (lineM + 0.25 * lhal) + rail;',
    '    v2add += lerp(WellLo, WellHi, 0.5) * exp(-(r / RootR) * (r / RootR)) * (RootGain * min(fsum, 1.5) + 0.15 * pr);',
    '  }',
    '  col = lerp(base, Q[1], saturate(fres)) + v2add;',""")
rep("('BodyGain', 0.0), ('BodyAz', 0.0), ('BodyEl', 8.0), ('BodyW', 0.16)]",
    "('BodyGain', 0.0), ('BodyAz', 0.0), ('BodyEl', 8.0), ('BodyW', 0.16),\n"
    "      ('RailMode', 0.0), ('RailOut', 1.2), ('RailBack', 2.0), ('RailR0', 0.5), ('RailFar', 140.0), ('RailMeander', 5.0),\n"
    "      ('RailCore', 0.22), ('RailHalo', 1.4), ('PulseHead', 0.018), ('PulseTail', 0.1), ('PulseGain', 0.0), ('WakeTau', 3.0),\n"
    "      ('WakeGain', 0.5), ('VeinGain', 0.12), ('RevW0', 5.0), ('RevW1', 20.0), ('LatCells', 48.0), ('LatStretch', 1.5),\n"
    "      ('LatWarp', 0.02), ('LatW', 0.05), ('LatHalo', 0.2), ('LatGain', 0.0), ('LatMatte', 0.5), ('LatAll', 0.6),\n"
    "      ('RootR', 1.4), ('RootGain', 0.6), ('EchoBreath', 0.0)]")
rep("VA = ['Fa0', 'Fa1', 'Fa2']", "VA = ['Fa0', 'Fa1', 'Fa2']\nV2V = ['Fu0', 'Fu1', 'Fu2', 'Ea0', 'Ea1', 'Ea2', 'Eb0', 'Eb1', 'Eb2', 'Rv0', 'Rv1', 'Rv2']\n"
    "V2D = {'Fu': (8, 8, 8, 8), 'Ea': (99, 99, 99, 99), 'Eb': (99, 99, 99, 99), 'Rv': (0, 0, 0, 0)}")
rep("'params': ([(p, 'vector', (0, 0, 0, 0)) for p in V9 + VA] + [('VeilH0', 'vector', (3.0, 2.2, 1.4, 0)), ('VeilHP', 'vector', (14.0, 9.0, 5.0, 0))]",
    "'params': ([(p, 'vector', (0, 0, 0, 0)) for p in V9 + VA] + [(p, 'vector', V2D[p[:2]]) for p in V2V] + [('VeilH0', 'vector', (3.0, 2.2, 1.4, 0)), ('VeilHP', 'vector', (14.0, 9.0, 5.0, 0))]")
rep("'inputs': ['WP', 'CP', 'OP', 'T'] + V9 + VA + ['VeilH0', 'VeilHP'] + [n for n, _ in COLS] + [n for n, _ in SC]}],",
    "'inputs': ['WP', 'CP', 'OP', 'T'] + V9 + VA + V2V + ['VeilH0', 'VeilHP'] + [n for n, _ in COLS] + [n for n, _ in SC]}],")
rep("    'vec4': V9 + VA + ['VeilH0', 'VeilHP'],", "    'vec4': V9 + VA + V2V + ['VeilH0', 'VeilHP'],")
open('gen_air.py', 'w', encoding='utf-8').write(s)
print('ok')
