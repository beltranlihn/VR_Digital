# reverso_diff.py (MAT) · compara el BC nuevo de ART (reverso lila) con el aprobado, sin Unreal.
# Uso: python reverso_diff.py <png_nuevo>   -> cuantos texels cambian, de que color a que color, y la caja de UV que ocupan.
# Lo que se ve de frente y de lado no tiene que cambiar: solo blanco del cuerpo (#EEEBE6 / #ECE9E4) -> lila del reverso.
import sys
import numpy as np
from PIL import Image
VIEJO = r"C:\Users\beltr\Desktop\Alma Digital Studio\Projects\VR Unreal\VR_Test\Saved\ClaudeScripts\ParaImportar\PaletaDibujo\T_PaletteTerr4_BC.png"
a = np.asarray(Image.open(VIEJO).convert("RGB")).astype(int)
b = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(int)
print("tamanos", a.shape, b.shape)
d = np.abs(a - b).max(-1)
m = d > 2
print("texels que cambian: %d (%.2f %%)" % (m.sum(), 100.0 * m.mean()))
if m.any():
    ys, xs = np.nonzero(m)
    print("caja UV (u0,v0,u1,v1):", [round(xs.min() / a.shape[1], 3), round(ys.min() / a.shape[0], 3), round(xs.max() / a.shape[1], 3), round(ys.max() / a.shape[0], 3)])
    for nom, img in (("antes", a), ("despues", b)):
        cols, cnt = np.unique(img[m], axis=0, return_counts=True)
        o = np.argsort(-cnt)[:5]
        print(nom, [("#%02X%02X%02X" % tuple(cols[i]), round(cnt[i] / m.sum(), 3)) for i in o])
    blanco = (np.abs(a - np.array([236, 233, 228])).max(-1) < 12)
    print("de lo que cambia, era blanco del cuerpo: %.3f" % (blanco[m].mean()))
    print("cambios chicos (<=8 niveles, ruido de rehorneado): %.3f" % ((d[m] <= 8).mean()))
