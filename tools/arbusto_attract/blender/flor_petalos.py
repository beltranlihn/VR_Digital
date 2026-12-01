"""flor_petalos.py - Blender 5.2 headless cloth flower, petals ANCHORED AT THEIR BASE, each petal a stack of thin sheets.

Run:  blender -b --factory-startup --python flor_petalos.py -- <out.npz> [key=value ...]
Closed bud: petals lie on the surface of a small sphere (the bud), base on a ring of latitudes (phyllotaxis),
pointing up and wrapping the bud; outer petals sit on a slightly larger sphere and are bigger. Each petal = `layers`
sheets nested a few mm apart, each a bit shorter (stepped edge lines). Pinned: the base strip of every sheet.
Growth: rim grows more than the base (vertex_group_shrink; Blender: weight 0 takes shrink_min, weight 1 shrink_max),
shrink_min animated 0 -> -grow with ease-out. Self collision keeps sheets and petals from crossing.
Writes positions of every frame + tris + per-vertex attributes (lf petal order, rr along petal, ly sheet) to .npz.
Factory startup, nothing saved.
"""
import sys, math, time
import numpy as np
import bpy

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else 'flor_petalos.npz'
P = dict(seed=0, n=12, layers=3, NS=14, NV=16, r_bud=0.10, gap=0.008, lay_gap=0.006,
         grow=2.0, frames=120, grow_frames=90, quality=8, bend=200.0, tension=40.0, mass=0.15,
         self_dist=0.004, coll_q=3, air=1.0, wexp=2.2, len0=0.16, len1=0.24, wid0=0.10, wid1=0.16,
         lat0=-35.0, lat1=55.0)
for kv in argv[1:]:
    k, v = kv.split('=')
    P[k] = type(P[k])(float(v))
print('PARAMS', P, flush=True)
rng = np.random.default_rng(int(P['seed']))
GOLD = math.pi * (3 - math.sqrt(5))
NS, NV = int(P['NS']), int(P['NV'])
s_lin = np.linspace(-1, 1, NS); v_lin = np.linspace(0, 1, NV)
S, Vv = np.meshgrid(s_lin, v_lin); S = S.ravel(); Vv = Vv.ravel(); nv = S.size
quads = []
for i in range(NV - 1):
    for j in range(NS - 1):
        a = i * NS + j; quads.append((a, a + 1, a + 1 + NS, a + NS))

Vs = []; Fs = []; LF = []; RR = []; LY = []; W = []; PIN = []
n = int(P['n']); L = int(P['layers'])
base = 0
for i in range(n):
    t = i / max(n - 1, 1)                                  # 0 = innermost (top, small) .. 1 = outermost (low, big)
    lat = math.radians(P['lat1'] + (P['lat0'] - P['lat1']) * t + rng.uniform(-6, 6))
    lon = i * GOLD + rng.uniform(-0.1, 0.1)
    b = np.array([math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)])
    up = np.array([0, 0, 1.0]); et = up - b * b.dot(up); et /= max(np.linalg.norm(et), 1e-6)   # toward the top
    es = np.cross(b, et)
    Lp = P['len0'] + (P['len1'] - P['len0']) * t
    Wp = P['wid0'] + (P['wid1'] - P['wid0']) * t
    for k in range(L):
        Rk = P['r_bud'] + P['gap'] * i + P['lay_gap'] * k             # nested: petal order, then sheet order
        Lk = Lp * (1.0 - 0.07 * k); Wk = Wp * (1.0 - 0.06 * k)
        width = Wk * np.sin(np.pi * (0.12 + 0.88 * Vv)) ** 0.55           # narrow base, round tip
        q = b * Rk + et[None] * 0 + (et * (Vv * Lk)[:, None]) + (es * (S * width)[:, None])
        q = q / np.linalg.norm(q, axis=1, keepdims=True) * Rk            # lie on the bud sphere (wrap)
        Vs.append(q); Fs += [tuple(x + base for x in qq) for qq in quads]
        LF.append(np.full(nv, t)); RR.append(Vv.copy()); LY.append(np.full(nv, k / max(L - 1, 1)))
        g = (Vv * (0.7 + 0.3 * np.abs(S))) ** P['wexp']
        W.append(1.0 - g)                                             # store 1 - growth (see header)
        PIN.append(Vv <= 0.08)
        base += nv
V = np.concatenate(Vs); W = np.concatenate(W); PIN = np.concatenate(PIN)
LF = np.concatenate(LF); RR = np.concatenate(RR); LY = np.concatenate(LY)

me = bpy.data.meshes.new('FlorPetalos'); me.from_pydata(V.tolist(), [], Fs); me.update()
ob = bpy.data.objects.new('FlorPetalos', me); bpy.context.scene.collection.objects.link(ob)
gpin = ob.vertex_groups.new(name='pin'); ggrow = ob.vertex_groups.new(name='grow')
pin_idx = np.nonzero(PIN)[0].tolist()
gpin.add(pin_idx, 1.0, 'REPLACE')
for wv in np.unique(np.round(W, 3)):
    idx = np.nonzero(np.abs(np.round(W, 3) - wv) < 1e-6)[0].tolist()
    ggrow.add(idx, float(wv), 'REPLACE')

mod = ob.modifiers.new('Cloth', 'CLOTH'); s = mod.settings; cs = mod.collision_settings
s.quality = int(P['quality']); s.mass = P['mass']; s.air_damping = P['air']
s.tension_stiffness = P['tension']; s.compression_stiffness = P['tension']; s.shear_stiffness = P['tension'] * 0.5
s.bending_stiffness = P['bend']; s.gravity = (0, 0, 0)
s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.0
s.vertex_group_shrink = 'grow'; s.shrink_min = 0.0; s.shrink_max = 0.0
cs.use_collision = False; cs.use_self_collision = True
cs.self_distance_min = P['self_dist']; cs.collision_quality = int(P['coll_q'])
sc = bpy.context.scene; sc.frame_start = 1; sc.frame_end = int(P['frames'])
mod.point_cache.frame_start = 1; mod.point_cache.frame_end = int(P['frames'])
gf = int(P['grow_frames'])
for f in list(range(1, gf + 1, 4)) + [gf]:
    x = (f - 1) / (gf - 1)
    s.shrink_min = -P['grow'] * (1 - (1 - x) ** 2.2); s.keyframe_insert('shrink_min', frame=f)

tris = []
for qq in Fs:
    tris.append((qq[0], qq[1], qq[2])); tris.append((qq[0], qq[2], qq[3]))
frames = []; t0 = time.time()
for f in range(1, int(P['frames']) + 1):
    sc.frame_set(f)
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = ev.to_mesh()
    co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', co); ev.to_mesh_clear()
    frames.append(co.reshape(-1, 3))
    if f % 10 == 0:
        print('frame', f, round(time.time() - t0, 1), 's', flush=True)
np.savez_compressed(OUT, frames=np.array(frames), tris=np.array(tris, np.int32), lf=LF.astype(np.float32),
                    rr=RR.astype(np.float32), ly=LY.astype(np.float32), params=str(P))
print('DONE', OUT, len(V), 'verts', round(time.time() - t0, 1), 's', flush=True)
