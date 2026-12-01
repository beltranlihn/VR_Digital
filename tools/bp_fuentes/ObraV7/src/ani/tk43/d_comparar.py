# tk43 d_comparar (ANI, local, sin editor): px distintos (>10 de 255) entre pares de capturas del mismo encuadre + hoja lado a lado.
# Uso: python d_comparar.py t45_P30_0 t45_P30_1 t45_C4_0 t45_C4_1   (pares consecutivos; sin .png; en caps/win)
import sys, os
from PIL import Image
import numpy as np
W = os.path.join(os.path.dirname(__file__), '..', '..', '..', 'caps', 'win')
BOX = (480, 145, 1545, 1168)   # el viewport de PIE en la captura de grab_ventana
args = sys.argv[1:]
for a, b in zip(args[0::2], args[1::2]):
    A = Image.open(os.path.join(W, a + '.png')).convert('RGB').crop(BOX)
    B = Image.open(os.path.join(W, b + '.png')).convert('RGB').crop(BOX)
    D = np.abs(np.asarray(A).astype(int) - np.asarray(B).astype(int)).max(axis=2)
    print('%s vs %s: px>10 %d (%.2f%%)' % (a, b, (D > 10).sum(), 100 * (D > 10).mean()))
    hoja = Image.new('RGB', (A.width * 2 + 10, A.height))
    hoja.paste(A, (0, 0)); hoja.paste(B, (A.width + 10, 0))
    hoja.resize((hoja.width * 3 // 5, hoja.height * 3 // 5)).save(os.path.join(W, a + '_vs_' + b.split('_', 1)[-1] + '.png'))
