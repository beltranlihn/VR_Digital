import bpy, json
r={'obj':[], 'act':[]}
for o in bpy.data.objects:
    d=dict(n=o.name,t=o.type,p=o.parent.name if o.parent else None, s=[round(x,4) for x in o.scale], users=len(o.users_collection))
    if o.type=='MESH':
        d['v']=len(o.data.vertices); d['sk']=len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0
        d['mats']=[m.name if m else None for m in o.data.materials]; d['mods']=[m.type for m in o.modifiers]
    r['obj'].append(d)
for a in bpy.data.actions:
    r['act'].append([a.name, [round(x) for x in a.frame_range], a.use_fake_user, a.users])
r['unit']=bpy.context.scene.unit_settings.scale_length
print('INSPECT', json.dumps(r))
