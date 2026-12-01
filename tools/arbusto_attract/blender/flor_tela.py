"""flor_tela.py - Blender 5.2 headless cloth simulation of the ruffled flower (growth by negative shrinking).

Run:  blender -b --factory-startup --python flor_tela.py -- <out.npz> [key=value ...]
Builds nested ruffle discs (caps around a core, phyllotaxis), one mesh object, cloth with self collision:
  - vertex group 'pin'  : the centre of each disc (attached to the core) -> vertex_group_mass
  - vertex group 'grow' : 1 at the centre .. 0 at the rim -> vertex_group_shrink; shrink_min animated 0 -> -GROW
    (Blender: weight 0 takes shrink_min, weight 1 takes shrink_max)
    so the rim grows more than the centre and must buckle (ruffles), discs collide instead of crossing.
Writes positions of every frame (float32), triangles and per-vertex attributes to an .npz.
Never touches any user file: factory startup, nothing saved.
"""
import sys, math, time
import numpy as np
import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'flor.npz'
P = dict(seed=0, n=16, NR=14, NT=48, r_core=0.10, r_out=0.17, cap0=55.0, cap1=80.0,
         grow=2.2, frames=110, grow_frames=80, quality=8, bend=2.0, tension=30.0, mass=0.15,
         self_dist=0.006, coll_q=3, pin_rho=0.18, air=1.0, single=0, wexp=2.5, layers=1, lay_gap=0.006, elong=0.0, flat=1.0, zmin=-0.6)
for kv in argv[1:]:
    k, v = kv.split('=')
    P[k] = type(P[k])(float(v)) if isinstance(P[k], (int, float)) else v
print('PARAMS', P, flush=True)

rng = np.random.default_rng(int(P['seed']))
GOLD = math.pi * (3 - math.sqrt(5))


def grid(NR, NT):
    rho = np.linspace(0.06, 1, NR);   # no degenerate centre (zero-length springs break the solver)
    th = np.linspace(0, 2 * np.pi, NT, endpoint=False)
    TH, RH = np.meshgrid(th, rho)
    faces = []
    for i in range(NR - 1):
        for j in range(NT):
            a = i * NT + j; b = i * NT + (j + 1) % NT; c = a + NT; d = b + NT
            faces.append((a, b, d, c))
    return TH.ravel(), RH.ravel(), faces


TH, RH, quads = grid(int(P['NR']), int(P['NT']))
nv = TH.size
V = []; F = []; LF = []; RR = []
n = 1 if P['single'] else int(P['n'])
for i in range(n):
    t = i / max(n - 1, 1)
    # spiral over the sphere from the top down to zmin (no discs facing the soil for a mound)
    zz = 1.0 - (1.0 - P['zmin']) * ((i + 0.5) / n) ** 0.9 if n > 1 else 1.0
    rr_ = math.sqrt(max(0.0, 1 - zz * zz)); ph = i * GOLD
    c = np.array([rr_ * math.cos(ph), rr_ * math.sin(ph), zz])
    a = np.array([1.0, 0, 0]) if abs(c[0]) < 0.9 else np.array([0, 1.0, 0])
    u = np.cross(c, a); u /= np.linalg.norm(u); v = np.cross(c, u)
    elong_dir = rng.uniform(0, 6.283)
    for k in range(int(P['layers'])):
        # each disc = `layers` sheets nested a few mm apart, each a bit smaller -> parallel stepped edge lines
        cap = math.radians(P['cap0'] + (P['cap1'] - P['cap0']) * t) * (1.0 - 0.07 * k)
        # elongated petals: the cap is longer along one direction (ribbons rather than round discs)
        al = RH * cap * (1.0 + P['elong'] * np.cos(2.0 * (TH - elong_dir)))
        d = np.cos(al)[:, None] * c + np.sin(al)[:, None] * (np.cos(TH)[:, None] * u + np.sin(TH)[:, None] * v)
        r = P['r_core'] + (P['r_out'] - P['r_core']) * t + P['lay_gap'] * k
        base = len(V) * nv
        V.append(d * r); LF.append(np.full(nv, t)); RR.append(RH)
        F += [tuple(x + base for x in q) for q in quads]
V = np.concatenate(V); LF = np.concatenate(LF); RR = np.concatenate(RR)
V[:, 2] *= P['flat']          # oblate bud -> a low, wide mound (an affine squash keeps the discs apart)

me = bpy.data.meshes.new('FlorTela')
me.from_pydata(V.tolist(), [], F)
me.update()
ob = bpy.data.objects.new('FlorTela', me)
bpy.context.scene.collection.objects.link(ob)
pin = ob.vertex_groups.new(name='pin'); grow = ob.vertex_groups.new(name='grow')
for i in range(len(V)):
    rho = RR[i]
    if rho <= P['pin_rho']:
        pin.add([i], 1.0, 'REPLACE')
    w = max(0.0, (rho - P['pin_rho']) / (1 - P['pin_rho'])) ** P['wexp']
    # Blender: weight 0 takes shrink_min, weight 1 takes shrink_max (verified 23-11) -> store 1 - growth weight
    grow.add([i], float(1.0 - w), 'REPLACE')

mod = ob.modifiers.new('Cloth', 'CLOTH')
s = mod.settings; cs = mod.collision_settings
s.quality = int(P['quality']); s.mass = P['mass']; s.air_damping = P['air']
s.tension_stiffness = P['tension']; s.compression_stiffness = P['tension']; s.shear_stiffness = P['tension'] * 0.5
s.bending_stiffness = P['bend']
s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.0
s.vertex_group_shrink = 'grow'
s.shrink_min = 0.0; s.shrink_max = 0.0
s.gravity = (0.0, 0.0, 0.0)
cs.use_collision = False
cs.use_self_collision = True
cs.self_distance_min = P['self_dist']; cs.collision_quality = int(P['coll_q'])
sc = bpy.context.scene
sc.frame_start = 1; sc.frame_end = int(P['frames'])
mod.point_cache.frame_start = 1; mod.point_cache.frame_end = int(P['frames'])
# growth: shrink_max 0 -> -grow with an ease-out (fast start, long settle), keyed every 4 frames
gf = int(P['grow_frames'])
for f in list(range(1, gf + 1, 4)) + [gf]:
    x = (f - 1) / (gf - 1)
    s.shrink_min = -P['grow'] * (1 - (1 - x) ** 2.2)
    s.keyframe_insert('shrink_min', frame=f)

tris = []
for q in F:
    tris.append((q[0], q[1], q[2])); tris.append((q[0], q[2], q[3]))
tris = np.array(tris, np.int32)
frames = []
t0 = time.time()
for f in range(1, int(P['frames']) + 1):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    m = ev.to_mesh()
    co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co)
    ev.to_mesh_clear()
    frames.append(co.reshape(-1, 3))
    if f % 10 == 0:
        print('frame', f, round(time.time() - t0, 1), 's', flush=True)
np.savez_compressed(OUT, frames=np.array(frames), tris=tris, lf=LF.astype(np.float32), rr=RR.astype(np.float32),
                    params=str(P))
print('DONE', OUT, len(V), 'verts', round(time.time() - t0, 1), 's', flush=True)
