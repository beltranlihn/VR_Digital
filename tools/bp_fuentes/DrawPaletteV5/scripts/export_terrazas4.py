# export_terrazas4.py — deja la paleta "terrazas" v8 LISTA PARA IMPORTAR en Unreal (Quest 3).
# Lo llama gen_palette_terrazas4.py con PAL_EXPORT=1, después de construir el modelo alto (sin selección y sin luz en
# el canal: eso lo pone el material en Unreal). Salida: VR_Test/Saved/ClaudeScripts/ParaImportar/PaletaDibujo/
#   SK_PaletteTerr4_SC.fbx        malla con esqueleto + 2 animaciones (armado 1,5 s · desarmado 1,2 s)
#   SM_PaletteTerr4_Piezas_SC.fbx las 11 piezas sueltas (estáticas), cada una con el pivote en su hueso
#   T_PaletteTerr4_BC/_N/_M.png   color · normal (DirectX) · máscara (R aparición, G luz, B barrido, A canal)
#   piezas.json · PaletteTerrazas4_Quest.blend · preview/
import bpy, math, os, sys, json, time, shutil
import numpy as np
from mathutils import Matrix, Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'QuestExport')))
import quest_export as Q

DST = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'PaletaDibujo'))
TARGET = dict(plate=14000, pad=600, erase=500, knob=500)
TEX = 2048
EXPLODE = Vector((0.0, 0.0, 0.4))
D_ARMADO, D_DESARMADO = 1.5, 1.2


def rigid(m):
    return Matrix.Translation(m.to_translation()) @ m.to_quaternion().to_matrix().to_4x4()


def run(G):
    t_start = time.time()
    R = G['REPORT']; R['export'] = {}
    os.makedirs(DST, exist_ok=True)
    LY, COMP, ITEMS, ss = G['LY'], G['COMP'], G['ITEMS'], G['ss']
    kob, KNOB = G['kob'], G['KNOB']
    plate = COMP['plate']
    M = COMP['M']
    sc = bpy.context.scene

    def flat(a):
        return np.concatenate([a[0, :1], a[1:M - 1].ravel(), a[M - 1, :1]])

    # ---------- 1. componentes del relieve como atributos del plato alto (para pesar los huesos)
    tm = COMP['tm']
    comps = {'terrC': COMP['terr'][0], 'terrB': COMP['terr'][1], 'borr': COMP['er'], 'canal': COMP['chan']}
    for j, it in enumerate(ITEMS):
        comps[f'enc{j}'] = COMP['sock'][j]
    Htot = sum(comps.values())
    comps = {k: v * tm for k, v in comps.items()}
    comps['rampa'] = COMP['RAMPZ'] * ss(1.0, G['PLATE']['zE'], COMP['Z0'] + Htot * tm)
    for k, v in comps.items():
        Q.set_point_attr(plate, 'C_' + k, flat(v).astype(np.float32))
    # coordenada del canal del tamaño (0 fuera; 0,1..1 a lo largo del canal, de fino a grueso)
    X, Y = COMP['X'], COMP['Y']
    Cx, Cy = LY.C
    rC = np.hypot(X - Cx, Y - Cy); phiC = np.arctan2(X - Cx, Cy - Y)
    T = LY.TRACK; a = T['half_arc'] / T['radius']
    sb = np.clip((phiC + a) / (2 * a), 0, 1)
    dmin = np.hypot(rC - T['radius'], np.maximum(np.abs(phiC) - a, 0.0) * T['radius'])
    wt = T['w0'] + (T['w1'] - T['w0']) * sb
    floor = 1 - ss(wt - 2.4, wt - 1.4, dmin)
    Q.set_point_attr(plate, 'ChanS', flat(floor * (0.1 + 0.9 * sb) * tm).astype(np.float32))

    # ---------- 2. piezas bajas
    pieces = [dict(name='Plate', pid=0, high=plate, bone='root')]
    for it in ITEMS:
        if it['role'] == 'color':
            nm, bn, pid = f"Color{it['idx']}", f"tecla_color{it['idx']}", 1 + it['idx']
        elif it['role'] == 'brush':
            nm, bn, pid = f"Brush{it['idx']}", f"tecla_pincel{it['idx']}", 5 + it['idx']
        else:
            nm, bn, pid = 'Erase', 'tecla_borrar', 9
        pieces.append(dict(name=nm, pid=pid, high=it['ob'], bone=bn, item=it))
    pieces.append(dict(name='ScaleKnob', pid=10, high=kob, bone='perilla'))
    for p in pieces:                    # los altos ceden su nombre: si no, las piezas exportadas saldrían con ".001"
        p['high'].name = 'HIGH_' + p['name']
        p['high'].data.name = 'HIGH_' + p['name']
    lows = []
    for p in pieces:
        tgt = TARGET['plate'] if p['pid'] == 0 else (TARGET['knob'] if p['pid'] == 10 else (TARGET['erase'] if p['pid'] == 9 else TARGET['pad']))
        lo, n0, n1 = Q.decimate_copy(p['high'], 'LOW_' + p['name'], tgt)
        R['export'].setdefault('tris', {})[p['name']] = [n0, n1]
        p['home'] = p['high'].matrix_world.copy()
        Q.set_point_attr(lo, 'PID', float(p['pid']))
        p['low'] = lo; lows.append(lo)
    # ---------- 3. explotar las teclas para hornear sin que se crucen con el plato
    for p in pieces[1:]:
        p['low'].matrix_world = Matrix.Translation(EXPLODE) @ p['low'].matrix_world
        p['high'].matrix_world = Matrix.Translation(EXPLODE) @ p['high'].matrix_world
    low = Q.join(lows, 'SK_PaletteTerr4_SC')
    Q.unwrap(low)
    mt = Q.bake_material(low, 'M_PaletteTerr4_SC')
    highs = [p['high'] for p in pieces]
    sc.cycles.samples = 8
    t0 = time.time()
    img_bc = Q.new_image('T_PaletteTerr4_BC', TEX, data=False)
    Q.bake(low, highs, img_bc, 'DIFFUSE', 0.0015, 0.004, pass_filter={'COLOR'})
    img_n = Q.new_image('T_PaletteTerr4_N', TEX)
    Q.bake(low, highs, img_n, 'NORMAL', 0.0015, 0.004)
    # máscara 1: R = cuándo aparece (s/1,5) · G = luz de las hendiduras · B = barrido (atrás 0 → adelante 1)
    ink = os.path.join(G['TEXDIR'], 'T_PaletteTerr4_Ink.png')

    def plate_mask(nt, em):
        def at(n):
            x = nt.nodes.new('ShaderNodeAttribute'); x.attribute_name = n; return x
        ar, ag, af = at('Reveal'), at('Glow'), at('Flow')
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
        mp.inputs['Scale'].default_value = (1 / 0.340, 1 / 0.310, 1.0)
        mp.inputs['Location'].default_value = (170.0 / 340.0, 145.0 / 310.0, 0.0)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(ink, check_existing=True); im.extension = 'CLIP'
        im.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(im.outputs['Color'], sp.inputs[0])
        nz = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Normal'], nz.inputs[0])
        up = nt.nodes.new('ShaderNodeMapRange'); up.inputs['From Min'].default_value = 0.7; up.inputs['From Max'].default_value = 0.9
        nt.links.new(nz.outputs['Z'], up.inputs['Value'])
        mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'
        nt.links.new(sp.outputs[1], mk.inputs[0]); nt.links.new(up.outputs['Result'], mk.inputs[1])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'MULTIPLY'; lt.inputs[1].default_value = G['ANIM_T']['labels'][0]
        nt.links.new(mk.outputs[0], lt.inputs[0])
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
        nt.links.new(ar.outputs['Fac'], mx.inputs[0]); nt.links.new(lt.outputs[0], mx.inputs[1])
        dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = D_ARMADO
        nt.links.new(mx.outputs[0], dv.inputs[0])
        cc = nt.nodes.new('ShaderNodeCombineColor')
        nt.links.new(dv.outputs[0], cc.inputs[0]); nt.links.new(ag.outputs['Fac'], cc.inputs[1]); nt.links.new(af.outputs['Fac'], cc.inputs[2])
        nt.links.new(cc.outputs[0], em.inputs['Color'])

    def plate_chan(nt, em):
        x = nt.nodes.new('ShaderNodeAttribute'); x.attribute_name = 'ChanS'
        cc = nt.nodes.new('ShaderNodeCombineColor')
        nt.links.new(x.outputs['Fac'], cc.inputs[0])
        nt.links.new(cc.outputs[0], em.inputs['Color'])

    imgs_m = []
    for builder, nm in ((plate_mask, 'T__M1'), (plate_chan, 'T__M2')):
        rest = [Q.emission_override(plate, builder)] + [Q.emission_override(p['high'], Q.emit_const((0, 0, 0))) for p in pieces[1:]]
        img = Q.new_image(nm, TEX)
        sc.cycles.samples = 4
        Q.bake(low, highs, img, 'EMIT', 0.0015, 0.004)
        for r in rest:
            r()
        imgs_m.append(img)
    R['export']['bake_s'] = round(time.time() - t0, 1)
    bc = Q.pixels(img_bc); bc[..., 3] = 1.0
    nn = Q.pixels(img_n); nn[..., 1] = 1.0 - nn[..., 1]; nn[..., 3] = 1.0     # verde invertido: convención DirectX (Unreal)
    m1, m2 = Q.pixels(imgs_m[0]), Q.pixels(imgs_m[1])
    mm = np.dstack([m1[..., 0], m1[..., 1], m1[..., 2], m2[..., 0]])
    p_bc, p_n, p_m = [os.path.join(DST, f'T_PaletteTerr4_{s}.png') for s in ('BC', 'N', 'M')]
    Q.save_png(img_bc, p_bc, bc); Q.save_png(img_n, p_n, nn)
    img_m = Q.new_image('T_PaletteTerr4_M', TEX); Q.save_png(img_m, p_m, mm)
    # ---------- 4. volver las teclas a su lugar
    me = low.data
    co = Q.get_co(me); pid = Q.get_point_attr(me, 'PID')
    co[pid >= 0.5] -= np.array(EXPLODE)
    Q.set_co(me, co)
    for p in pieces[1:]:
        p['high'].matrix_world = Matrix.Translation(-EXPLODE) @ p['high'].matrix_world
    Q.add_piece_uv(low, pid)
    # material de vista previa (en Unreal se reemplaza por el material del proyecto; el NOMBRE del slot queda)
    nt = mt.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ib = nt.nodes['BAKE_IMG']; ib.image = bpy.data.images.load(p_bc, check_existing=False)
    nt.links.new(ib.outputs['Color'], bsdf.inputs['Base Color'])

    # ---------- 5. esqueleto (raíz + teclas + perilla) y el relieve como MORPH TARGETS
    #   (si el relieve lo movieran huesos, Unreal no recalcularía las normales: el plato liso se sombrearía con terrazas)
    vids = {k: Q.get_point_attr(me, 'C_' + k) * (pid < 0.5) for k in comps}
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.03)]
    weights = {'root': (pid < 0.5).astype(float)}
    for p in pieces[1:]:
        bones.append(dict(name=p['bone'], matrix=rigid(p['home']), length=0.012, parent='root'))
        weights[p['bone']] = (np.abs(pid - p['pid']) < 0.5).astype(float)
    rig = Q.build_rig('SK_PaletteTerr4_SC_Rig', bones)
    Q.skin(low, rig, weights)
    low.shape_key_add(name='Basis', from_mix=False)
    base = Q.get_co(me)
    morphs = []
    for k, v in vids.items():
        if float(np.abs(v).max()) < 0.05:
            continue
        nm, prop = f'plano_{k}', f'm_{k}'
        sk = low.shape_key_add(name=nm, from_mix=False)
        sk.slider_min, sk.slider_max = -1.0, 2.0
        co = base.copy(); co[:, 2] -= v * 0.001
        sk.data.foreach_set('co', co.astype(np.float32).ravel())
        rig[prop] = 0.0
        drv = sk.driver_add('value').driver
        drv.type = 'AVERAGE'
        var = drv.variables.new(); var.name = 'w'; var.type = 'SINGLE_PROP'
        var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = f'["{prop}"]'
        morphs.append((k, prop, nm))
    R['export']['morphs'] = [m[2] for m in morphs]

    # ---------- 6. animaciones (las mismas curvas que el video aprobado)
    ANIM_T, pad_time, back, prog, sm = G['ANIM_T'], G['pad_time'], Q.back, Q.prog, Q.smooth
    zat = COMP['zat']
    x0, y0 = LY.arc_pt(T['radius'], -a)
    z0k = zat(x0, y0) + LY.ramp(y0)
    k_home = kob.matrix_world.copy()
    k_rot = kob.matrix_world.to_euler()

    def comp_factor(k, t):
        if k == 'terrC':
            return back(prog(t, *ANIM_T['terr'][0]), 1.4)
        if k == 'terrB':
            return back(prog(t, *ANIM_T['terr'][1]), 1.4)
        if k == 'canal':
            return back(prog(t, *ANIM_T['chan']), 0.8)
        if k == 'borr':
            return back(prog(t, *ANIM_T['er']), 1.4)
        if k == 'rampa':
            return sm(prog(t, 0.18, 0.55))
        j = int(k[3:]); tp = pad_time(ITEMS[j])
        return sm(prog(t, tp - 0.10, tp))

    def pose(t):
        s_app = max(0.0, back(prog(t, 0.0, 0.32), 1.0))
        su = 0.25 + 0.75 * s_app if t > 1e-6 else 1e-4
        S = Matrix.Diagonal((su, su, su, 1.0))
        out = {'root': S}
        for p in pieces[1:]:
            if p['pid'] == 10:
                pk = prog(t, 1.00, 1.32)
                if pk <= 0.0:
                    xk, yk = x0, y0; zk = z0k; s = 1e-4
                else:
                    skn = LY.TRACK['knob'] * back(pk, 0.6)
                    xk, yk = LY.arc_pt(T['radius'], -a + 2 * a * skn)
                    zk = z0k + (KNOB['z'] - z0k) * min(1.0, skn / max(LY.TRACK['knob'], 1e-6))
                    s = max(1e-4, min(1.0, back(min(1.0, pk * 2.5), 1.2)))
                out[p['bone']] = Matrix.Translation((xk * 0.001, yk * 0.001, zk * 0.001)) @ k_rot.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
                continue
            it = p['item']; tp = pad_time(it)
            pp = prog(t, tp, tp + 0.30)
            hl, hr = p['home'].to_translation(), p['home'].to_euler()
            if pp <= 0.0:
                out[p['bone']] = Matrix.Translation(hl) @ hr.to_matrix().to_4x4() @ Matrix.Diagonal((1e-4, 1e-4, 1e-4, 1)); continue
            q = back(pp, 0.5); r = back(pp, 0.9); s = max(1e-4, back(pp, 1.3))
            spin = math.radians(70 if it['role'] == 'color' else -70) * (1 - r)
            rot = Euler((hr.x, hr.y, hr.z + spin))
            out[p['bone']] = Matrix.Translation(hl + Vector((0, 0, 0.045)) * (1 - q)) @ rot.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
        return out

    sc.render.fps = Q.FPS
    order = [['root'], [b['name'] for b in bones[1:]]]
    nA, nD = int(round(D_ARMADO * Q.FPS)), int(round(D_DESARMADO * Q.FPS))
    t0 = time.time()
    def props(t):                         # peso de cada morph "plano_*": 1 = liso, 0 = relieve terminado
        return {prop: 1.0 - comp_factor(k, t) for k, prop, nm in morphs}
    Q.key_action(rig, 'A_PaletteTerr4_Armado_SC', nA, lambda f: pose(f / Q.FPS), order, lambda f: props(f / Q.FPS))
    Q.key_action(rig, 'A_PaletteTerr4_Desarmado_SC', nD, lambda f: pose(D_ARMADO * (1.0 - f / nD)), order,
                 lambda f: props(D_ARMADO * (1.0 - f / nD)))
    for k, prop, nm in morphs:
        rig[prop] = 0.0
    R['export']['anim_s'] = round(time.time() - t0, 1)
    for pb in rig.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    # ---------- 7. FBX con esqueleto
    for o in list(sc.objects):
        if o not in (low, rig):
            o.hide_set(True)
    Q.export_fbx(os.path.join(DST, 'SK_PaletteTerr4_SC.fbx'), [rig, low], anim=True)
    # ---------- 8. piezas estáticas (pivote = hueso de la pieza; todas en el origen dentro del FBX)
    statics = []
    for p in pieces:
        ob = bpy.data.objects.new(f"SM_PaletteTerr4_{p['name']}_SC", low.data.copy())
        Q.link(ob)
        ob.shape_key_clear()
        import bmesh
        bm = bmesh.new(); bm.from_mesh(ob.data)
        lay = bm.verts.layers.float.get('PID')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v[lay] - p['pid']) > 0.5], context='VERTS')
        bm.to_mesh(ob.data); bm.free()
        ob.data.transform(rigid(p['home']).inverted() if p['pid'] else Matrix.Identity(4))
        ob.data.name = ob.name
        statics.append(ob)
    Q.export_fbx(os.path.join(DST, 'SM_PaletteTerr4_Piezas_SC.fbx'), statics, anim=False)
    # ---------- 9. tabla de piezas
    info = dict(unidades='Blender: metros, +Y = atras (lo alto de la cuna), +Z = arriba. Unreal: cm.',
                material_slot='M_PaletteTerr4_SC', texturas=['T_PaletteTerr4_BC.png', 'T_PaletteTerr4_N.png', 'T_PaletteTerr4_M.png'],
                duraciones_s=dict(armado=D_ARMADO, desarmado=D_DESARMADO), fps=Q.FPS,
                canal_del_tamano=dict(centro_m=[Cx * 0.001, Cy * 0.001], radio_m=T['radius'] * 0.001, medio_arco_rad=a,
                                      formula='pos(s) = centro + radio*(sin(phi), -cos(phi)), phi = -medio_arco + 2*medio_arco*s, s 0..1 (0 fino, 1 grueso)',
                                      valor_inicial=LY.TRACK['knob']),
                piezas=[])
    for p in pieces:
        hm = p['home']
        info['piezas'].append(dict(pieza=f"SM_PaletteTerr4_{p['name']}_SC", hueso=p['bone'], piece_id=p['pid'],
                                   pos_m=[round(v, 5) for v in hm.to_translation()],
                                   rot_euler_xyz_grados=[round(math.degrees(v), 3) for v in hm.to_euler()],
                                   tris=R['export']['tris'][p['name']][1]))
    with open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8') as f:
        json.dump(info, f, ensure_ascii=False, indent=1)
    R['export']['huesos'] = [b['name'] for b in bones]
    R['export']['tris_total'] = Q.tri_count(low.data)
    # ---------- 10. .blend liviano con todo (sin el modelo alto)
    keep = {low, rig} | set(statics)
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'PaletteTerrazas4_Quest.blend'))
    R['export']['total_s'] = round(time.time() - t_start, 1)
