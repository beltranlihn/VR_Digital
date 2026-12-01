# Texturas del texto del panel (MEC, V7-301, 2026-11-23). UV0 de la lamina = la ventana armada 131 x 69 cm, sin curvar.
# Formato que espera M_PanelInstrLamina_SC (MAT): R = cobertura (blanco = tinta), fondo negro.
# R19-a de REV: potencia de 2 (2048 x 1024) para que tenga mips (sin mips el texto titila en Quest). Se dibuja a la
# escala de la ventana (2048 x 1078, 1,9:1) y se reescala en vertical a 1024: la UV lo estira de vuelta y la letra no se deforma.
# Texto: GUION-V7.md §5.1 (NAR), una linea centrada en el tercio de arriba, mayuscula ~3,5 cm, largo <= 100 cm. Avenir.
import os
from PIL import Image, ImageDraw, ImageFont
W, H = 2048, 1078
PX_CM = W / 131.0                      # 15,6 px por cm
FONT = os.path.expandvars(r'%LOCALAPPDATA%\Microsoft\Windows\Fonts\Avenir Regular.ttf')
TEXTOS = {
    'Entering': 'Rest the sensor on your belly',
    'Recognizing': 'Place the sensor on your chest · stay still',
    'Attracting': 'Point · pull the trigger · place it',
    'Surrounding': 'Pick a color · draw with the trigger',
}
CAP_CM, MAXLEN_CM = 3.5, 100.0
out = []
for etapa, txt in TEXTOS.items():
    size = 40
    while True:   # el tamano que da la mayuscula pedida
        f = ImageFont.truetype(FONT, size)
        cap = f.getbbox('H')[3] - f.getbbox('H')[1]
        if cap >= CAP_CM * PX_CM: break
        size += 1
    bb = f.getbbox(txt)
    ancho = bb[2] - bb[0]
    while ancho > MAXLEN_CM * PX_CM:  # si no entra en 100 cm, se achica (no pasa con estos textos)
        size -= 1; f = ImageFont.truetype(FONT, size); bb = f.getbbox(txt); ancho = bb[2] - bb[0]
    img = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    cy = H / 6.0                        # centro del tercio de arriba
    d.text(((W - ancho) / 2 - bb[0], cy - (bb[1] + bb[3]) / 2), txt, font=f, fill=(255, 255, 255))
    img = img.resize((W, 1024), Image.LANCZOS)
    p = 'T_PanelTxt_%s.png' % etapa
    img.save(p)
    out.append((p, size, round(ancho / PX_CM, 1), round((f.getbbox('H')[3] - f.getbbox('H')[1]) / PX_CM, 2)))
for o in out: print('%s  fuente %d px  largo %.1f cm  mayuscula %.2f cm' % o)
