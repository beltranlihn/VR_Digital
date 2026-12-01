# 4K product shots of an approved .blend, orbiting its saved camera (keeps the file's own world and lights).
# Never saves the .blend. Headless only:
#   blender -b <file.blend> --python tools/hang_visual/render_producto_4k.py -- <out_dir> <prefix> [samples]
import bpy, sys, os, math
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, PREFIX = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 160
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
    for d in prefs.devices: d.use = True
    sc.cycles.device = 'GPU'
except Exception as e:
    print('GPU setup failed:', e)
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 3840, 2160, 100
sc.render.image_settings.file_format = 'PNG'
sc.render.film_transparent = False

# bounds of everything that renders (meshes)
objs = []
for o in sc.objects:
    if o.type == 'MESH' and not o.hide_render and not any(k in o.name.lower() for k in ('ground', 'floor', 'plane', 'backdrop', 'fondo', 'suelo', 'piso', 'wave', 'onda', 'ring', 'anillo')):
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        size = (Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb))) - Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))).length
        objs.append((o, bb, size))
sizes = sorted(s for _, _, s in objs)
med = sizes[len(sizes) // 2] if sizes else 1
pts = [p for o, bb, s in objs if s <= med * 4 for p in bb]
print('FRAMING', [o.name for o, bb, s in objs if s <= med * 4][:20])
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
C = (lo + hi) / 2
R = (hi - lo).length / 2

cam = sc.camera
base = (cam.matrix_world.translation - C)
dist0 = base.length
az0 = math.atan2(base.y, base.x)
el0 = math.asin(max(-1, min(1, base.z / dist0)))
cam.data.lens_unit = 'MILLIMETERS'
lens = 60.0
cam.data.lens = lens
# distance so the object fills ~70% of the frame height
fov_v = 2 * math.atan(cam.data.sensor_width * 9 / 16 / (2 * lens))
D = R / math.tan(fov_v / 2) * 1.2

views = [(0, 0, 1.0), (-35, 4, 1.0), (35, -4, 1.0), (0, 28, 1.05), (-60, 12, 1.1), (15, 2, 0.55)]
for i, (daz, del_, k) in enumerate(views):
    az, el = az0 + math.radians(daz), max(-0.2, min(1.35, el0 + math.radians(del_)))
    d = D * k
    pos = C + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d
    target = C if k > 0.8 else C + (hi - lo) * Vector((0.15, 0.0, 0.2))
    cam.location = pos
    cam.rotation_euler = (target - pos).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f'{PREFIX}_4K_{i + 1:02d}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath)
