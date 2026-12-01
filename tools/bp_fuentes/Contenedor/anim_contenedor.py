# anim_contenedor.py — la APARICIÓN por piezas del contenedor y del HUD (como el panel: todo nace desde el centro, nada se
# estira). Sin las esferas: la ameba y el dato de la etapa entran desde Unreal.
#
# CONTENEDOR (1,6 s):
#   0,00–0,35  MEMBRANA: nace como gota en el centro y se abre como disco (ya con la forma de la cuna vacía)
#   0,15–0,60  CARA: nace como hilo en el borde de la membrana, se expande hacia afuera y se levanta
#   0,40–0,80  CANTO: baja desde la junta
#   0,55–1,00  ESPALDA: crece hacia atrás
#   0,80–1,55  GOTAS: se dibujan de a una, en horario (la cola queda fija, la cabeza corre) y suben del plano
#   (después, en la vista previa: el PESO — la membrana cede como si llegara la ameba, con un rebote)
# HUD (1,6 s):
#   0,00–0,50  LÁMINA de la ventana: gota → disco → píldora cuyos extremos ruedan hasta la forma de la ventana
#   0,22–0,72  MARCO (la cara): crece desde la ventana hacia el contorno y se levanta
#   0,45–0,80  MEMBRANAS: gota → disco en cada extremo
#   0,55–0,95  CANTO · 0,65–1,05 ESPALDA · 0,95–1,55 GOTAS
#
# Uso: blender -b -P anim_contenedor.py -- <dir> <muestras> <contenedor|hud> <stills|clip>   env CA_RES, CA_H, CA_TIMES
import bpy, os, sys, math, json, time, shutil, traceback
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import gen_contenedor2 as G

argv = sys.argv[sys.argv.index('--') + 1:]
OUT = argv[0]; SAMPLES = int(argv[1]); WHICH = argv[2]; MODE = argv[3]
RES = tuple(int(x) for x in os.environ.get('CA_RES', '960x600').split('x'))
H = float(os.environ.get('CA_H', '0.018'))
REPORT = {}
FPS = 30
THK = 0.10                                   # espesor de la pieza membrana (bajo la superficie de la cuna)


def cl(x):
    return min(1.0, max(0.0, x))


def ease(x):
    x = cl(x); return 1 - (1 - x) ** 3


def sm(x):
    x = cl(x); return x * x * (3 - 2 * x)


def back(x, k=0.7):
    x = cl(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


def sint(fs, k=0.014):
    """Intersección SUAVE de varios SDF (los cortes de crecimiento salían dentados con max neto)."""
    d = fs[0]
    for x in fs[1:]:
        d = G.smax(d, x, k)
    return d


def big(v):
    return np.full_like(v, 1e3) if hasattr(v, 'shape') else 1e3


# ------------------------------------------------------------------ piezas por tiempo
def pieces_container(t, w):
    full = G.body_sdf('disc', [0.0], [w])
    J = lambda p: G.joint_z(p, 'disc')
    zb = lambda p: G.SLAB_B + G.SLAB_TILT * p[:, 0]
    r_ = lambda p: np.sqrt(p[:, 0] ** 2 + p[:, 1] ** 2)
    zc, rr = G.cradle(w)
    shell = lambda p: G.sd_sphere(p, (0, 0, zc), rr) - THK
    rm = G.MEM_J * ease(t / 0.35)
    rf = G.MEM_J + (1.25 - G.MEM_J) * ease((t - 0.15) / 0.45)
    ztop = lambda p: J(p) + (0.30) * back((t - 0.18) / 0.45)
    s_c = ease((t - 0.40) / 0.40); s_b = ease((t - 0.55) / 0.45)
    P = {}
    if rm > 1e-3:
        P['Membrana'] = lambda p: sint([full(p), shell(p), r_(p) - rm])
    if t > 0.15:
        P['Cara'] = lambda p: sint([full(p), J(p) - p[:, 2], G.MEM_J - r_(p), r_(p) - rf, p[:, 2] - ztop(p)])
    if s_c > 1e-3:
        P['Canto'] = lambda p: sint([full(p), p[:, 2] - J(p), zb(p) - p[:, 2], -shell(p),
                                                  (J(p) - (J(p) - zb(p) + 0.02) * s_c) - p[:, 2]])
    if s_b > 1e-3:
        P['Espalda'] = lambda p: sint([full(p), p[:, 2] - zb(p), -shell(p), (zb(p) - 0.62 * s_b) - p[:, 2]])
    drops = []
    for k in range(5):
        t0 = 0.80 + 0.11 * k
        g = ease((t - t0) / 0.32)
        if g > 1e-3:
            drops.append((k, g, ease((t - t0 - 0.06) / 0.30), 0.0))
    return P, full, drops, (lambda V: G.band_attrs(V, 'disc', [0.0], [w])), None


def pieces_hud(t):
    full = G.body_sdf('hud', [-G.HUD_D, G.HUD_D], [0.0, 0.0])
    J = lambda p: G.joint_z(p, 'hud')
    L = G.HUD_D + 1.0
    zb = lambda p: G.SLAB_B + G.SLAB_TILT * p[:, 0] / L
    zc, rr = G.cradle(0.0)
    shell = lambda p: np.minimum(G.sd_sphere(p, (-G.HUD_D, 0, zc), rr), G.sd_sphere(p, (G.HUD_D, 0, zc), rr)) - THK
    rpod = lambda p: np.minimum(np.sqrt((p[:, 0] + G.HUD_D) ** 2 + p[:, 1] ** 2), np.sqrt((p[:, 0] - G.HUD_D) ** 2 + p[:, 1] ** 2))
    # lámina: gota → disco → píldora (los extremos ruedan) ∩ la forma final de la ventana
    b = (G.WIN_HY + 0.05) * ease(t / 0.28); a = 2.2 * ease((t - 0.12) / 0.38)
    cap = lambda p: np.sqrt(np.maximum(np.abs(p[:, 0]) - a, 0) ** 2 + p[:, 1] ** 2) - b
    glass_final = lambda p: np.maximum(G.window2d(p) + 0.012, np.abs(p[:, 2] - G.GLASS_Z) - 0.006)
    g = 3.0 * ease((t - 0.22) / 0.50)
    ztop = lambda p: J(p) + 0.30 * back((t - 0.25) / 0.45)
    rm = G.MEM_J * ease((t - 0.45) / 0.35)
    s_c = ease((t - 0.55) / 0.40); s_b = ease((t - 0.65) / 0.40)
    P = {}
    if b > 1e-3:
        P['Lamina'] = lambda p: np.maximum(glass_final(p), cap(p))
    if g > 1e-3:
        P['Cara'] = lambda p: sint([full(p), J(p) - p[:, 2], G.MEM_J - rpod(p), G.window2d(p) - g, p[:, 2] - ztop(p)])
    if rm > 1e-3:
        P['Membrana'] = lambda p: sint([full(p), shell(p), rpod(p) - rm])
    if s_c > 1e-3:
        P['Canto'] = lambda p: sint([full(p), p[:, 2] - J(p), zb(p) - p[:, 2], -shell(p),
                                                  (J(p) - (J(p) - zb(p) + 0.02) * s_c) - p[:, 2]])
    if s_b > 1e-3:
        P['Espalda'] = lambda p: sint([full(p), p[:, 2] - zb(p), -shell(p), (zb(p) - 0.62 * s_b) - p[:, 2]])
    drops = []
    for k in range(5):
        t0 = 0.90 + 0.085 * k                      # (igual que el paquete: la última termina en 1,6 s)
        gg = ease((t - t0) / 0.32)
        if gg > 1e-3:
            drops.append((k, gg, ease((t - t0 - 0.06) / 0.30), G.HUD_D))
    return P, full, drops, (lambda V: G.band_attrs(V, 'hud', [-G.HUD_D, G.HUD_D], [0.0, 0.0])), G.bend


# ------------------------------------------------------------------ escena
def clear_dynamic():
    for o in list(bpy.data.objects):
        if o.get('dyn'):
            me = o.data; bpy.data.objects.remove(o, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)


def build_frame(t, root, mats, w=0.0):
    clear_dynamic()
    if WHICH == 'hud':
        P, full, drops, attrs, bend = pieces_hud(t)
        lo, hi = (-G.HUD_D - 1.1, -1.1, -0.82), (G.HUD_D + 1.1, 1.1, 0.25)
    else:
        P, full, drops, attrs, bend = pieces_container(t, w)
        lo, hi = (-1.1, -1.1, -0.82), (1.1, 1.1, 0.25)
    bend = bend or (lambda V: V)
    n = 0
    for nm, f in P.items():
        if nm == 'Lamina':
            V, Q = G.surface_nets(f, (-2.4, -0.95, G.GLASS_Z - 0.04), (2.4, 0.95, G.GLASS_Z + 0.04), 0.012)
        else:
            V, Q = G.surface_nets(f, lo, hi, H)
        if len(Q) == 0:
            continue
        ob = G.mesh_from(f'A_{nm}', bend(V), Q, [mats['Lente'] if nm == 'Lamina' else mats['Cuerpo']], root)
        if nm != 'Lamina':
            G.add_attrs(ob, *attrs(V))
        ob['dyn'] = True; n += len(Q)
    for (k, gg, hg, cx) in drops:
        Vd, Fd, tt = G.drop_verts(k, full, cx=cx, grow=gg, hgrow=max(hg, 0.02))
        ob = G.mesh_from(f'A_Gota{k}', bend(Vd), Fd, [mats[f'Carga{k}']], root)
        ob.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', tt.astype(np.float32))
        ob['dyn'] = True
    return n


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'
    try:
        pf = bpy.context.preferences.addons['cycles'].preferences; pf.compute_device_type = 'OPTIX'; pf.get_devices()
        for d in pf.devices:
            d.use = True
        sc.cycles.device = 'GPU'
    except BaseException:
        pass
    sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = RES
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except BaseException:
        pass
    mats = {'Cuerpo': G.body_material(), 'Lente': G.glass_edge('M_HUD_Ventana', G.COL['Lente'], 0.16, 0.45, 0.9)}
    for k in range(5):
        mats[f'Carga{k}'] = G.drop_material(k)
    G.world('#34373E', '#8E96AA', 0.05)
    tgt = Vector((0.0, 0.0, 0.30))
    G.area('KEY', tgt + Vector((-0.50, -0.10, 0.40)), 0.22, 30, (1.0, 0.97, 0.93), tgt)
    G.area('FILL', tgt + Vector((0.50, -0.55, -0.10)), 0.6, 2.4, (0.84, 0.88, 1.0), tgt)
    G.area('RIM', tgt + Vector((0.35, 0.55, 0.40)), 0.3, 16, (0.92, 0.94, 1.0), tgt)
    root = G.empty('A_Raiz', (0, 0, 0.30), scale=G.RC_HUD if WHICH == 'hud' else G.RC_SOLO)
    cd = bpy.data.cameras.new('CAM'); cam = bpy.data.objects.new('CAM', cd); sc.collection.objects.link(cam); sc.camera = cam
    c0 = Vector((0, 0, 0.30))
    if WHICH == 'hud':
        cam.location = c0 + Vector((-0.28, -0.35, 0.12)); G.look_at(cam, c0 + Vector((0, 0.01, 0))); cd.lens = 50
    else:
        cam.location = c0 + Vector((-0.17, -0.21, 0.09)); G.look_at(cam, c0 + Vector((0, 0.004, -0.004))); cd.lens = 50
    if MODE == 'stills':
        times = [float(x) for x in os.environ.get('CA_TIMES', '0.12,0.3,0.5,0.75,1.0,1.3,1.6').split(',')]
        seq = [(t, 0.0) for t in times]
    else:
        seq = [(k / FPS, 0.0) for k in range(int(1.6 * FPS) + 1)] + [(1.6, 0.0)] * 12
        if WHICH != 'hud':                   # el peso: la membrana cede (0 → 1,06 → 1) y queda
            for k in range(1, 22):
                u = k / 21; seq.append((1.6, 1.0 + 0.06 * math.sin(math.pi * cl((u - 0.55) / 0.45)) if u > 0.55 else ease(u / 0.55)))
            seq += [(1.6, 1.0)] * 12
    od = os.path.join(OUT, f'{WHICH}_{MODE}'); os.makedirs(od, exist_ok=True)
    cache = {}
    T0 = time.time()
    for fi, (t, w) in enumerate(seq):
        dst = os.path.join(od, f'f_{fi:03d}.png'); key = (round(t, 4), round(w, 4))
        if key in cache:
            shutil.copyfile(cache[key], dst); continue
        build_frame(t, root, mats, w)
        sc.render.filepath = dst; bpy.ops.render.render(write_still=True); cache[key] = dst
    REPORT['cuadros'] = len(seq); REPORT['s'] = round(time.time() - T0, 1)
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('CA_REPORT ' + json.dumps(REPORT))
