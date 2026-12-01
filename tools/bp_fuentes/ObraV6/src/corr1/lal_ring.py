# lal_ring.py (cierre CORR1): anillo del Hall, Obra original y V6, misma camara (-game -nohmd), 1 y 3 s despues de que nace.
import sys
from lado_a_lado import corrida
O = '/Game/SoulCharger/Obra/L_SoulCharger_Obra'; V = '/Game/SoulCharger/ObraV6/L_SoulCharger_V6'
q = sys.argv[1:] or ['obra', 'v6']
if 'obra' in q: corrida('obra_ring', O, ['-ObraSmoke'], 'anillo del Hall alrededor del alma', [1.0, 3.0], tope=240)
if 'v6' in q: corrida('v6_ring', V, ['-V6Auto'], 'SOUL6 BornObra', [1.0, 3.0], tope=240)
