# the amoeba's Custom bodies for check_hlsl.py: (stage, return type, inputs, additional outputs). 'TEX' = Texture Object input.
F3, F2, F1 = 'float3', 'float2', 'float'
SPEC = {
    'AmebaSkeleton.hlsl': ('ps', F3, [('UV', F2), ('Activity', F1), ('ShapeClock', F1), ('RowFlip', F1)], []),
    'AmebaWPO.hlsl': ('vs', F3, [('Tex', 'Texture2D'), ('WP', F3), ('Origin', F3), ('UV0', F2), ('UV1', F2), ('UV2', F2), ('ScaleCm', F1)], [('NA', F3)]),
    'AmebaPS.hlsl': ('ps', F3, [('NA', F3), ('ColorLight', F3), ('ColorShadow', F3), ('Brightness', F1), ('LightYaw', F1), ('LightPitch', F1)], []),
    'AmebaMotesWPO.hlsl': ('vs', F3, [('Tex', 'Texture2D'), ('WP', F3), ('Origin', F3), ('Cam', F3), ('CamR', F3), ('CamU', F3), ('UV0', F2), ('UV1', F2), ('UV2', F2), ('UV3', F2), ('ScaleCm', F1), ('Clock', F1), ('Amount', F1), ('SizeU', F1), ('DistU', F1), ('Twinkle', F1)], [('MC', F3)]),
    'AmebaMotesPS.hlsl': ('ps', 'float4', [('MC', F3), ('ColorLight', F3), ('Brightness', F1)], []),
}
SPEC['AmebaWPO_noarray.hlsl'] = SPEC['AmebaWPO.hlsl']
SPEC['AmebaMotesWPO_noarray.hlsl'] = SPEC['AmebaMotesWPO.hlsl']
# the QUEST amoeba (§10): the bake pass (a PS writing an RT) and the two light VS
T = 'Texture2D'
SPEC['AmebaBake.hlsl'] = ('ps', F3, [('Tex', T), ('Attr', T), ('Clock', F1)], [])
SPEC['AmebaQWPO.hlsl'] = ('vs', F3, [('SurfA', T), ('SurfB', T), ('Blend', F1), ('WP', F3), ('Origin', F3), ('UV0', F2), ('UV1', F2), ('ScaleCm', F1)], [('NA', F3)])
SPEC['AmebaQMotesWPO.hlsl'] = ('vs', F3, [('SurfA', T), ('SurfB', T), ('Blend', F1), ('WP', F3), ('Origin', F3), ('Cam', F3), ('CamR', F3), ('CamU', F3), ('UV0', F2), ('UV1', F2), ('UV2', F2), ('ScaleCm', F1), ('Clock', F1), ('Amount', F1), ('SizeU', F1), ('DistU', F1), ('Twinkle', F1)], [('MC', F3)])
