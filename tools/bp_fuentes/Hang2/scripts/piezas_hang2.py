# piezas_hang2.py — writes ParaImportar/Hang2/piezas.json from gen_hang2's report and the lab's export.
#   python piezas_hang2.py <ParaImportar/Hang2> <hang2_export.json>
import json, os, sys
D, EXF = sys.argv[1], sys.argv[2]
R = json.load(open(os.path.join(D, '_report.json')))
EX = json.load(open(EXF, encoding='utf-8'))
P = EX['P']; TL = EX['timeline']
keys_mat = ['shapeAmp', 'shapeFreq', 'detail', 'warp', 'react', 'swell', 'shiver', 'shiverFreq', 'dent', 'dentW', 'rimMargin', 'rippleAmp',
            'rippleSpeed', 'rippleWidth', 'rippleDecay', 'ripple2', 'innerLight', 'rimGrow', 'rippleLight', 'rough', 'normalSoft', 'shadowLift',
            'grain', 'grainScale', 'velvet', 'midPos', 'termPos', 'termWidth', 'termStr', 'cavity', 'rimPow', 'rimStr', 'ambAmt', 'sheen',
            'lightAz', 'lightEl', 'wrap', 'restPale', 'tintRest', 'glowTint', 'chanRest', 'chanGain', 'visDecay', 'pressDepth', 'pressHz',
            'sympathetic', 'speedBoost', 'shapeSpeed']
pj = dict(
    fuente='web/hang-lab version A (botones de piel de Alma en nidos, perfil Neotone), valores del lab; gen_hang2.py',
    unidades='cm (UnitScaleFactor 1)',
    ejes='lab (x, y arriba, z hacia el jugador) -> Unreal (x, z, y): el jugador (la nota mas grave) queda hacia +Y; origen = centro de la base',
    piedra=dict(asset='SK_Hang2_SC', triangulos=R['SK_Hang2_SC']['tris'], caja_cm=R['SK_Hang2_SC']['box_cm'],
                huesos=['root', 'ding_plato'] + [f'petalo_{k}' for k in range(1, 9)] + ['aro', 'espalda'],
                animaciones=dict(armado=dict(s=R['stone_anim']['armado_s'], cuadros=R['stone_anim']['frames']),
                                 desarmado=dict(s=R['stone_anim']['desarmado_s'], cuadros=R['stone_anim']['frames_des']), fps=60)),
    entrada_s=dict(aro=TL['rim'], petalos=TL['petals'], plato_ding=TL['center'], espalda=TL['back'],
                   botones=[b['brote_s'] for b in R['buttons']], total=TL['end']),
    botones=R['buttons'],
    material_boton=dict(fuente='web/hang-lab/shaders.js (vs_blob, fs_blob, shapeAt, skinW, ripples) + web/alma-lab/matte.js',
                        valores={k: P[k] for k in keys_mat if k in P},
                        colores={k: P[k] for k in ['cLight', 'cMid', 'cShadow', 'cTerm', 'cRim', 'cAmbTop', 'cAmbBot', 'cGlow', 'sGap'] if k in P}),
)
json.dump(pj, open(os.path.join(D, 'piezas.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
os.remove(os.path.join(D, '_report.json'))
print('ok', R['SK_Hang2_SC'], R.get('stone_tris'), R.get('dec_verts'))
