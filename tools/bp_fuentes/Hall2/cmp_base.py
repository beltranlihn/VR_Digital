import sys, os
from PIL import Image, ImageChops, ImageDraw
R, tag = sys.argv[1], sys.argv[2]
ref = Image.open(r'C:\Users\beltr\AppData\Local\Temp\claude\a244a1d7417de3b6\13762307-9df3-421c-8a78-38782b479a3a\images\10.jpg').convert('RGB')
fs = ['base_foto.png', 'base_arriba.png', 'base_derecha.png', 'base_izquierda.png']
ims = [Image.open(os.path.join(R, 'base', f)).convert('RGB') for f in fs]
# comparación: foto | mío (misma cámara) | superposición ; abajo: arriba | derecha | izquierda
ov = Image.blend(ref, ims[0], 0.5)
S = Image.new('RGB', (750 * 3, 484 * 2))
S.paste(ref, (0, 0)); S.paste(ims[0], (750, 0)); S.paste(ov, (1500, 0))
for i, im in enumerate(ims[1:]):
    S.paste(im, (750 * i, 484))
d = ImageDraw.Draw(S)
for i, t in enumerate(['FOTO', 'ESTUDIO (misma camara)', 'SUPERPOSICION 50%', 'ARRIBA', 'DESDE LA DERECHA', 'DESDE LA IZQUIERDA']):
    d.text((750 * (i % 3) + 10, 484 * (i // 3) + 8), t, fill=(255, 255, 0))
S.save(os.path.join(R, f'base_{tag}.png'))
import numpy as np


def bbox(im, y0):
    a = np.asarray(im.convert('HSV')).astype(float) / 255
    m = (a[..., 1] < 0.16) & (a[..., 2] > 0.25); m[:y0] = False
    cols = np.nonzero(m.sum(0) > 3)[0]; rows = np.nonzero(m.sum(1) > 3)[0]
    return int(cols.min()), int(cols.max()), int(rows.min()), int(rows.max())


print('bbox foto', bbox(ref, 158), 'estudio', bbox(ims[0], 0))
# recorte ampliado foto vs estudio (la zona del plato)
box = (90, 150, 660, 390)
Z = Image.new('RGB', ((box[2] - box[0]) * 2, (box[3] - box[1]) * 2 * 2))
Z.paste(ref.crop(box).resize(((box[2] - box[0]) * 2, (box[3] - box[1]) * 2)), (0, 0))
Z.paste(ims[0].crop(box).resize(((box[2] - box[0]) * 2, (box[3] - box[1]) * 2)), (0, (box[3] - box[1]) * 2))
Z.save(os.path.join(R, f'base_{tag}_zoom.png'))
print('cmp ok', tag)
