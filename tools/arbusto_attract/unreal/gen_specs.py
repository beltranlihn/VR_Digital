"""gen_specs.py - specs of the bush test level for ue_mat.py (materials) + mi_values.json (instances), in ClaudeScripts/Arbustos.
Colours = palette peach2 of web/arbusto-lab (sRGB 0-255 -> linear), light and shading values = the lab defaults (model C).
"""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
OUT = os.path.join(ROOT, 'VR_Test', 'Saved', 'ClaudeScripts', 'Arbustos')
FOLDER = '/Game/SoulCharger/Mechanics/Arbustos'
TEX = FOLDER + '/Textures/'          # *2_SC = re-keyed by arc length (2026-11-24); the old *_SC are unused


def lin(c):
    f = lambda v: (v / 255.0) / 12.92 if v / 255.0 <= 0.04045 else ((v / 255.0 + 0.055) / 1.055) ** 2.4
    return [round(f(v), 5) for v in c] + [1.0]


P = dict(shadow=[198, 124, 126], mid=[241, 156, 124], light=[255, 214, 174], term=[226, 178, 170], rim=[255, 186, 136],
         ambTop=[198, 134, 160], ambBot=[204, 118, 116], alt=[232, 136, 132], skyTop=[186, 156, 178], skyHor=[252, 198, 166],
         sand=[214, 150, 156], sandDark=[186, 120, 132])
L = [0.95, 0.30, 0.20]                           # lab light (x, -y, z): Unreal Y is the lab's -Y
n = sum(v * v for v in L) ** 0.5
LD = [round(v / n, 5) for v in L] + [0.0]
# timing knobs (2026-11-24): GrowA = (EntryDur s, Hold s, ExitDur s, Manual: -1 loop | 0..1 entry | 1..2 exit)
#                            GrowB = (Rest s, Close 0..1, Droop cm, Stagger 0..1)
GROWA = [10.0, 6.0, 12.0, -1.0]
GROWB = [3.0, 0.6, 14.0, 0.35]
code = lambda f: open(os.path.join(HERE, 'hlsl', f), encoding='utf-8').read()
forms = {t: json.load(open(os.path.join(OUT, f + '_meta.json'))) for f, t in
         (('flor_monticulo', 'Monticulo'), ('flor_ola', 'Ola'), ('flor_abanico', 'Abanico'))}


def form_vals(m):
    pivot_m = 0.40 * m['extent'][2]              # the lab sinks each plant 40 % of its height into the sand
    return dict(GrowA=GROWA, GrowB=GROWB, VatB=[1.8, round(pivot_m * 100, 3), m['keyStep'], float(m['NK'])],
                VatC=[1.0 / m['W'], 1.0 / m['H'], 0.0, 0.0],
                FormF=[m['radius'], round(m['halfH'], 4), round(pivot_m, 4), 55.0])


m0 = forms['Monticulo']; fv0 = form_vals(m0)
bush = {
    'name': 'M_Arbusto_SC', 'folder': FOLDER + '/Materials',
    'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': [('TexPos', 'texture', [TEX + 'T_ArbMonticuloPos2_SC.T_ArbMonticuloPos2_SC', 'SAMPLERTYPE_LinearColor']),
               ('TexNrm', 'texture', [TEX + 'T_ArbMonticuloNrm2_SC.T_ArbMonticuloNrm2_SC', 'SAMPLERTYPE_LinearColor']),
               ('GrowA', 'vector', GROWA), ('GrowB', 'vector', GROWB),
               ('VatB', 'vector', fv0['VatB']), ('VatC', 'vector', fv0['VatC']), ('FormF', 'vector', fv0['FormF']),
               ('LightDir', 'vector', LD), ('Sh', 'vector', [0.45, 0.35, 0.20, 0.30]), ('Sh2', 'vector', [0.8, 0.6, 0.15, 0.0]),
               ('AmbBot', 'vector', lin(P['ambBot'])), ('AmbTop', 'vector', lin(P['ambTop'])), ('Mid', 'vector', lin(P['mid'])),
               ('Alt', 'vector', lin(P['alt'])), ('Lit', 'vector', lin(P['light'])), ('Term', 'vector', lin(P['term'])),
               ('Rim', 'vector', lin(P['rim'])), ('SkyHor', 'vector', lin(P['skyHor']))],
    'helpers': [('H_UV0', 'MaterialExpressionTextureCoordinate', {'CoordinateIndex': 0}),
                ('H_UV1', 'MaterialExpressionTextureCoordinate', {'CoordinateIndex': 1}),
                ('H_LP', 'MaterialExpressionLocalPosition', None),
                ('H_OP', 'MaterialExpressionObjectPositionWS', None),
                ('H_WP', 'MaterialExpressionWorldPosition', None),
                ('H_CP', 'MaterialExpressionCameraPositionWS', None),
                ('H_CV', 'MaterialExpressionCameraVectorWS', None),
                ('VI_N', 'MaterialExpressionVertexInterpolator', None),
                ('TR_WPO', 'MaterialExpressionTransform', {'TransformSourceType': 'TRANSFORMSOURCE_Local', 'TransformType': 'TRANSFORM_World'}),
                ('TR_V', 'MaterialExpressionTransform', {'TransformSourceType': 'TRANSFORMSOURCE_World', 'TransformType': 'TRANSFORM_Local'}),
                ('TR_L', 'MaterialExpressionTransform', {'TransformSourceType': 'TRANSFORMSOURCE_World', 'TransformType': 'TRANSFORM_Local'}),
                ('TR_P', 'MaterialExpressionTransformPosition', {'TransformSourceType': 'TRANSFORMPOSSOURCE_World', 'TransformType': 'TRANSFORMPOSSOURCE_Local'})],
    'customs': [
        {'desc': 'ArbVS', 'otype': 'CMOT_Float3', 'code': code('ArbVS.hlsl'), 'extra': [['NOut', 'CMOT_Float4']],
         'inputs': ['TP', 'TN', 'Tx', 'Rest', 'Ar', 'OP', 'A', 'G2', 'B', 'Cc']},
        {'desc': 'ArbPS', 'otype': 'CMOT_Float3', 'code': code('ArbPS.hlsl'),
         'inputs': ['VN', 'AR', 'LP', 'VL', 'LL', 'WP', 'CP', 'LW', 'F', 'Sh', 'Sh2',
                    'AmbBot', 'AmbTop', 'Mid', 'Alt', 'Lit', 'Term', 'Rim', 'SkyHor']}],
    'map': {'TP': 'TexPos', 'TN': 'TexNrm', 'Tx': 'H_UV1', 'Rest': 'H_LP', 'Ar': 'H_UV0', 'OP': 'H_OP', 'A': 'GrowA', 'G2': 'GrowB', 'B': 'VatB',
            'Cc': 'VatC', 'VN': 'VI_N', 'AR': 'H_UV0', 'LP': 'TR_P', 'VL': 'TR_V', 'LL': 'TR_L', 'WP': 'H_WP', 'CP': 'H_CP',
            'LW': 'LightDir', 'F': 'FormF'},
    'vec4': ['GrowA', 'GrowB', 'VatB', 'VatC', 'FormF', 'Sh', 'Sh2'],
    'wires': [['ArbVS', '', 'TR_WPO', 'None'], ['ArbVS', 'NOut', 'VI_N', 'VS'], ['H_WP', '', 'TR_P', 'None'],
              ['H_CV', '', 'TR_V', 'None'], ['LightDir', '', 'TR_L', 'None']],
    'outputs': [['TR_WPO', '', 'MP_WorldPositionOffset'], ['ArbPS', '', 'MP_EmissiveColor']],
}
fondo = {
    'name': 'M_ArbFondo_SC', 'folder': FOLDER + '/Materials',
    'flags': {'shadingModel': 'MSM_Unlit', 'blendMode': 'BLEND_Opaque', 'twoSided': True, 'FloatPrecisionMode': 'MFPM_Full'},
    'params': [('IsSky', 'scalar', 0.0), ('Haze', 'scalar', 55.0), ('LightDir', 'vector', LD),
               ('SkyTop', 'vector', lin(P['skyTop'])), ('SkyHor', 'vector', lin(P['skyHor'])), ('Lit', 'vector', lin(P['light'])),
               ('Sand', 'vector', lin(P['sand'])), ('SandDark', 'vector', lin(P['sandDark']))],
    'helpers': [('H_WP', 'MaterialExpressionWorldPosition', None), ('H_CP', 'MaterialExpressionCameraPositionWS', None)],
    'customs': [{'desc': 'ArbFondoPS', 'otype': 'CMOT_Float3', 'code': code('ArbFondoPS.hlsl'),
                 'inputs': ['WP', 'CP', 'LW', 'IsSky', 'Haze', 'SkyTop', 'SkyHor', 'Lit', 'Sand', 'SandDark']}],
    'map': {'WP': 'H_WP', 'CP': 'H_CP', 'LW': 'LightDir'},
    'vec4': [], 'wires': [], 'outputs': [['ArbFondoPS', '', 'MP_EmissiveColor']],
}
for sp in (bush, fondo):
    json.dump(sp, open(os.path.join(OUT, 'spec_' + sp['name'] + '.json'), 'w', encoding='utf-8'))
mi = {}
for t, m in forms.items():
    fv = form_vals(m)
    mi['MI_Arb%s_SC' % t] = {'parent': FOLDER + '/Materials/M_Arbusto_SC.M_Arbusto_SC',
                             'tex': {'TexPos': TEX + 'T_Arb%sPos2_SC.T_Arb%sPos2_SC' % (t, t), 'TexNrm': TEX + 'T_Arb%sNrm2_SC.T_Arb%sNrm2_SC' % (t, t)},
                             'vec': fv, 'extent': m['extent'], 'pivot_cm': fv['VatB'][1]}
mi['MI_ArbCielo_SC'] = {'parent': FOLDER + '/Materials/M_ArbFondo_SC.M_ArbFondo_SC', 'tex': {}, 'vec': {}, 'scalar': {'IsSky': 1.0}}
json.dump(mi, open(os.path.join(OUT, 'mi_values.json'), 'w', encoding='utf-8'), indent=1)
print('ok', [k for k in mi], fv0)
