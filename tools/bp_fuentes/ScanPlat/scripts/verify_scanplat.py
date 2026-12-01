# verify_scanplat.py — the test of what goes to the Director: opens SK_ScanPlat_SC.fbx in a CLEAN Blender, gives it a
# material that imitates the Unreal one (same UV contract, same hand texture, same colors) and renders the IMPORTED
# takes: assembly → hold → disassembly, plus photos (3/4, user, top, side, lit = hands on).
#   blender -b --factory-startup -P verify_scanplat.py -- <ParaImportar/PlataformaEscaneo> <out dir>
import bpy, sys, os, math, json, traceback
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
D, OUT = os.path.abspath(argv[0]), os.path.abspath(argv[1])   # absolute: Blender writes relative render paths from the drive root
os.makedirs(os.path.join(OUT, 'cuadros'), exist_ok=True)
R = {}
QUICK = bool(os.environ.get('QUICK'))
info = json.load(open(os.path.join(D, 'piezas.json'), encoding='utf-8'))
E, PR = info['efectivo'], info['parametros']


def hex2lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


COL = {k: hex2lin(v) for k, v in info['colores'].items()}


class NB:
    def __init__(self, mat):
        self.nt = mat.node_tree
        for n in list(self.nt.nodes):
            self.nt.nodes.remove(n)

    def n(self, t, **kw):
        nd = self.nt.nodes.new(t)
        for k, v in kw.items():
            setattr(nd, k, v)
        return nd

    def L(self, a, b):
        self.nt.links.new(a, b)

    def sock(self, x, node, i):
        if isinstance(x, (int, float)):
            node.inputs[i].default_value = float(x)
        else:
            self.L(x, node.inputs[i])

    def m(self, op, a, b=0.0, clamp=False):
        nd = self.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        self.sock(a, nd, 0); self.sock(b, nd, 1)
        return nd.outputs[0]

    def ss(self, e0, e1, x):          # smoothstep(e0, e1, x)
        nd = self.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True)
        self.sock(x, nd, 0); nd.inputs[1].default_value = e0; nd.inputs[2].default_value = e1
        nd.inputs[3].default_value = 0.0; nd.inputs[4].default_value = 1.0
        return nd.outputs[0]

    def band(self, x, w, aa=0.03):    # 1 where |x| < w (soft by aa)
        return self.m('SUBTRACT', 1.0, self.ss(w - aa, w + aa, self.m('ABSOLUTE', x)))

    def rgb(self, c):
        nd = self.n('ShaderNodeRGB'); nd.outputs[0].default_value = (*c, 1.0)
        return nd.outputs[0]

    def mix(self, a, b, f):
        nd = self.n('ShaderNodeMix', data_type='RGBA', clamp_factor=True)
        self.sock(f, nd, 0)
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                nd.inputs[i].default_value = (*x, 1.0)
            else:
                self.L(x, nd.inputs[i])
        return nd.outputs[2]

    def cmul(self, a, b):
        nd = self.n('ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY', clamp_factor=True)
        nd.inputs[0].default_value = 1.0
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                nd.inputs[i].default_value = (*x, 1.0)
            elif isinstance(x, float):
                nd.inputs[i].default_value = (x, x, x, 1.0)
            else:
                self.L(x, nd.inputs[i])
        return nd.outputs[2]

    def uvx(self, name):
        u = self.n('ShaderNodeUVMap'); u.uv_map = name
        s = self.n('ShaderNodeSeparateXYZ'); self.L(u.outputs[0], s.inputs[0])
        return s.outputs[0], s.outputs[1]

    def val(self, name, v):
        nd = self.n('ShaderNodeValue'); nd.name = name; nd.outputs[0].default_value = v
        return nd.outputs[0]


def body_material():
    mat = bpy.data.materials.new('M_ScanPlat_SC_preview'); mat.use_nodes = True
    b = NB(mat)
    d, _ = b.uvx('Distancia'); kind, _ = b.uvx('Zona'); u0, v0 = b.uvx('UV0')
    drawnP, lightP, wakeP, litP = b.val('Drawn', 1.0), b.val('LightOn', 1.0), b.val('Wake', 0.0), b.val('LineLit', PR['lineRest'])
    # the hands: sd = (R - 0.5) * 2.4 cm
    uvn = b.n('ShaderNodeUVMap'); uvn.uv_map = 'UV0'
    tex = b.n('ShaderNodeTexImage', interpolation='Linear', extension='EXTEND')
    tex.image = bpy.data.images.load(os.path.join(D, 'T_ScanPlat_Manos.png')); tex.image.colorspace_settings.name = 'Non-Color'
    b.L(uvn.outputs[0], tex.inputs[0])
    sd = b.m('MULTIPLY', b.m('SUBTRACT', tex.outputs[0], 0.5), 2.4)
    # shading: fake N·L (like the other packages) and the dark inside of the halves
    geo = b.n('ShaderNodeNewGeometry')
    dot = b.n('ShaderNodeVectorMath', operation='DOT_PRODUCT'); b.L(geo.outputs['Normal'], dot.inputs[0])
    dot.inputs[1].default_value = Vector((-0.45, -0.55, 0.70)).normalized()
    dif = b.m('ADD', b.m('MULTIPLY', dot.outputs['Value'], 0.6), 0.45, clamp=True)
    isTop = b.m('SUBTRACT', 1.0, b.ss(0.3, 0.7, kind))
    base = b.mix(COL['sFace'], COL['sBand'], b.m('MULTIPLY', b.ss(0.5, 1.0, kind), b.m('SUBTRACT', 1.0, b.ss(1.5, 2.0, kind))))
    base = b.mix(base, COL['sJoint'], b.m('SUBTRACT', 1.0, b.ss(0.3, 0.7, b.m('ABSOLUTE', b.m('SUBTRACT', kind, 2.0)))))
    base = b.mix(base, COL['sBase'], b.ss(2.4, 2.9, kind))
    inTray = b.m('MULTIPLY', isTop, b.ss(E['trayD'] - 0.03, E['trayD'] + 0.03, d))
    base = b.mix(base, COL['sLam'], inTray)
    inH = b.m('MULTIPLY', inTray, b.m('SUBTRACT', 1.0, b.ss(-0.03, 0.03, sd)))
    # the hands are drawn from the wrist to the fingertips: z (web) from UV0.v
    zw = b.m('SUBTRACT', ZMAX, b.m('MULTIPLY', v0, ZMAX - ZMIN))
    drawn = b.ss(-0.05, 0.05, b.m('SUBTRACT', b.m('MULTIPLY', drawnP, 1.15), b.m('DIVIDE', b.m('ADD', b.m('SUBTRACT', 1.0, zw), 8.0), 22.0)))
    base = b.mix(base, COL['sWell'], b.m('MULTIPLY', inH, drawn))
    shade = b.mix(COL['sShadow'], (1.0, 1.0, 1.0), dif)
    c = b.cmul(base, shade)
    c = b.cmul(c, b.m('SUBTRACT', 1.0, b.m('MULTIPLY', PR['trayShade'], b.m('MULTIPLY', inTray, b.m('EXPONENT', b.m('DIVIDE', b.m('MAXIMUM', b.m('SUBTRACT', d, E['trayD']), 0.0), -0.35))))))
    # light under the plane (rest glow; hands on: glow + light from the step's edge)
    dFoot = E['dFoot']
    onPlane = b.m('MULTIPLY', isTop, b.ss(dFoot - 0.05, dFoot + 0.02, d))
    edgeL = b.m('MULTIPLY', b.m('EXPONENT', b.m('DIVIDE', b.m('MAXIMUM', b.m('SUBTRACT', d, dFoot), 0.0), -0.9)), PR['edgeGlow'])
    under = b.m('MULTIPLY', onPlane, b.m('ADD', b.m('MULTIPLY', PR['glowRest'], lightP), b.m('MULTIPLY', wakeP, b.m('ADD', PR['glowOn'], edgeL))), clamp=True)
    c = b.mix(c, COL['cScan'], b.m('MULTIPLY', under, b.m('SUBTRACT', 1.0, b.m('MULTIPLY', inH, 0.35))))
    # hairline on the face, and the ribbon at the foot of the step
    hl = b.m('MULTIPLY', isTop, b.band(b.m('SUBTRACT', d, E['hairline_d']), PR['hairW'], 0.02))
    c = b.mix(c, b.cmul(shade, COL['sJoint']), b.m('MULTIPLY', hl, 0.75))
    rb = b.m('MULTIPLY', isTop, b.band(b.m('SUBTRACT', d, dFoot + PR['ribbonW'] * 0.5), PR['ribbonW'], 0.02))
    ribLevel = b.m('ADD', PR['ribbonRest'], b.m('MULTIPLY', wakeP, PR['ribbonOn'] - PR['ribbonRest']))
    ribCol = b.mix(tuple(x * 0.9 for x in COL['sJoint']), COL['cLight'], b.m('MULTIPLY', b.m('MULTIPLY', ribLevel, 1.1), lightP, clamp=True))
    c = b.mix(c, ribCol, rb)
    # the hand lines (+ a fine second line outside)
    lineCol = b.mix(COL['sJoint'], COL['cLight'], litP)
    hl1 = b.m('MULTIPLY', b.m('MULTIPLY', inTray, drawn), b.band(sd, PR['lineW'], 0.025))
    c = b.mix(c, lineCol, b.m('MULTIPLY', hl1, b.m('ADD', 0.5, litP, clamp=True)))
    hl2 = b.m('MULTIPLY', b.m('MULTIPLY', inTray, drawn), b.band(b.m('SUBTRACT', sd, PR['handOuter']), PR['lineW'] * 0.6, 0.025))
    c = b.mix(c, lineCol, b.m('MULTIPLY', b.m('MULTIPLY', hl2, PR['handOuterStr']), b.m('ADD', 0.35, b.m('MULTIPLY', litP, 0.6), clamp=True)))
    # the inside of a half while it assembles: the family's dark gap
    c = b.mix(c, b.cmul(b.mix((0.016, 0.02, 0.035), (0.027, 0.034, 0.058), dif), 1.0), geo.outputs['Backfacing'])
    em = b.n('ShaderNodeEmission'); b.L(c, em.inputs['Color']); em.inputs['Strength'].default_value = 1.0
    out = b.n('ShaderNodeOutputMaterial'); b.L(em.outputs[0], out.inputs['Surface'])
    return mat


def look_at(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat('-Z', 'Y').to_euler()


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.context.view_layer.update()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences
        pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for dv in pf.devices:
            dv.use = True
        sc.cycles.device = 'GPU'
    except BaseException as ex:
        R['gpu_error'] = repr(ex)
    sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform = 'Standard'
    sc.render.fps = 60
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs['Color'].default_value = (*hex2lin('#2B303B'), 1)
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'SK_ScanPlat_SC.fbx'))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == 'ARMATURE')
    me = next(o for o in new if o.type == 'MESH')
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, 'SM_ScanPlatAros_SC.fbx'))
    aros = [o for o in bpy.data.objects if o not in before]
    for o in aros:
        o.hide_render = True
    R['acciones'] = [a.name for a in bpy.data.actions]
    R['malla'] = dict(tris=sum(len(p.vertices) - 2 for p in me.data.polygons), uv=[u.name for u in me.data.uv_layers],
                      huesos=[b_.name for b_ in arm.data.bones],
                      morphs=len(me.data.shape_keys.key_blocks) - 1 if me.data.shape_keys else 0)
    R['aros'] = [(o.name, len(o.data.polygons), [u.name for u in o.data.uv_layers]) for o in aros if o.type == 'MESH']
    # z range (web) of UV0 = the outline's depth: from the rest mesh (Blender -Y = web +z)
    co = [me.matrix_world @ v.co for v in me.data.vertices]
    # (the FBX import keeps meters; web z = -Blender y * 100)
    zs = [-c.y * 100 for c in co]
    ZMIN, ZMAX = min(zs), max(zs)
    R['caja_reimportada_cm'] = [round((max(c[i] for c in co) - min(c[i] for c in co)) * 100, 2) for i in range(3)]
    mat = body_material()
    me.data.materials.clear(); me.data.materials.append(mat)
    nodes = mat.node_tree.nodes
    key = me.data.shape_keys

    def assign(name):
        rng, found = None, []
        want = f'A_ScanPlat_{name}_SC'
        for a_ in bpy.data.actions:
            if not a_.name.endswith(want):
                continue
            sl = list(getattr(a_, 'slots', []))
            idbs = [arm] if a_.name.startswith(arm.name + '|') else ([key] if key and a_.name.split('|')[0] == key.name else [])
            for idb in idbs:
                idb.animation_data_create(); idb.animation_data.action = a_
                if sl:
                    try:
                        idb.animation_data.action_slot = sl[0]
                    except BaseException:
                        pass
                found.append(f'{a_.name}->{idb.name}')
                if rng is None or idb == key:
                    rng = [int(round(x)) for x in a_.frame_range]
        R.setdefault('tomas', {})[name] = found
        return rng

    # the platform floats tilted toward the person (the back up), as in the lab
    arm.rotation_euler = (math.radians(PR['tilt']), 0, 0)
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    tgt = (0.0, 0.0, -0.02)

    def view(az, el, dist, lens, t=tgt):
        a, e = math.radians(az), math.radians(el)
        cam.location = (math.sin(a) * math.cos(e) * dist, -math.cos(a) * math.cos(e) * dist, math.sin(e) * dist + t[2])
        look_at(cam, t); cd.lens = lens

    def setp(drawn, light, wake=0.0, lit=PR['lineRest']):
        nodes['Drawn'].outputs[0].default_value = drawn
        nodes['LightOn'].outputs[0].default_value = light
        nodes['Wake'].outputs[0].default_value = wake
        nodes['LineLit'].outputs[0].default_value = lit
    k = [0]

    def shot(tag=None):
        k[0] += 1
        sc.render.filepath = os.path.join(OUT, 'cuadros', f'fr_{k[0]:04d}.png') if tag is None else os.path.join(OUT, tag + '.png')
        bpy.ops.render.render(write_still=True)

    def sm(a, b_, x):
        t = min(1, max(0, (x - a) / (b_ - a))); return t * t * (3 - 2 * t)
    view(32, 26, 0.9, 42)
    f0, f1 = assign('Armado'); R['rango_armado'] = [f0, f1]
    for f in (range(f0, f1 + 1) if not QUICK else (f0 + 12, f0 + 24, f0 + 34, f0 + 42)):
        T = 1.5 * (f - f0) / (f1 - f0)
        setp(sm(1.05, 1.42, T), sm(1.10, 1.46, T)); sc.frame_set(f); shot()
    for _ in range(40 if not QUICK else 0):
        shot()
    g0, g1 = assign('Desarmado'); R['rango_desarmado'] = [g0, g1]
    for f in (range(g0, g1 + 1) if not QUICK else (g0 + 30,)):
        T = 1.5 * (1 - (f - g0) / (g1 - g0))
        setp(sm(1.05, 1.42, T), sm(1.10, 1.46, T)); sc.frame_set(f); shot()
    for _ in range(20 if not QUICK else 0):
        shot()
    # measures of the imported assembly at its last frame
    assign('Armado'); sc.frame_set(f1)
    dg = bpy.context.evaluated_depsgraph_get(); ev = me.evaluated_get(dg).to_mesh()
    arm.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); ev = me.evaluated_get(dg).to_mesh()
    ws = [me.matrix_world @ v.co for v in ev.vertices]
    R['caja_armado_reimportado_cm'] = [round((max(c[i] for c in ws) - min(c[i] for c in ws)) * 100, 2) for i in range(3)]
    me.evaluated_get(dg).to_mesh_clear()
    assign('Desarmado'); sc.frame_set(g1)
    dg = bpy.context.evaluated_depsgraph_get(); ev = me.evaluated_get(dg).to_mesh()
    ws = [me.matrix_world @ v.co for v in ev.vertices]
    R['caja_desarmado_final_cm'] = [round((max(c[i] for c in ws) - min(c[i] for c in ws)) * 100, 3) for i in range(3)]
    me.evaluated_get(dg).to_mesh_clear()
    assign('Armado'); sc.frame_set(f1); arm.rotation_euler = (math.radians(PR['tilt']), 0, 0)
    # photos
    sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.cycles.samples = 48 if not QUICK else 16
    setp(1, 1)
    for tag, az, el, dist, lens in (('1_tres_cuartos', 32, 26, 0.9, 42), ('2_vista_del_usuario', 0, 48, 0.78, 32),
                                    ('3_desde_arriba', 0, 89, 0.9, 40), ('4_perfil', 90, 4, 0.85, 45)):
        view(az, el, dist, lens); shot(tag)
    setp(1, 1, wake=1.0, lit=PR['lineLit'])
    view(32, 26, 0.9, 42); shot('5_manos_puestas_encendida')
    view(0, 48, 0.78, 32); shot('6_manos_puestas_vista_del_usuario')
    R['ok'] = True
except BaseException:
    R['error'] = traceback.format_exc()
with open(os.path.join(OUT, 'verify_report.json'), 'w', encoding='utf-8') as f:
    json.dump(R, f, ensure_ascii=False, indent=1)
print('REPORT', json.dumps(R, ensure_ascii=False)[:2500])
