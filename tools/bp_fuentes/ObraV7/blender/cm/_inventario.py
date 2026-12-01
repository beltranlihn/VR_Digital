
import bpy, sys, json
p = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=p)
ms = [o for o in bpy.data.objects if o.type == 'MESH']
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE']
r = dict(mallas=[o.name for o in ms], huesos=sum(len(a.data.bones) for a in arm),
         formas=max([len(o.data.shape_keys.key_blocks) - 1 for o in ms if o.data.shape_keys] + [0]),
         tomas=sorted({a.name.split('|')[-1] for a in bpy.data.actions}),
         slots=sorted({m.name.split('.')[0] for o in ms for m in o.data.materials if m}),
         uv=[u.name for u in ms[0].data.uv_layers] if ms else [])
print('INV ' + json.dumps(r))
