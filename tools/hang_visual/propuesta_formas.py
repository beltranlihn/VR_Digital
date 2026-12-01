# Proposal renders for the hang stage visual: "La trama" and "El dosel" (docs/obra-v7/investigacion-hang-visual.md).
# Offline form study (step 1 of the plan). The forms are signed-distance fields built in numpy (smooth unions = one
# continuous skin with fillets, smooth subtractions = organic openings), written to OpenVDB and meshed by Blender's
# Volume-to-Mesh. Matte clay material, soft raking light, Cycles.
# Run headless, never inside the user's Blender session:
#   blender -b --factory-startup --python tools/hang_visual/propuesta_formas.py -- <out_dir> [shot ...]
# Shots: trama_inicio trama_5min trama_detalle dosel_inicio dosel_5min dosel_detalle (default: all)
import bpy, math, random, sys, os, time
import numpy as np
import openvdb
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = argv[0] if argv else os.path.abspath('hang_visual_renders')
SHOTS = argv[1:] or ['trama_inicio', 'trama_5min', 'trama_detalle', 'dosel_inicio', 'dosel_5min', 'dosel_detalle']
os.makedirs(OUT, exist_ok=True)

EYE = np.array([0.0, 0.0, 1.2])          # seated eye, Blender Z-up, the visitor looks toward +Y
HANG = (0.0, 0.78, 0.78)

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)

PAL = dict(cream='#F3EAE0', coral='#E7AE98', haze='#E6DAE3', skyTop='#BDB6DA', skyHor='#F3DCD0',
           pearl='#F4D3C2', back='#DB9C86', ground='#EFE5DC', shade='#DCC6C2')

# ================================================================ SDF toolkit (numpy)
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0); return b + (a - b) * h - k * h * (1.0 - h)
def smax(a, b, k):
    return -smin(-a, -b, k)

def rot_to(z_axis, x_hint=None):
    z = np.asarray(z_axis, float); z = z / np.linalg.norm(z)
    x = np.array([1.0, 0, 0]) if x_hint is None else np.asarray(x_hint, float)
    if abs(np.dot(x, z)) > 0.95: x = np.array([0, 1.0, 0])
    x = x - z * np.dot(x, z); x /= np.linalg.norm(x); y = np.cross(z, x)
    return np.stack([x, y, z], axis=1)       # columns = local axes

class Prim:
    def __init__(self, op, k, lo, hi, fn):
        self.op, self.k, self.lo, self.hi, self.fn = op, k, np.asarray(lo, float), np.asarray(hi, float), fn

def ellipsoid(c, radii, R=None, op='u', k=0.2):
    c = np.asarray(c, float); radii = np.asarray(radii, float); R = np.eye(3) if R is None else R
    m = radii.max() + k + 0.05
    def fn(X, Y, Z):
        dx, dy, dz = X - c[0], Y - c[1], Z - c[2]
        qx = (dx * R[0, 0] + dy * R[1, 0] + dz * R[2, 0]) / radii[0]
        qy = (dx * R[0, 1] + dy * R[1, 1] + dz * R[2, 1]) / radii[1]
        qz = (dx * R[0, 2] + dy * R[1, 2] + dz * R[2, 2]) / radii[2]
        return (np.sqrt(qx * qx + qy * qy + qz * qz) - 1.0) * radii.min()
    return Prim(op, k, c - m, c + m, fn)

def strand(pts, radii, op='u', k=0.12):
    """Round-cone chain along a polyline: a continuous strand whose thickness follows `radii`."""
    pts = [np.asarray(p, float) for p in pts]
    lo = np.min(pts, axis=0) - max(radii) - k - 0.05; hi = np.max(pts, axis=0) + max(radii) + k + 0.05
    def fn(X, Y, Z):
        d = None
        for a, b, ra, rb in zip(pts[:-1], pts[1:], radii[:-1], radii[1:]):
            ba = b - a; L2 = float(np.dot(ba, ba)) or 1e-9
            t = np.clip(((X - a[0]) * ba[0] + (Y - a[1]) * ba[1] + (Z - a[2]) * ba[2]) / L2, 0.0, 1.0)
            e = np.sqrt((X - a[0] - ba[0] * t) ** 2 + (Y - a[1] - ba[1] * t) ** 2 + (Z - a[2] - ba[2] * t) ** 2) - (ra + (rb - ra) * t)
            d = e if d is None else np.minimum(d, e)
        return d
    return Prim(op, k, lo, hi, fn)

def bez(p0, p1, p2, n):
    p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2))
    return [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in np.linspace(0, 1, n)]

def profile(n, r0, rm, r1):
    """Thin in the middle, flaring into the masses at both ends (soap-film / Murray-like)."""
    out = []
    for t in np.linspace(0, 1, n):
        r = r0 * (1 - t) ** 2 + rm * 2 * t * (1 - t) + r1 * t * t
        r *= 1 + 0.9 * (max(0, 0.1 - t) / 0.1) ** 2 + 0.9 * (max(0, t - 0.9) / 0.1) ** 2
        out.append(r)
    return out

def build_field(prims, h, path, warp=0.012, tile=72, extra=None):
    """Evaluate the ordered primitive list into a sparse OpenVDB grid (inside > 0), tile by tile."""
    lo = np.min([p.lo for p in prims], axis=0) - 2 * h; hi = np.max([p.hi for p in prims], axis=0) + 2 * h
    N = np.ceil((hi - lo) / h).astype(int) + 1
    grid = openvdb.FloatGrid(-0.3)
    grid.name = 'density'
    t0 = time.time(); ntiles = 0
    for ti in range(0, N[0], tile - 2):
        for tj in range(0, N[1], tile - 2):
            for tk in range(0, N[2], tile - 2):
                i1, j1, k1 = min(ti + tile, N[0]), min(tj + tile, N[1]), min(tk + tile, N[2])
                tlo = lo + h * np.array([ti, tj, tk]); thi = lo + h * np.array([i1 - 1, j1 - 1, k1 - 1])
                act = [p for p in prims if np.all(p.hi >= tlo) and np.all(p.lo <= thi)]
                if not any(p.op in ('u', 'm') for p in act) and extra is None: continue
                xs = (lo[0] + h * np.arange(ti, i1))[:, None, None]
                ys = (lo[1] + h * np.arange(tj, j1))[None, :, None]
                zs = (lo[2] + h * np.arange(tk, k1))[None, None, :]
                X, Y, Z = np.broadcast_arrays(xs, ys, zs)
                d = np.full(X.shape, 1e3, np.float32)
                if extra is not None: d = extra(X, Y, Z, d)
                for p in act:
                    # evaluate each primitive only inside its own box
                    a = np.clip(np.floor((p.lo - tlo) / h).astype(int), 0, None)
                    b = np.minimum(np.ceil((p.hi - tlo) / h).astype(int) + 1, np.array(X.shape))
                    if np.any(b <= a): continue
                    sl = (slice(a[0], b[0]), slice(a[1], b[1]), slice(a[2], b[2]))
                    v = p.fn(X[sl], Y[sl], Z[sl])
                    if p.op == 'm': d[sl] = np.minimum(d[sl], v)
                    elif p.op == 'u': d[sl] = smin(d[sl], v, p.k)
                    else: d[sl] = smax(d[sl], -v, p.k)
                if warp:   # a little organic irregularity in the skin
                    d += warp * np.sin(X * 3.1 + Y * 1.7) * np.sin(Y * 2.7 + Z * 2.2) * np.sin(Z * 2.9 + X * 1.3)
                if d.min() > 0 or d.max() < 0: continue
                grid.copyFromArray(np.clip(-d, -0.3, 0.3).astype(np.float32), ijk=(ti, tj, tk), tolerance=0.0)
                ntiles += 1
    m = [[h, 0, 0, 0], [0, h, 0, 0], [0, 0, h, 0], [lo[0], lo[1], lo[2], 1]]
    grid.transform = openvdb.createLinearTransform(m)
    openvdb.write(path, grids=[grid])
    print(f'FIELD {os.path.basename(path)}: {N.tolist()} voxels, {ntiles} tiles, {time.time() - t0:.1f}s')
    return path

def vdb_mesh(name, path, mat):
    vol = bpy.data.volumes.new(name + '_vol'); vol.filepath = path
    vo = bpy.data.objects.new(name + '_vol', vol); bpy.context.scene.collection.objects.link(vo)
    vo.hide_render = True; vo.hide_viewport = True
    me = bpy.data.meshes.new(name); mo = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(mo)
    mod = mo.modifiers.new('v2m', 'VOLUME_TO_MESH'); mod.object = vo; mod.grid_name = 'density'
    mod.threshold = 0.0; mod.resolution_mode = 'GRID'; mod.adaptivity = 0.0; mod.use_smooth_shade = True
    mo.data.materials.append(mat)
    return mo

# ================================================================ Voronoi web (the organic lattice of the references)
def box_blur(d, r):
    """Separable box blur (twice ≈ gaussian): rounds the creases of the Voronoi field into soft fillets."""
    for _ in range(2):
        for ax in range(3):
            c = np.cumsum(np.pad(d, [(r + 1, r) if a == ax else (0, 0) for a in range(3)], mode='edge'), axis=ax)
            hi = np.take(c, np.arange(2 * r + 1, c.shape[ax]), axis=ax); lo = np.take(c, np.arange(0, c.shape[ax] - 2 * r - 1), axis=ax)
            d = (hi - lo) / (2 * r + 1)
    return d

def voro_field(path, h, lo, hi, seeds, combine, region, margin=2.2, tile=96, ov=6, blur=2):
    lo = np.asarray(lo, float); hi = np.asarray(hi, float)
    N = np.ceil((hi - lo) / h).astype(int) + 1
    grid = openvdb.FloatGrid(-0.3); grid.name = 'density'
    core = tile - 2 * ov; t0 = time.time(); nt = 0
    for ti in range(0, N[0], core):
        for tj in range(0, N[1], core):
            for tk in range(0, N[2], core):
                a = np.array([ti, tj, tk]) - ov; b = np.minimum(np.array([ti, tj, tk]) + core + ov, N + ov)
                tlo = lo + h * a; thi = lo + h * (b - 1)
                if not region(tlo, thi): continue
                sel = np.all((seeds >= tlo - margin) & (seeds <= thi + margin), axis=1)
                idx = np.nonzero(sel)[0]
                if len(idx) < 4: continue
                xs = (lo[0] + h * np.arange(a[0], b[0]))[:, None, None]
                ys = (lo[1] + h * np.arange(a[1], b[1]))[None, :, None]
                zs = (lo[2] + h * np.arange(a[2], b[2]))[None, None, :]
                X, Y, Z = np.broadcast_arrays(xs, ys, zs)
                f1 = np.full(X.shape, 1e3, np.float32); f2 = f1.copy(); f3 = f1.copy(); id1 = np.zeros(X.shape, np.int32)
                for i in idx:
                    sx, sy, sz = seeds[i]
                    dd = np.sqrt((X - sx) ** 2 + (Y - sy) ** 2 + (Z - sz) ** 2).astype(np.float32)
                    n3 = np.where(dd < f2, f2, np.minimum(f3, dd))
                    n2 = np.where(dd < f1, f1, np.minimum(f2, dd))
                    id1 = np.where(dd < f1, i, id1); f1 = np.minimum(f1, dd); f2 = n2; f3 = n3
                d = combine(X, Y, Z, f1, f2, f3, id1)
                if blur: d = box_blur(d, blur)
                c = d[ov:-ov or None, ov:-ov or None, ov:-ov or None] if True else d
                c = d[ov:d.shape[0] - ov, ov:d.shape[1] - ov, ov:d.shape[2] - ov]
                if c.size == 0 or c.min() > 0 or c.max() < 0: continue
                grid.copyFromArray(np.clip(-c, -0.3, 0.3).astype(np.float32), ijk=(int(a[0] + ov), int(a[1] + ov), int(a[2] + ov)), tolerance=0.0)
                nt += 1
    m = [[h, 0, 0, 0], [0, h, 0, 0], [0, 0, h, 0], [lo[0], lo[1], lo[2], 1]]
    grid.transform = openvdb.createLinearTransform(m)
    openvdb.write(path, grids=[grid])
    print(f'VORO {os.path.basename(path)}: {N.tolist()} voxels, {nt} tiles, {time.time() - t0:.1f}s')
    return path

def poisson_shell(rng, n_try, rmin, rmax, az, el, spacing):
    pts, sp = [], []
    for _ in range(n_try):
        a = rng.uniform(*az); e = rng.uniform(*el); R = rng.uniform(rmin, rmax)
        p = EYE + np.array([math.sin(a) * math.cos(e) * R, math.cos(a) * math.cos(e) * R, math.sin(e) * R * 0.8])
        s = spacing(p)
        if any(np.linalg.norm(p - q) < (s + qs) * 0.5 for q, qs in zip(pts, sp)): continue
        pts.append(p); sp.append(s)
    return np.array(pts), np.array(sp)

# ================================================================ Blender scene
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type = 'OPTIX'; prefs.get_devices()
        for d in prefs.devices: d.use = True
        sc.cycles.device = 'GPU'
    except Exception as e:
        print('GPU setup failed, CPU render:', e)
    sc.cycles.samples = 192; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900
    sc.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('Sky'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.05; mr.inputs['From Max'].default_value = 0.8
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = hexc(PAL['skyHor']); ramp.color_ramp.elements[1].color = hexc(PAL['skyTop'])
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.45
    out = nt.nodes.new('ShaderNodeOutputWorld')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return sc

def key_light(dirv, energy=5.6, angle=9):
    sun = bpy.data.lights.new('Key', 'SUN'); sun.energy = energy; sun.angle = math.radians(angle); sun.color = hexc('#FFF1E2')[:3]
    so = bpy.data.objects.new('Key', sun); bpy.context.scene.collection.objects.link(so)
    so.rotation_euler = Vector(dirv).normalized().to_track_quat('Z', 'Y').to_euler()

def clay(name, base, cavity, sss=0.2, grain=0.05, aodist=0.8):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bs = N['Principled BSDF']
    bs.inputs['Roughness'].default_value = 0.95
    bs.inputs['Specular IOR Level'].default_value = 0.1
    bs.inputs['Subsurface Weight'].default_value = sss
    bs.inputs['Subsurface Radius'].default_value = (1.0, 0.6, 0.45)
    bs.inputs['Subsurface Scale'].default_value = 0.1
    bs.inputs['Sheen Weight'].default_value = 0.35; bs.inputs['Sheen Roughness'].default_value = 0.6
    bs.inputs['Sheen Tint'].default_value = hexc('#FFF4EC')
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = aodist; ao.samples = 16
    rmp = N.new('ShaderNodeValToRGB')                       # occlusion changes the hue, not the value
    rmp.color_ramp.elements[0].position = 0.2; rmp.color_ramp.elements[0].color = hexc(cavity)
    rmp.color_ramp.elements[1].position = 0.92; rmp.color_ramp.elements[1].color = hexc(base)
    L.new(ao.outputs['AO'], rmp.inputs['Fac'])
    cam = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange')   # depth by layers (cheap haze)
    mr.inputs['From Min'].default_value = 3.0; mr.inputs['From Max'].default_value = 40.0
    mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 0.6
    L.new(cam.outputs['View Distance'], mr.inputs['Value'])
    mix = N.new('ShaderNodeMix'); mix.data_type = 'RGBA'
    L.new(mr.outputs['Result'], mix.inputs['Factor']); L.new(rmp.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = hexc(PAL['haze'])
    L.new(mix.outputs['Result'], bs.inputs['Base Color'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 160.0; nz.inputs['Detail'].default_value = 6.0
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = grain; bump.inputs['Distance'].default_value = 0.008
    L.new(nz.outputs['Fac'], bump.inputs['Height']); L.new(bump.outputs['Normal'], bs.inputs['Normal'])
    return m

def pearl_mat():
    m = clay('Pearl', PAL['pearl'], '#EBC9BA', sss=0.5, grain=0.012, aodist=0.3)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.7
    return m

def add_sphere(name, co, r, mat, squash=1.0):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=r); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = tuple(co); o.scale = (1, 1, squash); o.data.materials.append(mat)

def ground(mat):
    import bmesh
    me = bpy.data.meshes.new('Ground'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=220, y_segments=220, size=70)
    for v in bm.verts:   # gentle dunes, flat around the seat
        r = math.hypot(v.co.x, v.co.y); k = min(1, max(0, (r - 5) / 12))
        v.co.z = k * (0.45 * math.sin(v.co.x * 0.19 + 1.3) * math.cos(v.co.y * 0.15) + 0.25 * math.sin(v.co.y * 0.29 + v.co.x * 0.11))
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('Ground', me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat)

def camera(loc, look, lens):
    cd = bpy.data.cameras.new('Cam'); cd.lens = lens; cd.sensor_width = 36; cd.clip_end = 400
    co = bpy.data.objects.new('Cam', cd); bpy.context.scene.collection.objects.link(co)
    co.location = tuple(loc)
    co.rotation_euler = (Vector(tuple(look)) - Vector(tuple(loc))).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = co

# ================================================================ La trama
def seg_prims(pts, radii, k):
    """A strand as separate round-cone segments, each with its own small box (fast); joined with a hard min."""
    out, n = [], len(pts) - 1
    for i, (a, b, ra, rb) in enumerate(zip(pts[:-1], pts[1:], radii[:-1], radii[1:])):
        end = i < 2 or i >= n - 2          # the ends melt into the masses with a soft fillet
        out.append(strand([a, b], [ra, rb], 'u' if end else 'm', 0.22 if end else k))
    return out

def trama_prims(state, rng):
    """A web of soft masses on a shell around the seat (dense in front, open behind), joined by stretched bridges."""
    prims, holes, lace, pearls = [], [], [], []
    nodes = []
    want = 4 if state == 'inicio' else 40
    tries = 0
    while len(nodes) < want and tries < 20000:
        tries += 1
        az = rng.uniform(-1.9, 1.9) if state != 'inicio' else rng.uniform(-0.5, 0.5)
        el = rng.uniform(-0.12, 1.25) if state != 'inicio' else rng.uniform(0.05, 0.45)
        R = rng.uniform(4.2, 7.8)
        d = np.array([math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el)])
        p = EYE + d * np.array([R, R, R * 0.75])
        if p[2] < 0.5: continue
        s = rng.choice([rng.uniform(0.3, 0.5), rng.uniform(0.5, 0.8), rng.uniform(0.8, 1.15)])
        if any(np.linalg.norm(p - q) < (s + qs) * 1.25 for q, qs in nodes): continue
        nodes.append((p, s))
    for (C, s) in nodes:
        inward = (EYE - C) / np.linalg.norm(EYE - C)
        n_l = 2 if s < 0.5 else rng.randint(3, 5)
        for kk in range(n_l):     # soft lobes melted into one body
            d = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.7, 0.8)]); d /= np.linalg.norm(d)
            radii = s * np.array([rng.uniform(0.32, 0.5), rng.uniform(0.28, 0.44), rng.uniform(0.32, 0.52)])
            prims.append(ellipsoid(C + d * s * rng.uniform(0.15, 0.5), radii, rot_to(d, [rng.uniform(-1, 1), 0.3, 1]), 'u', 0.34 * s))
        if s > 0.55:
            d = np.array([rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), -1.0]); d /= np.linalg.norm(d)
            prims.append(ellipsoid(C + d * s * 0.55, s * np.array([0.17, 0.17, 0.4]), rot_to(d), 'u', 0.22 * s))
            for kk in range(rng.randint(1, 2)):    # oval openings through the larger bodies
                a = np.array([rng.uniform(-1, 1), rng.uniform(-0.4, 0.4), rng.uniform(-1, 1)]); a /= np.linalg.norm(a)
                ax = inward + a * 0.6; ax /= np.linalg.norm(ax)
                holes.append(ellipsoid(C + a * s * rng.uniform(0.0, 0.25), s * np.array([rng.uniform(0.15, 0.22), rng.uniform(0.24, 0.34), 1.5]),
                                       rot_to(ax, [0, 0, 1]), 's', 0.1 * s))
    # bridges: each node to its 2–3 nearest, stretched, slightly sagging, thin in the middle
    done = set()
    for i, (Ci, si) in enumerate(nodes):
        order = sorted(range(len(nodes)), key=lambda j: np.linalg.norm(nodes[j][0] - Ci))[1:4]
        for j in order[: rng.randint(2, 3)]:
            Cj, sj = nodes[j]; L = np.linalg.norm(Cj - Ci)
            if (j, i) in done or L > 4.2: continue
            done.add((i, j))
            side = np.cross(Cj - Ci, [0, 0, 1.0]); side /= (np.linalg.norm(side) + 1e-9)
            m = (Ci + Cj) / 2 - np.array([0, 0, 0.12 * L]) + side * rng.uniform(-0.25, 0.25) * L
            n = max(10, int(L / 0.12))
            prims += seg_prims(bez(Ci, m, Cj, n), profile(n, 0.2 * si, rng.uniform(0.035, 0.07), 0.2 * sj), 0.1)
            if rng.random() < 0.35:     # a finer secondary thread beside it: the small scale
                m2 = m + side * 0.35 + np.array([0, 0, 0.25])
                lace += seg_prims(bez(Ci, m2, Cj, n), profile(n, 0.08 * si, 0.022, 0.08 * sj), 0.06)
    # roots: a few stems from the ground into the lowest bodies
    low = sorted(nodes, key=lambda q: q[0][2])[: (2 if state == 'inicio' else 6)]
    for (C, s) in low:
        g = np.array([C[0] * 0.7, C[1] * 0.7, -0.15]); ctrl = g + np.array([0, 0, C[2] * 0.8])
        prims += seg_prims(bez(g, ctrl, C, 24), profile(24, 0.12 * s + 0.05, 0.045, 0.2 * s), 0.08)
    # pearls nested in the bays of the larger bodies
    for (C, s) in nodes:
        if s < 0.5 and state != 'inicio': continue
        inward = (EYE - C) / np.linalg.norm(EYE - C)
        off = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.1, 0.8)]); off /= np.linalg.norm(off)
        dirp = inward * 0.65 + off * 0.35; dirp /= np.linalg.norm(dirp)
        pearls.append((C + dirp * s * 0.62, s * rng.uniform(0.13, 0.19)))
    return prims + holes + lace, pearls, nodes

# ================================================================ El dosel
R0, SQ, MINEL = 7.6, 0.6, math.sin(math.radians(12))

def shell_R(dx, dy, dz):
    return R0 * (1 + 0.07 * np.sin(dx * 5.1 + 1.2) * np.cos(dy * 4.3) + 0.05 * np.sin(dz * 6.7 + dx * 2.0))

def shell_point(d):
    d = np.asarray(d, float); d = d / np.linalg.norm(d)
    r = float(shell_R(d[0], d[1], d[2]))
    return EYE + np.array([d[0] * r, d[1] * r, d[2] * r * SQ])

def dosel_prims(state, rng, scale=1.0):
    # the membrane itself is an analytic shell (evaluated as `extra`); openings and lips are primitives
    def shell(X, Y, Z, d):
        vx, vy, vz = X - EYE[0], Y - EYE[1], (Z - EYE[2]) / SQ
        r = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-6
        dx, dy, dz = vx / r, vy / r, vz / r
        R = shell_R(dx, dy, dz) * scale
        th = (0.2 + 0.09 * np.sin(dx * 3.7 + dy * 2.9) * np.cos(dz * 4.1)) * scale
        s = np.abs(r - R) * (0.75 + 0.25 * SQ) - th
        s = np.where(dz < MINEL, np.maximum(s, (MINEL - dz) * R), s)        # open to the horizon
        return np.minimum(d, s)
    holes, lips, pearls = [], [], []
    n = 7 if state == 'inicio' else 70
    pts, tries = [], 0
    while len(pts) < n and tries < 20000:
        tries += 1
        d = np.array([rng.uniform(-1, 1), rng.uniform(-0.3, 1), rng.uniform(0.15, 1)]); d /= np.linalg.norm(d)
        if d[2] < MINEL + 0.06: continue
        size = (rng.uniform(0.35, 0.7) if state == 'inicio' else rng.choice([rng.uniform(0.28, 0.5), rng.uniform(0.5, 0.95), rng.uniform(0.95, 1.5)])) * scale
        p = shell_point(d) if scale == 1 else EYE + (shell_point(d) - EYE) * scale
        if any(np.linalg.norm(p - q) < (size + qs) * 1.12 for q, qs, _ in pts): continue
        pts.append((p, size, d))
    for p, size, d in pts:
        nrm = np.array([d[0], d[1], d[2] / SQ]); nrm /= np.linalg.norm(nrm)
        flow = np.cross(nrm, [0, 0, 1.0]); flow = flow / (np.linalg.norm(flow) + 1e-9) + np.array([0, 0, 0.5])
        R = rot_to(nrm, flow)
        holes.append(ellipsoid(p, np.array([size, size * rng.uniform(0.55, 0.75), 1.2 * scale]), R, 's', 0.18 * scale))
        # a thickened lip: a flattened ring around the opening
        lips.append(ellipsoid(p, np.array([size * 1.22, size * 0.95, 0.22 * scale]), R, 'u', 0.25 * scale))
    for p, size, d in pts[: (2 if state == 'inicio' else 14)]:
        pearls.append((p - (p - EYE) / np.linalg.norm(p - EYE) * 0.1, min(0.34, size * 0.34)))
    # the bounding box of the shell, so the tiles cover it
    box = Prim('u', 0.1, EYE - np.array([R0 * 1.2 * scale, R0 * 1.2 * scale, 0.2]), EYE + np.array([R0 * 1.2 * scale] * 2 + [R0 * SQ * 1.2 * scale]),
               lambda X, Y, Z: np.full(X.shape, 1e3, np.float32))
    return [box] + lips + holes, pearls, shell

# ================================================================ shots
def render(name):
    sc = bpy.context.scene
    sc.render.filepath = os.path.join(OUT, f'hv_{name}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', sc.render.filepath)

def box_region(rmin, rmax):
    def f(tlo, thi):
        near = np.clip(EYE, tlo, thi); dn = np.linalg.norm(near - EYE)
        far = np.where(np.abs(tlo - EYE) > np.abs(thi - EYE), tlo, thi); df = np.linalg.norm(far - EYE)
        return dn < rmax and df > rmin
    return f

def trama_voro(state, rng, path):
    seeds, sp = poisson_shell(rng, 9000, 3.4, 9.6, (-2.1, 2.1), (-0.3, 1.4), lambda p: 1.0 + 0.11 * np.linalg.norm(p - EYE))
    grow = [EYE + np.array([0.9, 5.4, 0.6]), EYE + np.array([-1.6, 4.9, 1.9])]
    def combine(X, Y, Z, f1, f2, f3, id1):
        vx, vy, vz = X - EYE[0], Y - EYE[1], (Z - EYE[2]) / 0.8
        r = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-6
        band = np.abs(r - 6.3) - 2.2
        t = 0.15 + 0.06 * np.sin(X * 0.9 + 1.1) * np.cos(Y * 0.7 + Z * 1.3) + 0.03 * np.sin(Z * 2.3 + X * 1.7)
        d = (f3 - f1) * 0.55 - t                          # strands along the cell edges, swelling at the vertices
        d = smax(d, band, 0.7)
        d = smax(d, -(vy / r + 0.35) * r, 0.8)              # open behind the visitor
        if state == 'inicio':
            g = np.minimum(np.sqrt((X - grow[0][0]) ** 2 + (Y - grow[0][1]) ** 2 + (Z - grow[0][2]) ** 2) - 2.1,
                           np.sqrt((X - grow[1][0]) ** 2 + (Y - grow[1][1]) ** 2 + (Z - grow[1][2]) ** 2) - 1.6)
            d = smax(d, g, 0.6)
        return d.astype(np.float32)
    voro_field(path, 0.03, EYE - np.array([10, 4, 2.6]), EYE + np.array([10, 10.5, 8.5]), seeds, combine, box_region(3.2, 9.4))
    pearls = []
    for p, s_ in zip(seeds, sp):
        r = np.linalg.norm((p - EYE) / np.array([1, 1, 0.8]))
        if not (4.4 < r < 7.6) or p[1] - EYE[1] < 1.5: continue
        if state == 'inicio' and min(np.linalg.norm(p - g) for g in grow) > 1.5: continue
        pearls.append((p, min(0.32, 0.2 * s_)))
    rng.shuffle(pearls)
    return pearls[: (2 if state == 'inicio' else 16)]

def dosel_voro(state, rng, path):
    dirs, sp, tries = [], [], 0
    while tries < 12000:
        tries += 1
        d = np.array([rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.05, 1)]); d /= np.linalg.norm(d)
        p = shell_point(d); s_ = 1.0 + 1.1 * d[2]          # larger cells toward the zenith
        if any(np.linalg.norm(p - q) < (s_ + qs) * 0.5 for q, qs in zip(dirs, sp)): continue
        dirs.append(p); sp.append(s_)
    seeds = np.array(dirs); sp = np.array(sp)
    front = [i for i, p in enumerate(seeds) if (p - EYE)[1] > 0 and (p - EYE)[2] > 1.2]
    w = np.full(len(seeds), 9.0, np.float32)               # 9 = closed cell (a sleeping pore)
    if state == 'inicio':
        opened = sorted(front, key=lambda i: abs((seeds[i] - EYE)[0]) + abs((seeds[i] - EYE)[2] - 3.5))[:6]
    else:
        opened = [i for i in range(len(seeds)) if rng.random() < 0.82]
    for i in opened: w[i] = sp[i] * rng.uniform(0.07, 0.16)  # half-width of the bridges around this opening
    def combine(X, Y, Z, f1, f2, f3, id1):
        vx, vy, vz = X - EYE[0], Y - EYE[1], (Z - EYE[2]) / SQ
        r = np.sqrt(vx * vx + vy * vy + vz * vz) + 1e-6
        dx, dy, dz = vx / r, vy / r, vz / r
        R = shell_R(dx, dy, dz)
        th = 0.2 + 0.08 * np.sin(dx * 3.7 + dy * 2.9) * np.cos(dz * 4.1)
        wall = (f2 - f1) * 0.5                                # distance to the cell border
        wi = w[id1]
        lip = 0.12 * np.exp(-((wall - wi) / 0.18) ** 2) * (wi < 5)
        sh = np.abs(r - R) * (0.75 + 0.25 * SQ) - th - lip
        sh = np.where(dz < MINEL, np.maximum(sh, (MINEL - dz) * R), sh)
        d = smax(sh, (wall - wi) * 0.9, 0.12)                 # solid only near the cell borders: the openings are the cells
        return d.astype(np.float32)
    voro_field(path, 0.035, EYE - np.array([R0 * 1.25, R0 * 1.25, 0.2]), EYE + np.array([R0 * 1.25, R0 * 1.25, R0 * SQ * 1.25]),
               seeds, combine, box_region(R0 * SQ * 0.8, R0 * 1.25), margin=2.6, blur=2)
    pearls = []
    for i in opened:
        p = seeds[i]
        if (p - EYE)[1] < -1: continue
        pearls.append((p - (p - EYE) / np.linalg.norm(p - EYE) * 0.25, min(0.36, 0.17 * sp[i])))
    rng.shuffle(pearls)
    return pearls[: (2 if state == 'inicio' else 16)]

TMP = os.path.join(OUT, '_vdb'); os.makedirs(TMP, exist_ok=True)
for shot in SHOTS:
    rng = random.Random(11)
    concept, state = shot.split('_')
    reset()
    ground(clay('Ground', PAL['ground'], PAL['shade'], sss=0.0, grain=0.03))
    add_sphere('Hang', HANG, 0.3, clay('HangMat', '#E9DDD5', '#D1B6AB', sss=0.05), squash=0.32)
    pm = pearl_mat()
    st = 'inicio' if state == 'inicio' else '5min'
    if concept == 'trama':
        key_light((-0.85, 0.25, 0.5))
        path = os.path.join(TMP, f'trama_{st}.vdb')
        pearls = trama_voro(st, rng, path)
        vdb_mesh('Trama', path, clay('Clay', PAL['cream'], PAL['coral'], aodist=0.6))
        for p, r in pearls: add_sphere('Pearl', p, r, pm)
        if state == 'detalle':
            camera(EYE + np.array([0.4, 2.2, 0.5]), EYE + np.array([-0.6, 5.5, 1.6]), 30)
        else:
            camera(EYE, EYE + np.array([0, 1, 0.22]), 16)
    else:
        bpy.context.scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.05
        key_light((-0.5, 0.35, 0.8), energy=3.0, angle=10)
        path = os.path.join(TMP, f'dosel_{st}.vdb')
        pearls = dosel_voro(st, rng, path)
        vdb_mesh('Dosel', path, clay('Clay', PAL['cream'], PAL['coral'], sss=0.3, aodist=0.9))
        rng2 = random.Random(5)
        p2, _, shell2 = dosel_prims('inicio', rng2, scale=1.45)
        path2 = build_field(p2, 0.07, os.path.join(TMP, 'dosel_back.vdb'), warp=0.0, extra=shell2)
        vdb_mesh('Fondo', path2, clay('Back', PAL['back'], '#C98670', sss=0.1))
        for p, r in pearls: add_sphere('Pearl', p, r, pm)
        if state == 'detalle':
            camera(EYE, EYE + np.array([-0.3, 1, 1.0]), 30)
        else:
            camera(EYE, EYE + np.array([0, 1, 0.45]), 16)
    render(shot)
