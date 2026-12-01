# verify_import.py — prueba de lo que se le entrega al Director: abre el FBX en un Blender LIMPIO, le pone un material
# que imita el de Unreal (mismas texturas y mismos parámetros) y renderiza armado → pausa → desarmado.
# Uso: blender --background --factory-startup --python verify_import.py -- <paleta|sensor|mando> <carpeta ParaImportar/...> <carpeta cuadros>
import bpy, sys, os, math, json, traceback
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:]
KIND, D, OUT = argv[0], argv[1], argv[2]
R = {}


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


def area(name, loc, size, energy, color):
    L = bpy.data.lights.new(name, 'AREA'); L.shape = 'DISK'; L.size = size; L.energy = energy; L.color = color
    ob = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; look_at(ob, (0, 0, 0.01))


def world(bg_hex, amb_hex, amb):
    w = bpy.context.scene.world or bpy.data.worlds.new('W'); bpy.context.scene.world = w
    if w.node_tree is None:
        w.use_nodes = True
    nt = w.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    for n in list(nt.nodes):
        if n.name != out.name:
            nt.nodes.remove(n)
    lp = nt.nodes.new('ShaderNodeLightPath')
    b1 = nt.nodes.new('ShaderNodeBackground'); b1.inputs['Color'].default_value = (*srgb(amb_hex), 1); b1.inputs['Strength'].default_value = amb
    b2 = nt.nodes.new('ShaderNodeBackground'); b2.inputs['Color'].default_value = (*srgb(bg_hex), 1)
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs['Fac'])
    nt.links.new(b1.outputs['Background'], mx.inputs[1]); nt.links.new(b2.outputs['Background'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])


class NB:
    def __init__(self, m):
        if m.node_tree is None:
            m.use_nodes = True
        self.nt = m.node_tree
        for n in list(self.nt.nodes):
            if n.type not in ('OUTPUT_MATERIAL', 'BSDF_PRINCIPLED'):
                self.nt.nodes.remove(n)
        self.bsdf = next(n for n in self.nt.nodes if n.type == 'BSDF_PRINCIPLED')
        self.out = next(n for n in self.nt.nodes if n.type == 'OUTPUT_MATERIAL')

    def n(self, t, **kw):
        x = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def L(self, a, b):
        self.nt.links.new(a, b)

    def math(self, op, a, b=None, clamp=False):
        x = self.n('ShaderNodeMath', operation=op); x.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                x.inputs[i].default_value = v
            else:
                self.L(v, x.inputs[i])
        return x.outputs[0]

    def value(self, name, v):
        x = self.n('ShaderNodeValue'); x.name = name; x.outputs[0].default_value = v
        return x.outputs[0]

    def tex(self, path, data):
        x = self.n('ShaderNodeTexImage'); x.image = bpy.data.images.load(path, check_existing=True)
        x.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'
        uv = self.n('ShaderNodeUVMap'); uv.uv_map = 'UV0'
        self.L(uv.outputs['UV'], x.inputs['Vector'])
        sp = self.n('ShaderNodeSeparateColor'); self.L(x.outputs['Color'], sp.inputs[0])
        return x, sp

    def mix(self, fac, a, b):
        x = self.n('ShaderNodeMix', data_type='RGBA')
        self.L(fac, x.inputs['Factor'])
        for sock, v in ((x.inputs['A'], a), (x.inputs['B'], b)):
            if isinstance(v, tuple):
                sock.default_value = (*v, 1)
            else:
                self.L(v, sock)
        return x.outputs['Result']

    def normal(self, sp, strength=None):
        g = self.math('SUBTRACT', 1.0, sp.outputs[1])                 # la textura viene en DirectX: Blender espera OpenGL
        cc = self.n('ShaderNodeCombineColor')
        self.L(sp.outputs[0], cc.inputs[0]); self.L(g, cc.inputs[1]); self.L(sp.outputs[2], cc.inputs[2])
        nm = self.n('ShaderNodeNormalMap'); nm.uv_map = 'UV0'
        self.L(cc.outputs[0], nm.inputs['Color']); self.L(nm.outputs['Normal'], self.bsdf.inputs['Normal'])
        if strength is not None:
            self.L(strength, nm.inputs['Strength'])

    def smoothrange(self, v, a, b, lo=0.0, hi=1.0):
        x = self.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP')
        x.inputs['From Min'].default_value = a; x.inputs['From Max'].default_value = b
        x.inputs['To Min'].default_value = lo; x.inputs['To Max'].default_value = hi
        self.L(v, x.inputs['Value'])
        return x.outputs['Result']


def mat_paleta(prefix):
    m = bpy.data.materials.new('PREVIEW_M_PaletteTerr4'); b = NB(m)
    bcx, _ = b.tex(prefix + 'BC.png', False)
    mkn, mk = b.tex(prefix + 'M.png', True); _, nn = b.tex(prefix + 'N.png', True)
    ach = mkn.outputs['Alpha']
    T = b.value('ARMADO_T', 99.0); TAM = b.value('TAMANO', 0.55)
    rev = b.math('DIVIDE', b.math('SUBTRACT', T, b.math('MULTIPLY', mk.outputs[0], 1.5)), 0.08, clamp=True)
    base = b.mix(rev, srgb('#EEEBE6'), bcx.outputs['Color'])
    sweep = b.smoothrange(T, 1.0, 1.45, -0.05, 1.10)
    gate = b.math('DIVIDE', b.math('SUBTRACT', sweep, mk.outputs[2]), 0.05, clamp=True)
    glow = b.math('MULTIPLY', b.math('MULTIPLY', mk.outputs[1], gate), 3.0)
    inside = b.math('MULTIPLY', b.math('SUBTRACT', ach, 0.05), 100.0, clamp=True)
    s = b.math('DIVIDE', b.math('SUBTRACT', ach, 0.1), 0.9)
    fil = b.math('MULTIPLY', b.math('MULTIPLY', inside, b.math('DIVIDE', b.math('SUBTRACT', TAM, s), 0.004, clamp=True)), rev)
    base2 = b.mix(fil, base, srgb('#A9C1FF'))
    em = b.math('ADD', glow, b.math('MULTIPLY', fil, 2.7))
    b.L(base2, b.bsdf.inputs['Base Color']); b.L(base2, b.bsdf.inputs['Emission Color']); b.L(em, b.bsdf.inputs['Emission Strength'])
    b.bsdf.inputs['Roughness'].default_value = 0.62
    b.normal(nn, rev)                 # el relieve horneado aparece con su forma (si no, se ven "fantasmas" en el plato liso)
    return m


def mat_sensor(prefix):
    m = bpy.data.materials.new('PREVIEW_M_Sensor4'); b = NB(m)
    bcn, _ = b.tex(prefix + 'BC.png', False); _, mk = b.tex(prefix + 'M.png', True); _, nn = b.tex(prefix + 'N.png', True)
    T = b.value('ARMADO_T', 99.0)
    on = b.smoothrange(T, 1.02, 1.38)
    em = b.math('MULTIPLY', b.math('MULTIPLY', mk.outputs[1], on), 5.0)
    b.L(bcn.outputs['Color'], b.bsdf.inputs['Base Color']); b.L(bcn.outputs['Color'], b.bsdf.inputs['Emission Color'])
    b.L(em, b.bsdf.inputs['Emission Strength'])
    b.bsdf.inputs['Roughness'].default_value = 0.62
    b.normal(nn)
    return m


def mat_mando(prefix, brush='#C9876A'):
    """Como el material de Unreal: BC + normal; la perla (M.r) se tiñe del pincel; la luz (M.g) se enciende al final del armado."""
    m = bpy.data.materials.new('PREVIEW_M_Mando2'); b = NB(m)
    bcn, _ = b.tex(prefix + 'BC.png', False); _, mk = b.tex(prefix + 'M.png', True); _, nn = b.tex(prefix + 'N.png', True)
    T = b.value('ARMADO_T', 99.0)
    on = b.smoothrange(T, 1.10, 1.45)
    base = b.mix(b.math('MULTIPLY', mk.outputs[0], 0.55), bcn.outputs['Color'], srgb(brush))
    ecol = b.mix(mk.outputs[1], base, srgb(brush))
    st = b.math('MULTIPLY', b.math('ADD', b.math('MULTIPLY', mk.outputs[1], 7.0), b.math('MULTIPLY', mk.outputs[0], 1.1)), on)
    b.L(base, b.bsdf.inputs['Base Color']); b.L(ecol, b.bsdf.inputs['Emission Color']); b.L(st, b.bsdf.inputs['Emission Strength'])
    b.bsdf.inputs['Roughness'].default_value = 0.62
    b.normal(nn)
    return m


def mat_waves(info):
    w = info['ondas']
    m = bpy.data.materials.new('PREVIEW_M_Sensor4Waves')
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(n)
    b = type('B', (), {})()
    nb = NB.__new__(NB); nb.nt = nt
    uv = nb.n('ShaderNodeUVMap'); uv.uv_map = 'UV0'
    sp = nb.n('ShaderNodeSeparateXYZ'); nb.L(uv.outputs['UV'], sp.inputs[0])
    WT = nb.value('WAVE_T', 0.0); OP = nb.value('WAVE_OPACITY', 0.0)
    fr = nb.math('FRACT', nb.math('SUBTRACT', nb.math('MULTIPLY', sp.outputs['Y'], w['bandas']), WT))
    c5 = nb.math('SUBTRACT', fr, 0.5)
    g = nb.math('EXPONENT', nb.math('MULTIPLY', nb.math('MULTIPLY', c5, c5), -1.0 / (2 * w['sigma'] ** 2)))
    fin = nb.smoothrange(sp.outputs['Y'], 0.0, w['entrada'][1])
    fout = nb.smoothrange(sp.outputs['Y'], w['salida'][0], 1.0, 1.0, 0.0)
    a = nb.math('MULTIPLY', nb.math('MULTIPLY', nb.math('MULTIPLY', g, fin), fout), OP)
    emn = nb.n('ShaderNodeEmission'); emn.inputs['Color'].default_value = (*srgb(w['color']), 1); emn.inputs['Strength'].default_value = w['intensidad']
    tr = nb.n('ShaderNodeBsdfTransparent'); mx = nb.n('ShaderNodeMixShader')
    nb.L(a, mx.inputs['Fac']); nb.L(tr.outputs[0], mx.inputs[1]); nb.L(emn.outputs[0], mx.inputs[2])
    nb.L(mx.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences
        pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        R['gpu_error'] = repr(ex)
    sc.cycles.samples = 16; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 640, 480
    sc.view_settings.view_transform = 'AgX'
    sc.render.fps = 60
    info = json.load(open(os.path.join(D, 'piezas.json'), encoding='utf-8'))
    sk = {'paleta': 'SK_PaletteTerr4_SC.fbx', 'sensor': 'SK_Sensor4_SC.fbx', 'mando': 'SK_Mando2_R_SC.fbx'}[KIND]
    new = import_fbx(os.path.join(D, sk))
    arm = next(o for o in new if o.type == 'ARMATURE')
    meshes = [o for o in new if o.type == 'MESH']
    R['huesos'] = len(arm.data.bones)
    R['acciones'] = [a.name for a in bpy.data.actions]
    R['mallas'] = {o.name: [len(o.data.polygons), [u.name for u in o.data.uv_layers], len(o.vertex_groups)] for o in meshes}
    prefix = os.path.join(D, {'paleta': 'T_PaletteTerr4_', 'sensor': 'T_Sensor4_', 'mando': 'T_Mando2_'}[KIND])
    mat = {'paleta': mat_paleta, 'sensor': mat_sensor, 'mando': mat_mando}[KIND](prefix)
    for o in meshes:
        o.data.materials.clear(); o.data.materials.append(mat)
    waves = None
    if KIND == 'sensor':
        wn = import_fbx(os.path.join(D, 'SM_Sensor4Waves_SC.fbx'))
        waves = next(o for o in wn if o.type == 'MESH')
        wm = mat_waves(info); waves.data.materials.clear(); waves.data.materials.append(wm)
    # presentación (no es parte del modelo)
    pres = bpy.data.objects.new('PRES', None); sc.collection.objects.link(pres)
    for o in [arm] + ([waves] if waves else []):
        mw = o.matrix_world.copy(); o.parent = pres; o.matrix_world = mw
    world('#3F4451', '#9AA3BD', 0.16)
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    if KIND == 'paleta':
        area('KEY', (-1.1, -0.9, 1.2), 1.2, 75, (1.0, 0.975, 0.95)); area('FILL', (1.2, -0.7, 0.3), 1.5, 16, (0.8, 0.86, 1.0))
        area('RIM', (0.4, 1.3, 0.7), 1.0, 60, (0.9, 0.93, 1.0))
        cam.location = (0.0, -1.0, 0.82); look_at(cam, (0.0, 0.008, 0.006)); cd.lens = 78
    elif KIND == 'mando':
        ctr = Vector((0.004, 0.006, -0.024))
        area('KEY', ctr + Vector((-0.45, 0.35, 0.65)), 0.6, 18, (1.0, 0.975, 0.95)); area('FILL', ctr + Vector((0.6, -0.35, 0.15)), 0.8, 4, (0.8, 0.86, 1.0))
        area('RIM', ctr + Vector((0.25, -0.65, 0.35)), 0.5, 14, (0.9, 0.93, 1.0))
        dv = Vector((-0.62, -0.55, 0.55)).normalized()
        cam.location = ctr + dv * 0.5; look_at(cam, ctr); cd.lens = 85
    else:
        area('KEY', (-0.55, -0.45, 0.6), 0.6, 18, (1.0, 0.975, 0.95)); area('FILL', (0.6, -0.35, 0.15), 0.8, 4, (0.8, 0.86, 1.0))
        area('RIM', (0.2, 0.65, 0.35), 0.5, 16, (0.9, 0.93, 1.0))
        pres.rotation_euler = (0, 0, math.radians(120))
        cam.location = (0.0, -0.66, 0.17); look_at(cam, (0, 0, -0.01)); cd.lens = 80
    from mathutils import Vector as _V
    tnodes = [mat.node_tree.nodes['ARMADO_T']]
    os.makedirs(OUT, exist_ok=True)
    k = [0]
    bb = {}

    def shot(T, wt=None, wop=None):
        for n in tnodes:
            n.outputs[0].default_value = T
        if waves is not None:
            wn_ = waves.data.materials[0].node_tree.nodes
            wn_['WAVE_T'].outputs[0].default_value = wt or 0.0
            wn_['WAVE_OPACITY'].outputs[0].default_value = wop or 0.0
            waves.hide_render = not wop
        k[0] += 1
        sc.render.filepath = os.path.join(OUT, f'fr_{k[0]:04d}.png')
        bpy.ops.render.render(write_still=True)

    keyed = [o for o in meshes if o.data.shape_keys]
    R['morphs'] = [kb.name for o in keyed for kb in o.data.shape_keys.key_blocks]

    def assign(name):
        """Pone la toma (armado / desarmado) en el esqueleto y, si hay, en las formas (morph targets)."""
        rng, found = None, []
        for a_ in bpy.data.actions:
            if name not in a_.name or (name == 'Armado' and 'Desarmado' in a_.name):
                continue
            slots = list(getattr(a_, 'slots', []))
            targets = []
            for sl in slots:
                tt = getattr(sl, 'target_id_type', 'OBJECT')
                if tt == 'OBJECT':
                    targets.append((arm, sl))
                elif tt == 'KEY':
                    targets += [(o.data.shape_keys, sl) for o in keyed]
            if not slots:
                targets = [(arm, None)] if getattr(a_, 'id_root', 'OBJECT') == 'OBJECT' else [(o.data.shape_keys, None) for o in keyed]
            for idb, sl in targets:
                idb.animation_data_create(); idb.animation_data.action = a_
                if sl is not None:
                    try:
                        idb.animation_data.action_slot = sl
                    except BaseException:
                        pass
                found.append(f'{a_.name}->{idb.name}')
                if idb == arm:
                    rng = [int(round(x)) for x in a_.frame_range]
        R.setdefault('tomas', {})[name] = found
        return rng

    def play(name, Tfun, step=2):
        f0, f1 = assign(name)
        R.setdefault('rango', {})[name] = [f0, f1]
        for f in range(f0, f1 + 1, step):
            sc.frame_set(f)
            shot(Tfun((f - f0) / 60.0))
        return f1

    f_end = play('Armado', lambda t: t)
    # medidas en la pose armada
    dg = bpy.context.evaluated_depsgraph_get()
    for o in meshes:
        ev = o.evaluated_get(dg); me = ev.to_mesh()
        cs = [o.matrix_world @ v.co for v in me.vertices]
        bb[o.name] = [round((max(c[i] for c in cs) - min(c[i] for c in cs)) * 1000, 1) for i in range(3)]
        ev.to_mesh_clear()
    R['medidas_mm_armado'] = bb
    # fotos fijas armadas, desde abajo y de cerca (no van en el video)
    keep_cam = (cam.location.copy(), cam.rotation_euler.copy(), cd.lens)
    stills = {'paleta': [('abajo', (0.35, -0.75, -0.55), (0, 0.0, 0.0), 70), ('cerca', (0.06, -0.40, 0.30), (0.0, -0.03, 0.02), 60)],
              'sensor': [('abajo', (0.0, -0.45, -0.45), (0, 0, 0), 80), ('cerca', (0.0, -0.40, 0.20), (0, 0, 0), 60)],
              'mando': [('abajo', (0.15, 0.25, -0.5), (0.0, 0.02, -0.03), 80), ('cerca', (-0.15, -0.30, 0.10), (0.008, -0.035, 0.0), 80),
                        ('usuario', (-0.2, 0.42, 0.45), (0.002, 0.0, -0.03), 85),
                        ('abajo_cerca', (0.065, 0.065, -0.23), (0.008, -0.004, -0.03), 80)]
              + [(f'giro_{i}', (0.004 + 0.3 * math.cos(math.radians(a_)) * math.cos(math.radians(e_)), 0.006 + 0.3 * math.sin(math.radians(a_)) * math.cos(math.radians(e_)),
                               -0.024 + 0.3 * math.sin(math.radians(e_))), (0.004, 0.006, -0.024), 70)
                 for i, (a_, e_) in enumerate([(0, 20), (60, -30), (120, 25), (180, -20), (240, 30), (300, -35), (0, 85), (90, -80)])]}[KIND]
    for nm_, loc_, tg_, ln_ in stills:
        cam.location = loc_; look_at(cam, tg_); cd.lens = ln_
        for n in tnodes:
            n.outputs[0].default_value = 99.0
        sc.render.filepath = os.path.join(OUT, '..', f'foto_{nm_}.png')
        bpy.ops.render.render(write_still=True)
    cam.location, cam.rotation_euler, cd.lens = keep_cam
    if KIND == 'paleta':
        for _ in range(18):
            shot(99.0)
    elif KIND == 'mando':
        for _ in range(8):
            shot(99.0)
        play('Gatillo', lambda t: 99.0, step=1)
        for _ in range(8):
            shot(99.0)
        play('Gatillo', lambda t: 99.0, step=1)
        for _ in range(10):
            shot(99.0)
    else:
        for j in range(36):
            t = j / 30.0
            e = min(1.0, max(0.0, (t - 0.1) / 0.6)); e = e * e * (3 - 2 * e)
            shot(99.0, (t / 1.1) % 1.0, info['ondas']['opacidad'] * e)
        for j in range(9):
            t = 1.2 + j / 30.0
            shot(99.0, (t / 1.1) % 1.0, info['ondas']['opacidad'] * (1 - j / 9.0))
    sc.frame_set(f_end)
    play('Desarmado', lambda u: 1.5 - u * 1.25)
    R['cuadros'] = k[0]
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
print('V_REPORT ' + json.dumps(R))
