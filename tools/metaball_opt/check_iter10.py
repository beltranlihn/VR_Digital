"""check_iter10.py - malla con 10 pasos de trazado contra 12 (sombreado completo, 1200 px, MSAA ~4x): p99 en cuerpo y borde."""
import numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import run_shading as rs, mb_mesh
def _rm(P,R,k,cam,tanh,w,h,level=5,variant='cell',nTrace=24,nNewton=2,delta=0.0,iso=0.0):
    dirs,F=mb_mesh.ico(level); V=np.zeros((P.shape[0]*dirs.shape[0],3))
    mb_mesh.build_vertices(dirs,P,R,k,iso,nTrace,nNewton,variant=='cell',V)
    zb=np.zeros((h,w)); pb=np.zeros((h,w,3)); ib=np.zeros((h,w),dtype=np.int64)
    mb_mesh.rasterize(V,F,dirs.shape[0],cam,tanh,w,h,P,R,k,False,delta,zb,pb,ib); _rm.last_pb=pb
    return ib>=0,None,ib,None,zb
rs.render_mesh=_rm
def img(T,S,On,g,m,nt):
    P,R,k,br,rad=rs.state(T,S,On)
    msk,_,ib,_,zb=_rm(P,R,k,rs.CAM,rs.TANH,2400,2400,5,'cell',nTrace=nt,iso=rad*0.02)
    pb=_rm.last_pb; from mb_shading import BlobShade,BlobNormalFD,to_srgb
    emi=np.zeros((2400,2400,3)); emi[msk]=BlobShade(pb[msk],BlobNormalFD(pb[msk],P,R,k,rad),g,m,br)
    lin=np.where(msk[...,None],emi,rs.BG).reshape(1200,2,1200,2,3).mean(axis=(1,3)); cov=msk.reshape(1200,2,1200,2).mean(axis=(1,3))
    return to_srgb(lin),cov
for name,T,S,On,g,m in [('reposo',75.0,0,0,6.0,.25),('inhalar',75.0,1,1,2.0,.25),('exhalar',75.0,-1,1,11.0,.25),('union',23.95,0,0,4.0,.25),('cuello',68.84,-0.3,1,4.0,.95)]:
    a,ca=img(T,S,On,g,m,12); b,cb=img(T,S,On,g,m,10)
    c=rs.color_metrics(a,b,ca,cb); print('%-8s cuerpo p99 %.2f  borde p99 %.2f  max %.1f'%(name,c['cuerpo']['p99'],c['borde']['p99'],np.abs(a-b).max()*255))
