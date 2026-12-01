import bpy, sys, json
import numpy as np
a=sys.argv[sys.argv.index('--')+1:]; blend, fbx = a
def grab(o):
    me=o.data; n=len(me.vertices)
    co=np.zeros(n*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    kb=me.shape_keys.key_blocks; sh={}
    for k in kb[1:]:
        c=np.zeros(n*3); k.data.foreach_get('co',c); d=c.reshape(-1,3)-co; sh[k.name]=d
    lt=np.zeros(len(me.polygons),dtype=np.int32); me.polygons.foreach_get('loop_total',lt)
    return co, sh, n, len(me.polygons), int((lt-2).sum())
bpy.ops.wm.open_mainfile(filepath=blend)
o=bpy.data.objects['SK_PaletteTerr4_SC']; S1=o.matrix_world.copy()
c1,s1,n1,p1,t1=grab(o)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=fbx)
o2=next(x for x in bpy.data.objects if x.type=='MESH' and x.data.shape_keys)
c2,s2,n2,p2,t2=grab(o2)
sc=o2.matrix_world.to_scale()[0]   # cm -> m
c2m=c2*sc
r={'blend':[n1,p1,t1],'fbx':[n2,p2,t2]}
if n1==n2:
    r['mismo_orden_max_mm']=round(float(np.abs(c1*1 - c2m).max())*1000,4)
    for k in s1:
        d1=np.linalg.norm(s1[k],axis=1); d2=np.linalg.norm(s2[k]*sc,axis=1)
        i1=set(np.nonzero(d1>1e-6)[0]); i2=set(np.nonzero(d2>1e-6)[0])
        r[k]=dict(v_blend=len(i1), v_fbx=len(i2), mismos_indices=i1==i2, dif_delta_mm=round(float(np.abs(s1[k]-s2[k]*sc).max())*1000,4))
print('ORD',json.dumps(r))
