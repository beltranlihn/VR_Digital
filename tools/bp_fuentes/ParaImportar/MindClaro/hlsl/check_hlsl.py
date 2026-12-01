# check_hlsl.py — compile every Custom-node body of this folder with dxc, wrapped the way Unreal wraps a Custom node
# (a function with the inputs as arguments, the additional outputs as inout, and a Parameters struct with SvPosition).
# It catches syntax / type / undeclared-name errors before the Director pastes the code. It does NOT prove the look.
#   python check_hlsl.py            (needs dxc.exe from the Windows SDK)   ·   SPIRV=1 python check_hlsl.py  (+ Vulkan)
import os, subprocess, sys, tempfile, glob, re

DXC = None
for c in glob.glob(r'C:\Program Files (x86)\Windows Kits\10\bin\*\x64\dxc.exe'):
    DXC = c
HERE = os.path.dirname(os.path.abspath(__file__))
F3, F2, F1, F4 = 'float3', 'float2', 'float', 'float4'
SPEC = {
    'ClaroWPO.hlsl': ('vs', F3, [('WP', F3), ('Head', F3), ('NW', F3), ('UV1', F2), ('UV2', F2), ('UV3', F2), ('UV4', F2),
                                 ('AdvanceCm', F1), ('SwellAmt', F1), ('SwellSize', F1), ('StalkSway', F1), ('Ph', F4),
                                 ('SwayAmtCm', F1)], [('NL', F3), ('PX', F1)]),
    'ClaroPS.hlsl': ('ps', F3, [('WP', F3), ('Head', F3), ('Cam', F3), ('NL', F3), ('PX', F1), ('UV0', F2), ('UV1', F2),
                                ('UV3', F2), ('UV4', F2)] + [(n, F3) for n in 'ColShadow ColMid ColLit ColRim ColSSS'.split()] +
                    [(n, F1) for n in 'LightDistCm LightSideCm LightUpCm LightFallCm Wrap AmbTop AmbBot OccAmt ShadowAmt RimAmt RimPow SSSAmt'.split()] +
                    [(n, F3) for n in 'HazeDark HazeFar HazeGlow'.split()] +
                    [(n, F1) for n in 'FogStartCm FogDistCm FogMax FogLow GlowAz GlowEl GlowPow GlowAmt GlowStretch AdvanceCm PulseAmt PulseGapCm PulseWidthCm DitherAmt'.split()], []),
    'ClaroSkyPS.hlsl': ('ps', F3, [('WP', F3), ('Cam', F3), ('HazeDark', F3), ('HazeFar', F3), ('HazeGlow', F3)] +
                        [(n, F1) for n in 'GlowAz GlowEl GlowPow GlowAmt GlowStretch DitherAmt'.split()], []),
}
EXTRA = {}   # filled by the amoeba files (same format) when they exist
try:
    from check_spec_ameba import SPEC as SA
    SPEC.update(SA)
except ImportError:
    pass

ok = True
for fn, (stage, ret, ins, outs) in SPEC.items():
    p = os.path.join(HERE, fn)
    if not os.path.exists(p):
        print('MISSING', fn); ok = False; continue
    body = open(p, encoding='utf-8').read()
    args = ['FParams Parameters'] + [f'{t} {n}' for n, t in ins] + [f'inout {t} {n}' for n, t in outs]
    decl_outs = ''.join(f'  {t} {n} = ({t})0;\n' for n, t in outs)
    call = ', '.join(['P'] + [('G_' + n if t == 'Texture2D' else f'({t})0.5') for n, t in ins] + [n for n, t in outs])
    sink = ' + '.join(['r.x'] + [f'dot({n}, {n})' if t != F1 else n for n, t in outs])
    tex = ''.join(f'Texture2D G_{n};\n' for n, t in ins if t == 'Texture2D')
    src = (f'struct FParams {{ float4 SvPosition; }};\n{tex}'
           f'{ret} CustomExpression0({", ".join(args)})\n{{\n{body}\n}}\n'
           f'float4 main(float4 sv : SV_Position) : {"SV_Target" if stage == "ps" else "TEXCOORD0"}\n{{\n'
           f'  FParams P; P.SvPosition = sv;\n{decl_outs}  {ret} r = CustomExpression0({call});\n'
           f'  return float4(r.x, {sink}, 0, 1);\n}}\n')
    with tempfile.NamedTemporaryFile('w', suffix='.hlsl', delete=False) as f:
        f.write(src); tmp = f.name
    prof = 'ps_6_0' if stage == 'ps' else 'vs_6_0'
    r = subprocess.run([DXC, '-T', prof, '-E', 'main', tmp], capture_output=True, text=True)
    if os.environ.get('SPIRV'):      # SPIRV=1: also compile to SPIR-V (the Quest's Vulkan path) and report errors. Neither the
        # Windows SDK's dxc nor UE 5.8's dxcompiler.dll have SPIR-V codegen: DXC_SPIRV = the dxc.exe of a Vulkan SDK (not installed here)
        r2 = subprocess.run([os.environ.get('DXC_SPIRV', DXC), '-spirv', '-T', prof, '-E', 'main', tmp], capture_output=True, text=True)
        if r2.returncode != 0: print('SPIR-V FAIL', fn, *(r2.stderr or '').splitlines()[:6], sep='\n  '); ok = False
    err = [l for l in (r.stderr or '').splitlines() if 'error' in l or 'warning' in l]
    # LOCAL ARRAYS that survive optimisation (an 'alloca' in the DXIL) = memory indexed at run time. In the Quest that pattern
    # drew Breath's metaball in one eye only: the VS variants for the Quest must show 0.
    allocas = [l.strip() for l in (r.stdout or '').splitlines() if ' alloca ' in l]
    info = f'   [local arrays indexed at run time: {len(allocas)}]' + (' ' + '; '.join(a[:60] for a in allocas[:3]) if allocas else '')
    print(('OK   ' if r.returncode == 0 else 'FAIL ') + fn + info, *err[:12], sep='\n  ')
    ok &= r.returncode == 0
    os.unlink(tmp)
sys.exit(0 if ok else 1)
