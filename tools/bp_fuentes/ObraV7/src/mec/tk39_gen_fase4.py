# tk39_gen_fase4.py (MEC 20:30) · TK-39: la punta es la PERLA del mando v2 (ParaImportar/MandoV2: piezas.json 'perla').
#  - Punta = SM_Mando2Perla_SC + MI_Mando2_SC, colgada de la RAIZ del mando R (Obj0) en PuntaPose = centro de la perla
#    (Blender (0,0077; -0,05996; 0,01065) m -> Unreal (0,77; 5,996; 1,065) cm), eje +X hacia 'adelante' (0,0117; 0,981; 0,1937):
#    yaw 89,32 · pitch 11,17 · escala 1 (la escala del mando ya esta en el actor).
#  - Visible solo con el mando R en la mano Y armado (Fase 2): mientras arma, la perla la muestra el SK (hueso 'perla', 1,08-1,50 s).
#  - Se tine del pincel: ColorPincel = KeyColors[SelectedColor] del arte (lo escribe Paleta, unico escritor).
import json, math, tk39_gen as g, tk39_gen_fase2 as f2, tk39_gen_fase3 as f3
from tk39_gen import V, C
f = (0.0117, 0.981, 0.1937)
YAW = round(math.degrees(math.atan2(f[1], f[0])), 3); PITCH = round(math.degrees(math.asin(f[2] / math.sqrt(sum(v * v for v in f)))), 3)
PUNTA = {'location': {'x': 0.77, 'y': 5.996, 'z': 1.065}, 'rotation': {'pitch': PITCH, 'yaw': YAW, 'roll': 0.0}, 'scale': {'x': 1, 'y': 1, 'z': 1}}
def dsl_init():
    s = f3.dsl_init()[:-1]
    s += '\n  (Transformation|AttachComponentToComponent %s (Actor|GetComponentbyClass %s "/Script/Engine.SceneComponent"))\n' % (C('Punta'), V('Obj0'))
    s += '  (Transformation|SetRelativeTransform %s %s))' % (C('Punta'), V('PuntaPose'))
    return s
def dsl_tick():
    s = f3.dsl_tick()
    old = '  (Rendering|SetVisibility %s (== %s 2))\n' % (C('Punta'), V('Est0'))
    assert old in s
    return s.replace(old, '  (Rendering|SetVisibility %s (and (== %s 2) (== (Class|BPCArmadoV7SC|GetFase %s) 2)))\n' % (C('Punta'), V('Est0'), V('Arm0')))
def dsl_paleta(tinte=True):
    s = f3.dsl_paleta()
    if not tinte: return s
    marca = '    (Variables|Default|SetPalPrevC _c)\n'
    assert marca in s
    t = ('    (Rendering|Material|SetVectorParameterValueOnMaterials %s "ColorPincel" (Math|Conversions|ToVector(LinearColor) '
         '(Utilities|Array|Get (Class|BPDrawPaletteSC|GetKeyColors _pal) (Class|BPDrawPaletteSC|GetSelectedColor _pal))))\n') % C('Punta')
    return s.replace(marca, t + marca)
if __name__ == '__main__':
    F = {'LabInit': dsl_init(), 'LabPawn': g.dsl_pawn(), 'LabTick': dsl_tick(), 'Paleta': dsl_paleta(), 'PaletaSinTinte': dsl_paleta(False).replace('(fn Paleta ', '(fn Paleta ')}
    out = {'funcs': [[n, c, [('Dt', 'float')] if n.startswith('Paleta') else []] for n, c in F.items()], 'punta': PUNTA, 'reescribir': ['LabInit', 'LabPawn', 'LabTick', 'Paleta']}
    json.dump(out, open('../../out/tk39_dsl_f4.json', 'w', encoding='utf-8'))
    print({n: (c.count('('), c.count(')')) for n, c in F.items()}, PUNTA['rotation'])
