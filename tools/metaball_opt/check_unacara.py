"""check_unacara.py - una sola cara (culling de caras traseras) contra dos caras, con el sombreado completo: p99 cuerpo/borde.
Prueba los dos sentidos de giro; el correcto es el que da ~0 (el otro muestra el interior)."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import run_shading as rs, mb_mesh
from mb_shading import BlobShade, BlobNormalFD, to_srgb
def img(T,S,On,g,m,cull):
    P,R,k,br,rad=rs.state(T,S,On); dirs,F=mb_mesh.ico(5)
    V=np.zeros((6*len(dirs),3)); mb_mesh.build_vertices(dirs,P,R,k,rad*0.02,10,2,True,V)
    zb=np.zeros((2400,2400)); pb=np.zeros((2400,2400,3)); ib=np.zeros((2400,2400),dtype=np.int64)
    mb_mesh.rasterize(V,F,len(dirs),rs.CAM,rs.TANH,2400,2400,P,R,k,False,0.0,zb,pb,ib,cull)
    msk=ib>=0; emi=np.zeros((2400,2400,3)); emi[msk]=BlobShade(pb[msk],BlobNormalFD(pb[msk],P,R,k,rad),g,m,br)
    lin=np.where(msk[...,None],emi,rs.BG).reshape(1200,2,1200,2,3).mean(axis=(1,3)); cov=msk.reshape(1200,2,1200,2).mean(axis=(1,3))
    return to_srgb(lin),cov
for name,T,S,On,g,m in [('reposo',75.0,0,0,6.0,.25),('inhalar',75.0,1,1,2.0,.25),('exhalar',75.0,-1,1,11.0,.25),('union',23.95,0,0,4.0,.25),('cuello',68.84,-0.3,1,4.0,.95)]:
    a,ca=img(T,S,On,g,m,0)
    for cull in (1,-1):
        b,cb=img(T,S,On,g,m,cull); c=rs.color_metrics(a,b,ca,cb)
        print('%-8s cull %+d  cuerpo p99 %.2f  borde p99 %.2f  px_dif>2 %d'%(name,cull,c['cuerpo']['p99'],c['borde']['p99'],int((np.abs(a-b).max(axis=2)*255>2).sum())))
