import bpy
import numpy as np
o=bpy.data.objects['SK_PaletteTerr4_SC']; me=o.data
kb=o.shape_key_add(name='prueba_30cm', from_mix=False)
n=len(me.vertices); c=np.zeros(n*3); me.shape_keys.key_blocks[0].data.foreach_get('co',c); c=c.reshape(-1,3)
# solo los vértices del plato (hueso root): +30 cm en Z
g=o.vertex_groups.get('root'); m=np.zeros(n,bool)
for v in me.vertices:
    for gg in v.groups:
        if gg.group==g.index and gg.weight>0.5: m[v.index]=True
c[m,2]+=0.30
kb.data.foreach_set('co',c.ravel()); kb.value=0.0
print('ADDKEY plato', int(m.sum()))
