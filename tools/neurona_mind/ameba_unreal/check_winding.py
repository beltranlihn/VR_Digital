# check_winding.py — with the triangles oriented as the exporter orients them (outward on the BASE shapes), how many of the
# triangles that lie ON THE SKIN (all 3 vertices within 1 % of a unit of the field's zero) face outward after the WPO?
# (Clamped vertices buried inside the body fold their triangles; those are hidden and do not count.)
import numpy as np
attr=np.fromfile('mesh_attr.f32',np.float32).reshape(-1,4).astype(float); idx=np.fromfile('mesh_idx.u32',np.uint32).reshape(-1,3).astype(int)
piece=np.round(attr[:,3]).astype(int); t=(piece>=5)&(((piece-5)%2)==0)
d=attr[:,:3]/np.maximum(np.linalg.norm(attr[:,:3],axis=1),1e-9)[:,None]
B=np.zeros((len(attr),3)); N=np.zeros_like(B)
B[~t]=d[~t]*0.3; N[~t]=d[~t]; B[t]=np.column_stack([-0.3+0.6*attr[t,0],0.08*attr[t,1],0.08*attr[t,2]]); N[t]=np.column_stack([0*attr[t,0],attr[t,1],attr[t,2]])
gn=np.cross(B[idx[:,1]]-B[idx[:,0]],B[idx[:,2]]-B[idx[:,0]]); fl=(gn*(N[idx].sum(1))).sum(1)<0
tri=idx.copy(); tri[fl]=tri[fl][:,[0,2,1]]
def field(rt, p):
    A=rt[0]; Bv=rt[1]; r2=rt[2]; g3=rt[3]
    res=np.full(len(p),1e5); gd=np.full(len(p),1e5); cg=-1; kg=1
    for j in range(89):
        typ=g3[j,2]
        if typ<0.5: dist=np.linalg.norm(p-A[j],axis=1)-r2[j,0]
        else:
            ba=Bv[j]-A[j]; pa=p-A[j]; h=np.clip((pa@ba)/(ba@ba+1e-12),0,1); q=pa-h[:,None]*ba
            dist=np.linalg.norm(q,axis=1)-(r2[j,0]+(r2[j,1]-r2[j,0])*h)
        def smin(a,b,k):
            hh=np.clip(0.5+0.5*(a-b)/k,0,1); return a+(b-a)*hh-k*hh*(1-hh)
        if g3[j,0]!=cg:
            if cg>=0: res=smin(res,gd,kg)
            cg=g3[j,0]; kg=g3[j,1]; gd=dist
        else: gd=smin(gd,dist,r2[j,2])
    return smin(res,gd,kg)
for c in range(5):
    rt=np.fromfile(f'port_rt_{c}.f32',np.float32).reshape(15,89,3).astype(float)
    S=np.fromfile(f'port_surf_{c}.f32',np.float32).reshape(-1,6).astype(float); P=S[:,:3]; NA=S[:,3:]
    f=field(rt,P); on=np.abs(f)<0.01
    g=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]); area=np.linalg.norm(g,axis=1)
    ok=(g*NA[tri].sum(1)).sum(1)>0
    m=on[tri].all(1)&(area>1e-8)
    print(f'case {c}: skin triangles {m.sum()} of {len(tri)}; outward {ok[m].mean():.4f} (area-weighted {area[m&ok].sum()/area[m].sum():.4f}); on-skin verts {on.mean():.3f}')
