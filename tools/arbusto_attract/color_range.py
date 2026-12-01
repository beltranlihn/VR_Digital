import sys; sys.path.insert(0,'tools/arbusto_attract')
from color_match import srgb_to_lab
import numpy as np; from PIL import Image
# bush-only statistics: pixels with chroma >= 18 (captures taken with a neutral grey sky/sand; reference as is)
for a in sys.argv[1:]:
    im=np.asarray(Image.open(a).convert('RGB').resize((480,270) if 'webp' in a else (480,360)),float)
    if 'webp' in a: im=im[110:]
    lab=srgb_to_lab(im).reshape(-1,3); C=np.hypot(lab[:,1],lab[:,2]); h=np.degrees(np.arctan2(lab[:,2],lab[:,1]))%360
    m=C>=18; L=lab[m,0]; C=C[m]; h=h[m]
    q=np.percentile(L,[5,20,50,80,95])
    def z(mm): return 'L %4.1f C %4.1f h %4.1f'%(np.median(L[mm]),np.median(C[mm]),np.median(h[mm]))
    print(a[-22:], 'n',m.sum(),'| L p5/p50/p95 %.0f/%.0f/%.0f range %.0f'%(q[0],q[2],q[4],q[4]-q[0]),'| dark20:',z(L<=q[1]),'| mid:',z((L>q[1])&(L<q[3])),'| light20:',z(L>=q[3]))
