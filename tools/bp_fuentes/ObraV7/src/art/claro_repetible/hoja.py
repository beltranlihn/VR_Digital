import sys, os
from PIL import Image, ImageDraw
D = sys.argv[1]
def sheet(names, labels, out):
    ims = [Image.open(os.path.join(D, n)).convert('RGB').resize((800, 450)) for n in names]
    W = Image.new('RGB', (1600, 900 if len(ims) > 2 else 450), (20, 20, 20))
    for i, (im, lb) in enumerate(zip(ims, labels)):
        x, y = (i % 2) * 800, (i // 2) * 450
        W.paste(im, (x, y)); d = ImageDraw.Draw(W); d.rectangle((x + 8, y + 8, x + 250, y + 34), fill=(20, 20, 20)); d.text((x + 14, y + 14), lb, fill=(230, 230, 230))
    W.save(os.path.join(D, out))
sheet(['slide_fwd_s000.0.png', 'slide_fwd_s008.0.png', 'slide_fwd_s016.0.png', 'slide_fwd_s024.0.png'],
      ['forward  s = 0', 'forward  s = L/3 (8 m)', 'forward  s = 2L/3 (16 m)', 'forward  s = L (24 m) = s 0'], 'HOJA_adelante.png')
sheet(['slide_right_s000.0.png', 'slide_right_s008.0.png', 'slide_right_s016.0.png', 'diff_0_L.png'],
      ['right  s = 0', 'right  s = L/3', 'right  s = 2L/3', 'red: s 0 vs s L, diff > 8/255'], 'HOJA_lado.png')
