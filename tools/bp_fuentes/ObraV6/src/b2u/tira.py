import base64, io, sys
from PIL import Image, ImageDraw
pre, n, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
labels = sys.argv[4].split(',') if len(sys.argv) > 4 else [str(i) for i in range(n)]
BOX = (318, 88, 1036, 650)
ims = []
for i in range(n):
    d = open('raw/%s%02d.txt' % (pre, i)).read()
    if d.startswith('{'): import ast; d = ast.literal_eval(d)['data']
    im = Image.open(io.BytesIO(base64.b64decode(d))).convert('RGB').crop(BOX)
    im = im.resize((im.width * int(__import__("os").environ.get("PCT","46")) // 100, im.height * int(__import__("os").environ.get("PCT","46")) // 100))
    dr = ImageDraw.Draw(im); dr.rectangle((0, 0, 110, 16), fill=(0, 0, 0)); dr.text((3, 2), labels[i], fill=(255, 255, 0))
    ims.append(im)
cols = int(__import__("os").environ.get("COLS","5")); w, h = ims[0].size; rows = (n + cols - 1) // cols
sheet = Image.new('RGB', (w * cols, h * rows))
for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out); print(sheet.size)
