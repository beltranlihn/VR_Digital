# tk74_gen.py (MEC) · TK-74: los objetos del lab salen al Play donde se ven en el editor.
# Causa: BP_ObjetosLab_SC dibuja las vistas previas (PF0..4) con Base<k> como transformada RELATIVA al actor, pero al Play
#   spawnea los objetos con Base<k> como transformada de MUNDO. Con el actor en el origen coincidian; Beltran lo movio a
#   (45, -295, 0) -> las vistas previas se fueron con el actor y los objetos siguieron saliendo al frente.
# Arreglo (criterio de Beltran: todo lo que aparece al Play se arrastra en el editor): un TargetPoint por objeto (Lab_MandoR,
#   Lab_MandoL, Lab_Sensor1, Lab_Sensor2, Lab_Paleta), colocado donde hoy se ve su vista previa; perillas PuntoLab0..4 de la
#   instancia. Al BeginPlay, LabMundo (antes de LabInit) hace Base<k> = transformada del TargetPoint (o, sin punto, Base<k>
#   compuesta con el actor). En el editor, LabPrev pone la vista previa PF<k> sobre su punto (se refresca al tocar el actor del lab).
import json, os
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'out')
def G(n): return '(Variables|Default|Get%s)' % n
F = {}
for k in range(5):
    F['LabMundo%d' % k] = ('(fn LabMundo%d ()\n  (Utilities|IsValid %s\n    (:"Is Valid" (Variables|Default|SetBase%d (Transformation|GetActorTransform :self %s)))\n'
                           '    (:"Is Not Valid" (Variables|Default|SetBase%d (Math|Transform|ComposeTransforms %s (Transformation|GetActorTransform))))))'
                           % (k, G('PuntoLab%d' % k), k, G('PuntoLab%d' % k), k, G('Base%d' % k)))
    F['LabPrevPF%d' % k] = ('(fn LabPrevPF%d ()\n  (Utilities|IsValid %s\n    (:"Is Valid" (Transformation|SetWorldTransform %s (Transformation|GetActorTransform :self %s)))\n'
                            '    (:"Is Not Valid" (Transformation|SetRelativeTransform %s %s))))'
                            % (k, G('PuntoLab%d' % k), G('PF%d' % k), G('PuntoLab%d' % k), G('PF%d' % k), G('Base%d' % k)))
F['LabMundo'] = '(fn LabMundo ()\n' + '\n'.join('  (CallFunction|LabMundo%d)' % k for k in range(5)) + ')'
for n, c in F.items():
    assert c.count('(') == c.count(')'), n
json.dump(F, open(os.path.join(O, 'tk74_funcs.json'), 'w'), indent=1)
# LabPrev: la lectura de hoy con las 5 lineas SetRelativeTransform PF<k> Base<k> cambiadas por la llamada LabPrevPF<k>
ORIG = open(os.path.join(O, 'tk74_labprev_orig.txt')).read()
NEW = ORIG
for k in range(5):
    old = '(Transformation|SetRelativeTransform (Variables|Default|GetPF%d) (Variables|Default|GetBase%d))' % (k, k)
    assert NEW.count(old) == 1, k
    NEW = NEW.replace(old, '(CallFunction|LabPrevPF%d)' % k)
open(os.path.join(O, 'tk74_labprev_new.txt'), 'w').write(NEW)
print('ok', len(F), len(NEW))
