import sys
from PIL import Image
n=sys.argv[1]
ims=[Image.open(f'{n}_{i}.png') for i in range(4)]
w,h=ims[0].size; s=0.5
ims=[i.resize((int(w*s),int(h*s))) for i in ims]
W,H=ims[0].size; c=Image.new('RGB',(W*2,H*2))
for k,i in enumerate(ims): c.paste(i,((k%2)*W,(k//2)*H))
c.save(f'{n}_grid.png')
