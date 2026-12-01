import json, os
# gen_materials.py (2026-11-16) - genera los scripts MCP que arman los materiales de las tres versiones de Attracting:
#   M_AttractRidge_SC (A, Cordillera: la malla polar de Heart comprimida a un arco frente al usuario; las cumbres suben con la
#                      carga de cada cuerda; WPO + pixel con niebla hacia el horizonte del salar)
#   M_AttractSun_SC   (B, El sol: cielo del salar + un sol de 9 bandas sobre una esfera opaca)
# Cada material = parametros + Customs (codigo HLSL) conectados a las salidas. Escribe mat_<name>.json = {'script': ...}.
os.chdir(os.path.dirname(os.path.abspath(__file__)))
NL = '\n'

def ch_terms(var, cnt_name, center_expr, width, idx_max=20, mult='1.0'):
    # suma sobre i de var_i * exp(-((th - center_i)/width)^2), var_i empaquetado en <var>0..4 (.xyzw)
    L = []
    for i in range(idx_max):
        k, c = divmod(i, 4)
        comp = 'xyzw'[c]
        L.append('{ float d = (th - (%s)) / %s; S += %s%d.%s * exp(-d * d) * step(%d.0, %s - 0.5); }' % (center_expr.replace('IDX', '%d.0' % i), width, var, k, comp, i, cnt_name))
    return L

VEC5 = lambda p: ['%s%d' % (p, k) for k in range(5)]

# ---------- A. Cordillera ----------
CENTER = 'lerp(Az0, Az1, IDX / max(Nv - 1.0, 1.0)) + AzShift'
ridge_wpo = (['float r = length(LP.xy);',
              'float th = degrees(atan2(LP.y, LP.x)) * (AzSpan / 180.0);',
              'float S = 0.0;']
             + ch_terms('Ch', 'Nv', CENTER, 'PeakW')
             + ['float H = (Base + S) * (1.0 - smoothstep(0.55 * AzSpan, AzSpan, abs(th)));',
                'float up = smoothstep(R0, Rpk, r);',
                'float dn = 1.0 - smoothstep(Rpk, R1, r);',
                'float inside = step(R0 - 60.0, r) * step(r, R1 + 60.0);',
                'float z = lerp(-800.0, Hmax * H * up * dn - 40.0, inside);',
                'float a = radians(th);',
                'float3 P = float3(r * cos(a), r * sin(a), z);',
                'return P - LP;'])
ridge_ps = (['float3 d = WP - OP;',
             'float r = length(d.xy);',
             'float th = degrees(atan2(d.y, d.x));',
             'float hz = saturate(d.z / max(Hmax, 1.0));',
             'float3 N = normalize(cross(ddx(WP), ddy(WP)));',
             'if (dot(N, CP - WP) < 0.0) N = -N;',
             'float dif = saturate(dot(N, normalize(float3(-0.35, 0.45, 0.82))));',
             'float3 c = lerp(ShadowCol, CrestCol, saturate(hz * 1.15)) * lerp(0.62, 1.1, dif);',
             'float S = 0.0;']
            + ch_terms('Fl', 'Nv', CENTER, 'PeakW')
            + ['float fs = S;',
               'float ln = exp(-pow((r - Rpk) / max(LineW, 1.0), 2.0)) * smoothstep(0.02, 0.25, hz);',
               'c += LineCol * ln * CrestGlow * (0.3 + 1.6 * fs + Prog);',
               'c += LineCol * 0.3 * fs * hz;',
               'float dist = length(WP - CP);',
               'float f = saturate((dist - FogNear) / max(FogFar - FogNear, 1.0)) * FogMax;',
               'return lerp(c, FogCol, f);'])
RIDGE = {
    'name': 'M_AttractRidge_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True},
    'params': ([(p, 'vector', (0, 0, 0, 0)) for p in VEC5('Ch') + VEC5('Fl')]
               + [('ShadowCol', 'vector', (0.55, 0.33, 0.34, 1)), ('CrestCol', 'vector', (0.98, 0.82, 0.60, 1)),
                  ('FogCol', 'vector', (0.93, 0.69, 0.45, 1)), ('LineCol', 'vector', (1.0, 0.62, 0.28, 1))]
               + [(n, 'scalar', v) for n, v in [('R0', 1800.0), ('Rpk', 2600.0), ('R1', 3400.0), ('Hmax', 560.0), ('AzSpan', 80.0),
                                                ('Az0', -60.0), ('Az1', 60.0), ('Nv', 17.0), ('PeakW', 5.0), ('AzShift', 0.0), ('Base', 0.04),
                                                ('LineW', 120.0), ('CrestGlow', 1.0), ('Prog', 0.0), ('FogNear', 1500.0), ('FogFar', 9000.0),
                                                ('FogMax', 0.6)]]),
    'helpers': [('H_LP', 'MaterialExpressionLocalPosition'), ('H_WP', 'MaterialExpressionWorldPosition'),
                ('H_OP', 'MaterialExpressionObjectPositionWS'), ('H_CP', 'MaterialExpressionCameraPositionWS')],
    'customs': [
        {'desc': 'RidgeW', 'otype': 'CMOT_Float3', 'out': 'MP_WorldPositionOffset', 'code': NL.join(ridge_wpo),
         'inputs': ['LP'] + VEC5('Ch') + ['R0', 'Rpk', 'R1', 'Hmax', 'AzSpan', 'Az0', 'Az1', 'Nv', 'PeakW', 'AzShift', 'Base']},
        {'desc': 'RidgeE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(ridge_ps),
         'inputs': ['WP', 'OP', 'CP'] + VEC5('Fl') + ['ShadowCol', 'CrestCol', 'FogCol', 'LineCol', 'Hmax', 'Rpk', 'LineW', 'CrestGlow',
                                                       'Prog', 'Az0', 'Az1', 'Nv', 'PeakW', 'AzShift', 'FogNear', 'FogFar', 'FogMax']}],
    'map': {'LP': 'H_LP', 'WP': 'H_WP', 'OP': 'H_OP', 'CP': 'H_CP'},
    'vec4': VEC5('Ch') + VEC5('Fl'),
}

# ---------- B. El sol ----------
sun_ps = ['float3 dir = normalize(WP - CP);',
          'float el = degrees(asin(clamp(dir.z, -1.0, 1.0)));',
          'float3 sky = lerp(HorizonCol, ZenithCol, smoothstep(0.0, SkyH, el));',
          'sky = lerp(BelowCol, sky, smoothstep(-1.5, 0.3, el));',
          'float e = radians(SunElev);',
          'float3 sd = float3(cos(e), 0.0, sin(e));',
          'float a = degrees(acos(saturate(dot(dir, sd))));',
          'float3 R = float3(0.0, 1.0, 0.0);',
          'float3 U = normalize(cross(sd, R));',
          'float ang = atan2(dot(dir, U), dot(dir, R));',
          'float x = a / max(SunR, 0.05);',
          'float Wsum = 0.0001; float F = 0.0; float Q = 0.0; float3 C = 0;',
          'float4 Cc[3] = {Ch0, Ch1, Ch2}; float4 Ff[3] = {Fl0, Fl1, Fl2};']
for k in range(9):
    q, c = divmod(k, 4)
    comp = 'xyzw'[c]
    sun_ps.append('{ float w = exp(-pow((x * 9.0 - %d.5) / BandSoft, 2.0)); float ck = Cc[%d].%s; float fk = Ff[%d].%s; '
                  'Wsum += w; F += w * ck; Q += w * fk; C += w * lerp(lerp(CoreCol, MidCol, saturate(%d.0 / 4.0)), RimCol, saturate((%d.0 - 4.0) / 4.0)); }'
                  % (k, q, comp, q, comp, k, k))
sun_ps += ['F /= Wsum; Q /= Wsum; C /= Wsum;',
           'float xv = x + RippleAmt * Q * sin(ang * Lobes + T * 7.0) / 9.0;',
           'float disk = 1.0 - smoothstep(0.97, 1.03, xv);',
           'float core = (1.0 - smoothstep(0.0, 0.14, x)) * 0.35;',
           'float lvl = saturate(0.1 + 0.9 * F + core + 0.5 * Q) * (0.86 + 0.14 * cos(xv * 9.0 * 6.2831853));',
           'float3 sun = C * (0.55 + 0.75 * lvl + 0.6 * Q);',
           'float halo = exp(-max(x - 1.0, 0.0) * 2.5) * step(1.0, x) * 0.3 * Prog;',
           'float3 col = lerp(sky, sun, disk * lvl) + RimCol * halo;',
           'col = lerp(col, FullCol, FieldAll);',
           'float m = max(col.r, max(col.g, col.b));',
           'return col / max(1.0, m);']
SUN = {
    'name': 'M_AttractSun_SC', 'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True},
    'params': ([(p, 'vector', (0, 0, 0, 0)) for p in ['Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2']]
               + [('HorizonCol', 'vector', (0.94, 0.70, 0.45, 1)), ('ZenithCol', 'vector', (0.55, 0.40, 0.46, 1)),
                  ('BelowCol', 'vector', (0.92, 0.65, 0.42, 1)), ('CoreCol', 'vector', (1.0, 0.86, 0.55, 1)),
                  ('MidCol', 'vector', (1.0, 0.55, 0.22, 1)), ('RimCol', 'vector', (0.85, 0.36, 0.40, 1)),
                  ('FullCol', 'vector', (1.0, 0.68, 0.36, 1))]
               + [(n, 'scalar', v) for n, v in [('SkyH', 40.0), ('SunElev', 7.0), ('SunR', 3.0), ('BandSoft', 0.32), ('RippleAmt', 0.25),
                                                ('Lobes', 6.0), ('Prog', 0.0), ('FieldAll', 0.0)]]),
    'helpers': [('H_WP', 'MaterialExpressionWorldPosition'), ('H_CP', 'MaterialExpressionCameraPositionWS'),
                ('H_T', 'MaterialExpressionTime')],
    'customs': [
        {'desc': 'SunE', 'otype': 'CMOT_Float3', 'out': 'MP_EmissiveColor', 'code': NL.join(sun_ps),
         'inputs': ['WP', 'CP', 'T', 'Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2', 'HorizonCol', 'ZenithCol', 'BelowCol', 'CoreCol', 'MidCol',
                    'RimCol', 'FullCol', 'SkyH', 'SunElev', 'SunR', 'BandSoft', 'RippleAmt', 'Lobes', 'Prog', 'FieldAll']}],
    'map': {'WP': 'H_WP', 'CP': 'H_CP', 'T': 'H_T'},
    'vec4': ['Ch0', 'Ch1', 'Ch2', 'Fl0', 'Fl1', 'Fl2'],
}

for spec in (RIDGE, SUN):
    json.dump(spec, open('spec_' + spec['name'] + '.json', 'w', encoding='utf-8'))
    print(spec['name'], 'spec ok')
