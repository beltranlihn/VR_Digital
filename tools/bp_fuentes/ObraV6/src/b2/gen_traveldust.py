# gen_traveldust.py (2026-11-21, pista paralela V6, T26) - M_V6TravelDust_SC: el polvo de estrellas del viaje del final.
#   python gen_traveldust.py -> traveldust_pasos.json (los pasos, en orden, para el agente de Unreal)
#
# DUPLICADO de M_AttractDust_SC (el polvo de Attracting sobre SM_DrawDust_SC: 1.200 quads, esquina en UV0, semillas en UV1/UV2;
# Unlit, Translucent, two-sided, MFPM_Full; helpers WP/OP/CP/UV0-2 y dos Custom: "DustW" -> WorldPositionOffset y "DustE" ->
# Emissive + salida extra "Op" -> Opacity). Se conserva todo eso y se reemplaza el CODIGO de los dos Custom por el del viaje:
# una corriente de puntos en un tubo alrededor de la camara que viene hacia el usuario (lo que deja el cometa).
# MI_AttractDustComet_SC no se usa: su modo cometa viaja por los rieles del hang; del cometa solo se copia la cabeza blanda.
# Los parametros viejos del polvo quedan en el material sin conectar (no cuestan nada); los nuevos se agregan.
# 🔴 Gotcha 588 / regla 5: duplicar y editar materiales SOLO con llamadas directas call_tool, NUNCA en execute_tool_script.
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
NL = '\n'
SRC = '/Game/SoulCharger/Mechanics/Harp/Materials/M_AttractDust_SC'
DST_DIR = '/Game/SoulCharger/ObraV6/Materials'
DST = DST_DIR + '/M_V6TravelDust_SC'
DSTR = DST + '.M_V6TravelDust_SC'
MT = 'editor_toolset.toolsets.material.MaterialTools'
OT = 'editor_toolset.toolsets.object.ObjectTools'
AS = 'editor_toolset.toolsets.asset.AssetTools'

# sin lazos (no hacen falta [unroll]/[branch], gotchas 645-646), sin SceneColor ni profundidad de escena
VS = ['float T = View.GameTime;',
      'float s1 = UV1.x; float s2 = UV1.y; float s3 = UV2.x; float s4 = UV2.y;',
      'float3 F = normalize(Fwd.xyz + float3(0.0, 0.0, 0.0001));',
      'float3 R = normalize(cross(float3(0.0, 0.0, 1.0), F));',
      'float3 U = cross(F, R);',
      'float ph = frac(s3 - T * Speed / Len);',                         # la fase avanza hacia el usuario
      'float ax = lerp(-0.15 * Len, Len, ph);',
      'float rr = lerp(RMin, RMax, s1 * s1);',
      'float an = s2 * 6.2831853 + Swirl * T * (s4 - 0.5);',
      'float3 cw = CP + F * ax + R * (rr * cos(an)) + U * (rr * sin(an) * Flat);',
      'float dist = max(length(cw - CP), 1.0);',
      'float projScale = 0.5 * View.ViewSizeAndInvSize.y * ResolvedView.ViewToClip[1][1];',
      'float sz = Size * lerp(0.5, 1.6, frac(s4 * 7.31)) * step(0.001, Amount);',
      'sz = min(sz, dist * MaxAng);',
      'float px = sz * projScale / dist;',
      'float px2 = max(px, MinPx) * step(0.001, sz);',
      'float hs = 0.5 * sz * px2 / max(px, 0.0001);',
      'float2 Cn = UV0 * 2.0 - 1.0;',
      'float3 Rt = ResolvedView.ViewToTranslatedWorld[0].xyz;',
      'float3 Up = ResolvedView.ViewToTranslatedWorld[1].xyz;',
      'return cw + (Rt * Cn.x + Up * Cn.y) * hs - WP;']
PS = ['float2 Cn = UV0 * 2.0 - 1.0;',
      'float rr = dot(Cn, Cn);',
      'float pt = exp(-rr * HeadSoft) - exp(-HeadSoft);',               # cabeza blanda del cometa (CPS de gen_dust.py)
      'float d = length(WP - CP);',
      'float nf = smoothstep(NearFade, NearFade * 2.0, d);',
      'float ff = 1.0 - smoothstep(Len * 0.7, Len, d);',
      'float tw = 0.7 + 0.3 * sin(View.GameTime * TwSpd + UV2.y * 40.0);',
      'Op = saturate(Alpha * Amount * pt * nf * ff * tw);',
      'return DustCol.rgb * (1.0 + HeadGlow * pt);']
VS_IN = ['UV0', 'UV1', 'UV2', 'WP', 'CP', 'Fwd', 'Speed', 'Len', 'RMin', 'RMax', 'Swirl', 'Flat', 'Size', 'MinPx', 'MaxAng', 'Amount']
PS_IN = ['UV0', 'UV2', 'WP', 'CP', 'NearFade', 'Len', 'TwSpd', 'Alpha', 'Amount', 'DustCol', 'HeadGlow', 'HeadSoft']
HELPERS = {'UV0': 'H_UV0', 'UV1': 'H_UV1', 'UV2': 'H_UV2', 'WP': 'H_WP', 'CP': 'H_CP'}
# parametros: (nombre, tipo, valor, ya_existe_en_M_AttractDust_SC)
PARAMS = [('Fwd', 'vector', [1, 0, 0, 0], False), ('Speed', 'scalar', 600.0, False), ('Len', 'scalar', 1800.0, False),
          ('Swirl', 'scalar', 0.15, False), ('Flat', 'scalar', 0.8, False), ('Amount', 'scalar', 0.0, False), ('TwSpd', 'scalar', 2.0, False),
          ('RMin', 'scalar', 60.0, True), ('RMax', 'scalar', 600.0, True), ('Size', 'scalar', 0.5, True), ('MinPx', 'scalar', 1.3, True),
          ('MaxAng', 'scalar', 0.05, True), ('NearFade', 'scalar', 40.0, True), ('Alpha', 'scalar', 0.8, True),
          ('DustCol', 'vector', [0.85, 0.9, 1.0, 1.0], True), ('HeadGlow', 'scalar', 0.6, True), ('HeadSoft', 'scalar', 5.0, True)]

steps = [
    dict(n=1, que='duplicar el material (llamada directa)', tool=AS + '.duplicate',
         args={'source_path': SRC, 'destination_path': DST}, nota='VERIFICAR la firma de AssetTools.duplicate en references/toolsets.md (T10 la uso para los niveles)'),
    dict(n=2, que='el polvo se dibuja SOBRE el velo negro del viaje (como el alma): sin prueba de profundidad', tool=OT + '.set_properties',
         args={'instance': {'refPath': DSTR}, 'values': {'bDisableDepthTest': True}},
         nota='los otros flags vienen del original (MSM_Unlit, BLEND_Translucent, twoSided, MFPM_Full): confirmarlos con get_properties. '
              'El componente Dust lleva TranslucencySortPriority 32650 (> velo 32600, < titulo 32700).'),
    dict(n=3, que='listar expresiones y anotar el refPath de: los Custom con Description DustW y DustE, los helpers (Desc H_UV0..H_UV2, '
                  'H_WP, H_CP) y los ScalarParameter/VectorParameter que ya existen (ParameterName)', tool=MT + '.get_expressions',
         args={'material_or_function': {'refPath': DSTR}}, guarda='EXPR'),
]
n = 4
for name, kind, val, exists in PARAMS:
    if exists:
        dv = {'r': val[0], 'g': val[1], 'b': val[2], 'a': val[3]} if kind == 'vector' else val
        steps.append(dict(n=n, que='valor por defecto de %s (ya existe)' % name, tool=OT + '.set_properties',
                          args={'instance': {'refPath': '$P_%s' % name}, 'values': {'DefaultValue': dv}}))
        n += 1
        continue
    cls = 'MaterialExpressionVectorParameter' if kind == 'vector' else 'MaterialExpressionScalarParameter'
    steps.append(dict(n=n, que='agregar el parametro %s' % name, tool=MT + '.add_expression',
                      args={'material_or_function': {'refPath': DSTR}, 'expression_class': {'refPath': '/Script/Engine.' + cls}, 'x': -1600, 'y': -1800 + 90 * n},
                      guarda='$P_%s' % name))
    dv = {'r': val[0], 'g': val[1], 'b': val[2], 'a': val[3]} if kind == 'vector' else val
    steps.append(dict(n=n + 1, que='nombre, grupo y valor de %s' % name, tool=OT + '.set_properties',
                      args={'instance': {'refPath': '$P_%s' % name}, 'values': {'ParameterName': name, 'Group': 'Viaje', 'DefaultValue': dv}}))
    n += 2
for desc, code, inputs, extra in [('DustW', NL.join(VS), VS_IN, []), ('DustE', NL.join(PS), PS_IN, [('Op', 'CMOT_Float1', 'MP_Opacity')])]:
    ref = '$C_%s' % desc
    steps.append(dict(n=n, que='codigo nuevo de %s' % desc, tool=OT + '.set_properties', args={'instance': {'refPath': ref}, 'values': {'Code': code}}))
    steps.append(dict(n=n + 1, que='entradas de %s (primero vaciar, despues la lista nueva: patron de mat_builder2.py)' % desc,
                      tool=OT + '.set_properties', args={'instance': {'refPath': ref}, 'values': {'Inputs': []}}))
    steps.append(dict(n=n + 2, que='lista de entradas de %s' % desc, tool=OT + '.set_properties',
                      args={'instance': {'refPath': ref}, 'values': {'Inputs': [{'inputName': i} for i in inputs]}}))
    if extra:
        steps.append(dict(n=n + 3, que='salida extra Op de %s (ya la tiene el original; confirmar)' % desc, tool=OT + '.set_properties',
                          args={'instance': {'refPath': ref}, 'values': {'AdditionalOutputs': [{'OutputName': e[0], 'OutputType': e[1]} for e in extra]}}))
    k = n + 4
    for inp in inputs:
        src = '$%s' % HELPERS[inp] if inp in HELPERS else '$P_%s' % inp
        steps.append(dict(n=k, que='conectar %s -> %s.%s' % (src, desc, inp), tool=MT + '.connect_expressions',
                          args={'from_expression': {'refPath': src}, 'from_output_name': 'RGBA' if inp in ('Fwd', 'DustCol') else '',
                                'to_expression': {'refPath': ref}, 'to_input_name': inp}))
        k += 1
    out_prop = 'MP_WorldPositionOffset' if desc == 'DustW' else 'MP_EmissiveColor'
    steps.append(dict(n=k, que='salida de %s -> %s' % (desc, out_prop), tool=MT + '.connect_to_output',
                      args={'expression': {'refPath': ref}, 'output_name': '', 'material_property': out_prop}))
    k += 1
    for e in extra:
        steps.append(dict(n=k, que='salida %s -> %s' % (e[0], e[2]), tool=MT + '.connect_to_output',
                          args={'expression': {'refPath': ref}, 'output_name': e[0], 'material_property': e[2]}))
        k += 1
    n = k
steps += [dict(n=n, que='recompilar', tool=MT + '.recompile', args={'material_or_function': {'refPath': DSTR}}),
          dict(n=n + 1, que='buscar en el ARCHIVO de log "Failed to compile Material" / "M_V6TravelDust_SC" (gotcha: no llega a LogsToolset)',
               tool='(Grep en VR_Test/Saved/Logs/VR_Test.log)', args={}),
          dict(n=n + 2, que='guardar', tool=AS + '.save_assets', args={'asset_paths': [DST]})]

doc = {
    'material': DSTR, 'origen': SRC, 'malla': '/Game/SoulCharger/Mechanics/Draw/Meshes/SM_DrawDust_SC.SM_DrawDust_SC',
    'como_se_usa': 'componente Dust de BP_ObraV6_SC (spec_b2.py), pegado a la camara por V6DustTick: Amount 0-1 (sube en la fase 11, '
                   'ralea en la 12), Fwd = direccion de viaje (yaw de la camara), Speed (DustSpeed, cm/s). BoundsScale 200 en el componente '
                   '(el VS lleva los vertices hasta Len cm: sin eso se recorta por frustum).',
    'nota_velo': 'En el viaje el velo esta PLENO y negro (fase 11: tapa el Hall que se carga) y M_TourVeil_SC tiene bDisableDepthTest. '
                 'Por eso el polvo va con bDisableDepthTest (paso 2) y sort 32650, por encima del velo; el alma, con su MID sin prueba de '
                 'profundidad (PLAN §1.5). VERIFICAR mirando: es la decision visual mas importante del final.',
    'presupuesto': '<= 1.200 quads (PLAN §5.1); si no llega: menos polvo (bajar Amount o usar SM con menos quads)',
    'pasos': steps,
    'codigo_vs': VS, 'codigo_ps': PS,
    'marcadores': {'$P_<Nombre>': 'refPath del ScalarParameter/VectorParameter con ese ParameterName (paso 3 o paso que lo crea)',
                   '$C_DustW/$C_DustE': 'refPath del Custom con esa Description (paso 3)',
                   '$H_UV0..$H_UV2, $H_WP, $H_CP': 'refPath del helper con ese Desc (paso 3)'},
}
json.dump(doc, open(os.path.join(HERE, 'traveldust_pasos.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('traveldust_pasos.json:', len(steps), 'pasos')
