# export_contenedor2.py — v2 del paquete ParaImportar/ContenedorHUD (2026-11-23).
# Beltrán sobre la v1: "los UV se ven horribles y las gotas te quedaron separadas... salió pésimo". Causas de la v1:
#   · texturas horneadas sobre una malla diezmada con UV automáticas → rayas, costurones y manchas negras
#   · piezas SÓLIDAS separadas (con caras internas) → el peso deformaba solo la membrana y se rasgaba contra el resto
#   · las gotas apoyadas sobre la superficie ideal (SDF); la malla diezmada queda más abajo → flotaban
# v2:
#   · UNA superficie exterior lisa por objeto (sin caras internas); las piezas son REGIONES que comparten vértices
#   · SIN texturas: juntas, espalda y máscaras las dibuja el material con valores en canales UV (líneas nítidas)
#   · aparición ENCADENADA: lo que todavía no nació se pliega sobre el borde de lo que ya nació (caras de área 0)
#   · peso EXACTO: los vértices cerca de la cuna se proyectan sobre la forma con peso (todo cede junto)
#   · gotas trazadas sobre la MALLA real (y sobre la malla con peso), apenas hundidas
# Uso: blender -b -P export_contenedor2.py -- <contenedor|hud|ambos>
import bpy, bmesh, os, sys, math, json, time, traceback
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', 'QuestExport')))
import gen_contenedor2 as G
import quest_export as Q

argv = sys.argv[sys.argv.index('--') + 1:]
WHICH = argv[0] if argv else 'ambos'
DST = os.path.normpath(os.path.join(HERE, '..', '..', 'ParaImportar', 'ContenedorHUD'))
RC = 0.256 / 7.5
FPS = Q.FPS
D_ARM, D_DES, D_PESO = 1.6, 1.2, 0.7
REPORT = {}
MEM, ARO, CANTO, ESP, MARCO = 1, 2, 3, 4, 5


def cl(x):
    return np.clip(x, 0.0, 1.0)


def ease(x):
    x = cl(x); return 1 - (1 - x) ** 3


def backe(x, k=0.7):
    x = cl(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2


# ------------------------------------------------------------------ el cuerpo LISO (sin los surcos: las juntas las dibuja el material)
def body_smooth(kind, pods, ws):
    def f(p):
        d2 = G.outline(p, kind)
        L = G.HUD_D + 1.0 if kind == 'hud' else 1.0
        zf = G.FACE_Z + G.DOME * np.clip(-d2 / 0.8, 0, 1) ** 0.5
        zb = G.SLAB_B + G.SLAB_TILT * p[:, 0] / L
        front = G.slab(d2, p[:, 2], zb, zf, G.RE_F)
        back = G.slab(d2 + G.BACK_INSET, p[:, 2], G.BACK_B, G.BACK_TOP, G.BACK_RE)
        for cx in pods:
            back = G.smin(back, G.sd_disc(p, (cx, 0, (G.POD_Z0 + G.POD_Z1) / 2), G.POD_R, G.POD_E, (G.POD_Z1 - G.POD_Z0) / 2), G.K_POD)
        body = np.minimum(front, back)
        for cx, w in zip(pods, ws):
            body = G.cut_cradle(body, p, cx, w)
        if kind == 'hud':
            body = G.smax(body, -G.window2d(p), 0.035)
        return body
    return f


def project(f, V, it=4, e=1e-4):
    V = V.copy()
    for _ in range(it):
        d = f(V); g = G.grad(f, V, e)
        V = V - (d / np.maximum((g * g).sum(1), 1e-9))[:, None] * g
    return V


def project_safe(f, V, it=4, cap=0.02):
    V = V.copy()
    for _ in range(it):
        d = f(V); g = G.grad(f, V, 1e-4); gn = np.maximum(np.linalg.norm(g, axis=1), 0.3)
        V = V - (np.clip(d / gn, -cap, cap) / gn)[:, None] * g
    return V


def proj_xy(f, P, it=6, cap=0.02):
    P = P.copy()
    for _ in range(it):
        d = f(P); g = G.grad(f, P, 1e-4); g[:, 2] = 0; gn = np.maximum(np.linalg.norm(g, axis=1), 0.3)
        P = P - (np.clip(d / gn, -cap, cap) / gn)[:, None] * g
    return P


def proj_z(f, P, it=8, cap=0.02):
    P = P.copy()
    for _ in range(it):
        d = f(P); e = np.array([0, 0, 1e-4]); gz = (f(P + e) - f(P - e)) / 2e-4
        gz = np.where(np.abs(gz) < 0.2, np.where(gz < 0, -0.2, 0.2), gz)
        P[:, 2] -= np.clip(d / gz, -cap, cap)
    return P


def march_profiles(f, cx, ths, L=2.2, ds=0.002):
    """Corte de la superficie en el semiplano vertical de cada ángulo (desde el eje del contenedor): de r = 0 (arriba)
    hacia afuera, por el borde y hacia abajo. Devuelve (r, z, s) de forma (n_th, n_pasos)."""
    c, sn = np.cos(ths), np.sin(ths)
    def F2(r, z):
        return f(np.column_stack([cx + r * c, r * sn, z]))
    def G2(r, z, e=1e-4):
        return (F2(r + e, z) - F2(r - e, z)) / (2 * e), (F2(r, z + e) - F2(r, z - e)) / (2 * e)
    r = np.full(len(ths), 1e-4); z = np.full(len(ths), 0.3)
    for _ in range(60):                                       # arranque: la superficie sobre el eje
        d = F2(r, z); _, gz = G2(r, z); gz = np.where(np.abs(gz) < 0.2, 0.2, gz); z = z - np.clip(d / gz, -0.05, 0.05)
    n = int(L / ds); R = np.zeros((len(ths), n)); Z = np.zeros_like(R)
    for k in range(n):
        R[:, k] = r; Z[:, k] = z
        gr, gz = G2(r, z); gn = np.maximum(np.hypot(gr, gz), 1e-6)
        r = r + ds * gz / gn; z = z - ds * gr / gn             # tangente: la superficie a la derecha, sentido horario
        for _ in range(2):
            d = F2(r, z); gr, gz = G2(r, z); gn2 = np.maximum(gr * gr + gz * gz, 0.09)
            st = np.clip(d / np.sqrt(gn2), -0.01, 0.01) / np.sqrt(gn2); r = r - st * gr; z = z - st * gz
        r = np.maximum(r, 0.0)
    Sx = np.concatenate([np.zeros((len(ths), 1)), np.cumsum(np.hypot(np.diff(R, axis=1), np.diff(Z, axis=1)), axis=1)], axis=1)
    return R, Z, Sx


def peso_map(f0, f1, cx, V, sel, nth=360):
    """El peso SIN pliegues: cada vértice se desliza por SU corte radial. Membrana: proporcional (del eje a la junta
    MEM_J). Después de la junta: el corrimiento pasa suave al de la zona donde las dos formas ya coinciden."""
    ths = np.linspace(-np.pi, np.pi, nth, endpoint=False)
    R0, Z0, S0 = march_profiles(f0, cx, ths); R1, Z1, S1 = march_profiles(f1, cx, ths)
    W = V.copy()
    idx = np.nonzero(sel)[0]
    if not len(idx):
        return W
    dx = V[idx, 0] - cx; dy = V[idx, 1]; th = np.arctan2(dy, dx); rv = np.hypot(dx, dy); zv = V[idx, 2]
    u = (th + np.pi) / (2 * np.pi) * nth; i0 = np.floor(u).astype(int) % nth; a = u - np.floor(u)
    out_r = np.zeros(len(idx)); out_z = np.zeros(len(idx)); wsum = np.zeros(len(idx)); moved = np.zeros(len(idx), bool)
    # por ángulo: anclas y punto de unión
    def anchor(Rk, Sk):
        j = int(np.argmax(Rk >= G.MEM_J)); return Sk[j]
    def merge(Rk0, Zk0, Sk0, Rk1, Zk1, Sk1, a0):
        # primer punto (después de la junta) desde el cual la curva 0 ya está sobre la 1 hasta el final
        P1 = np.column_stack([Rk1, Zk1]); P0 = np.column_stack([Rk0, Zk0])
        Q0 = P0[::4]
        dmin = np.sqrt(((Q0[:, None, :] - P1[None, :, :]) ** 2).sum(-1).min(1))
        far = np.nonzero(dmin > 1.5e-3)[0]
        j = min((int(far[-1]) + 1) * 4 if len(far) else 0, len(Sk0) - 1)
        j = max(j, int(np.searchsorted(Sk0, a0)) + 1)
        x_, z_ = P0[j]; j1 = int(np.argmin(np.hypot(P1[:, 0] - x_, P1[:, 1] - z_)))
        return Sk0[j], Sk1[j1]
    A = []
    for k in range(nth):
        a0 = anchor(R0[k], S0[k]); a1 = anchor(R1[k], S1[k]); m0, m1 = merge(R0[k], Z0[k], S0[k], R1[k], Z1[k], S1[k], a0)
        A.append((a0, a1, m0, m1))
    for side, wk in ((0, 1 - a), (1, a)):
        ks = (i0 + side) % nth
        for k in np.unique(ks):
            q = np.nonzero(ks == k)[0]
            P0 = np.column_stack([R0[k], Z0[k]])
            dd = (rv[q, None] - P0[None, :, 0]) ** 2 + (zv[q, None] - P0[None, :, 1]) ** 2
            jn = dd.argmin(1); dist = np.sqrt(dd[np.arange(len(q)), jn]); s0 = S0[k][jn]
            a0, a1, m0, m1 = A[k]
            ok = (dist < 0.03) & (s0 < m0)
            s1 = np.where(s0 <= a0, s0 * a1 / max(a0, 1e-6), s0 + (a1 - a0) + ((m1 - m0) - (a1 - a0)) * _sstep(np.clip((s0 - a0) / max(m0 - a0, 1e-6), 0, 1)))
            r1 = np.interp(s1, S1[k], R1[k]); z1 = np.interp(s1, S1[k], Z1[k])
            w_ = wk[q] * ok
            out_r[q] += w_ * r1; out_z[q] += w_ * z1; wsum[q] += w_; moved[q] |= ok
    good = wsum > 1e-6
    rr = out_r[good] / wsum[good]; zz = out_z[good] / wsum[good]; tt = th[good]; ii = idx[good]
    W[ii, 0] = cx + rr * np.cos(tt); W[ii, 1] = rr * np.sin(tt); W[ii, 2] = zz
    W[ii] = project_safe(f1, W[ii], it=3, cap=0.01)
    return W


def _sstep(x):
    return x * x * (3 - 2 * x)


def bvh_of(V, F):
    return BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in f) for f in F])


def trace_mesh(bvh, xy, sink=0.004):
    """Baja por −z sobre la MALLA real: punto (apenas hundido) y normal."""
    P = np.zeros((len(xy), 3)); N = np.zeros((len(xy), 3)); N[:, 2] = 1
    for i, (x, y) in enumerate(xy):
        hit = bvh.ray_cast(Vector((x, y, 0.8)), Vector((0, 0, -1)), 3.0)
        if hit[0] is not None:
            n = hit[1] if hit[1].z > 0 else -hit[1]
            P[i] = tuple(hit[0] - n * sink); N[i] = tuple(n)
        else:
            P[i] = (x, y, -0.2)
    return P, N


# ------------------------------------------------------------------ regiones (piezas) sobre la superficie
def regions(kind, V, pods):
    L = G.HUD_D + 1.0 if kind == 'hud' else 1.0
    J = G.joint_z(V, kind); zb = G.SLAB_B + G.SLAB_TILT * V[:, 0] / L
    rp = np.min([np.hypot(V[:, 0] - cx, V[:, 1]) for cx in pods], axis=0)
    R = np.zeros(len(V), np.int32)
    mem = (rp < G.MEM_J) & (V[:, 2] > zb + 0.02)
    R[V[:, 2] < zb] = ESP
    R[(V[:, 2] >= zb) & (V[:, 2] < J)] = CANTO
    R[V[:, 2] >= J] = MARCO if kind == 'hud' else ARO
    R[mem] = MEM
    return R


def outline_proj(kind, V, z):
    qx = np.clip(V[:, 0], -G.HUD_D, G.HUD_D) if kind == 'hud' else np.zeros(len(V))
    dx = V[:, 0] - qx; dy = V[:, 1]; d = np.maximum(np.hypot(dx, dy), 1e-9)
    return np.column_stack([qx + dx / d, dy / d, np.full(len(V), z) if np.isscalar(z) else z])


def radial_front(W, sel, cx, rg, prof):
    """Los vértices de 'sel' más allá de rg (desde cx) se pliegan sobre el círculo rg, a la altura de la superficie ahí."""
    dx = W[:, 0] - cx; r = np.hypot(dx, W[:, 1]); o = sel & (r > rg)
    if o.any():
        s = rg / np.maximum(r[o], 1e-9)
        W[o, 0] = cx + dx[o] * s; W[o, 1] = W[o, 1] * s
        W[o, 2] = np.interp(rg, prof[0], prof[1])
    return W


# ------------------------------------------------------------------ la aparición, POR PARCHE
NOMBRE = {MEM: 'Membrana', ARO: 'Aro', CANTO: 'Canto', ESP: 'Espalda', MARCO: 'Marco'}


def pose_patch(kind, rg, V, t, prof):
    """Forma del parche 'rg' en el tiempo t. Lo que todavía no nació se pliega sobre SU frente (caras de área 0)."""
    W = V.copy()
    L = G.HUD_D + 1.0 if kind == 'hud' else 1.0
    J = G.joint_z(W, kind); zb = G.SLAB_B + G.SLAB_TILT * W[:, 0] / L
    allv = np.ones(len(W), bool)
    if rg == MEM:                                            # gota → disco
        if kind == 'disc':
            W = radial_front(W, allv, 0.0, G.MEM_J * float(ease(t / 0.32)), prof)
        else:
            rm = G.MEM_J * float(ease((t - 0.42) / 0.33))
            for cx in (-G.HUD_D, G.HUD_D):
                W = radial_front(W, np.sign(W[:, 0]) == np.sign(cx), cx, rm, prof)
    elif rg == ARO:                                          # hilo en el borde de la membrana → hacia afuera, y se levanta
        rf = G.MEM_J + (1.30 - G.MEM_J) * float(ease((t - 0.26) / 0.40))
        r = np.hypot(W[:, 0], W[:, 1]); o = r > rf
        if o.any():
            sc_ = rf / np.maximum(r[o], 1e-9); W[o, 0] *= sc_; W[o, 1] *= sc_
            W[o, 2] = np.maximum(J[o], float(np.interp(rf, prof[0], prof[1])))
        rise = float(backe((t - 0.28) / 0.40))
        W[:, 2] = J + (W[:, 2] - J) * rise
    elif rg == MARCO:                                        # desde la ventana hacia el contorno, y se levanta
        g = 3.2 * float(ease((t - 0.18) / 0.45))
        o = G.window2d(W) > g
        if o.any():
            P = W[o].copy(); ex = np.array([1e-4, 0, 0]); ey = np.array([0, 1e-4, 0])
            for _ in range(12):
                d_ = G.window2d(P) - g
                gx = (G.window2d(P + ex) - G.window2d(P - ex)) / 2e-4; gy = (G.window2d(P + ey) - G.window2d(P - ey)) / 2e-4
                gg = np.maximum(gx * gx + gy * gy, 1e-6); P[:, 0] -= d_ * gx / gg; P[:, 1] -= d_ * gy / gg
            W[o, 0] = P[:, 0]; W[o, 1] = P[:, 1]
            Jm = G.joint_z(W, kind); d2_ = G.outline(W[o], kind)
            zf_ = G.FACE_Z + G.DOME * np.clip(-d2_ / 0.8, 0, 1) ** 0.5
            W[o, 2] = np.maximum(Jm[o], zf_)
        rise = float(backe((t - 0.20) / 0.42)); Jm = G.joint_z(W, kind)
        W[:, 2] = Jm + (W[:, 2] - Jm) * rise                # (TODOS: las caras del borde de la ventana cruzan la junta)
    elif rg == CANTO:                                        # baja desde la junta
        s_c = float(ease((t - 0.50) / 0.35))
        W[:, 2] = np.maximum(W[:, 2], J - (J - zb + 0.02) * s_c)
    elif rg == ESP:                                          # crece hacia atrás desde su plano
        s_d = float(ease((t - 0.60) / 0.40))
        W[:, 2] = np.maximum(W[:, 2], zb - 0.70 * s_d)
    return W


def lamina_pose(V, t):
    b = (G.WIN_HY + 0.05) * float(ease(t / 0.28)); a = 2.2 * float(ease((t - 0.12) / 0.33))
    W = V.copy(); qx = np.clip(W[:, 0], -a, a); dx = W[:, 0] - qx; dy = W[:, 1]; d = np.hypot(dx, dy)
    o = d > b; s = np.where(d[o] > 1e-9, b / np.maximum(d[o], 1e-9), 0)
    W[o, 0] = qx[o] + dx[o] * s; W[o, 1] = dy[o] * s
    return W


def drop_t0(kind, k):
    return (0.80 + 0.11 * k) if kind == 'disc' else (0.90 + 0.085 * k)


# ------------------------------------------------------------------ armar un asset
def build(kind):
    T0 = time.time()
    X = 'Contenedor' if kind == 'disc' else 'HUD2'
    rep = REPORT.setdefault(X, {})
    pods = [0.0] if kind == 'disc' else [-G.HUD_D, G.HUD_D]
    f0 = body_smooth(kind, pods, [0.0] * len(pods))
    xs = (1.08,) if kind == 'disc' else (G.HUD_D + 1.08,)
    lo, hi = (-xs[0], -1.08, -0.86), (xs[0], 1.08, 0.24)
    # malla UNIFORME (surface nets a un paso medio + proyección exacta) y un diezmado SUAVE: con el diezmado fuerte
    # (180k → 9k) quedaban triángulos deformes → rayas y bordes ondulados
    Vh, Qh = G.surface_nets(f0, lo, hi, 0.026 if kind == 'disc' else 0.032)
    Vh = project(f0, Vh)
    tmp = G.mesh_from('__alto', Vh, Qh, [])
    target = 14000 if kind == 'disc' else 24000
    low, n0, n1 = Q.decimate_copy(tmp, f'SK_{X}_SC', target)
    bpy.data.objects.remove(tmp, do_unlink=True); bpy.context.view_layer.update()
    # la malla baja vuelve EXACTA a la superficie (la diezmada queda un poco adentro: por eso flotaban las gotas)
    Vb = project(f0, Q.get_co(low.data)); Q.set_co(low.data, Vb)
    bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(low.data); bm.free()
    for p in low.data.polygons:
        p.use_smooth = True
    F = np.array([list(p.vertices) for p in low.data.polygons], dtype=object)
    rep['tris_cuerpo'] = [n0, Q.tri_count(low.data)]
    Rg = regions(kind, Vb, pods)
    rep['regiones'] = {int(k): int((Rg == k).sum()) for k in np.unique(Rg)}
    cent0 = np.array([Vb[list(p_.vertices)].mean(0) for p_ in low.data.polygons])
    RF0 = regions(kind, cent0, pods)
    vr = [set() for _ in range(len(Vb))]
    for fi, p_ in enumerate(low.data.polygons):
        for v_ in p_.vertices:
            vr[v_].add(int(RF0[fi]))
    S_j = np.array([bool(s_ & {ARO, MARCO}) and CANTO in s_ for s_ in vr])
    S_b = np.array([CANTO in s_ and ESP in s_ for s_ in vr])
    S_m = np.array([MEM in s_ and len(s_) > 1 for s_ in vr])
    Lk = G.HUD_D + 1.0 if kind == 'hud' else 1.0
    V2 = Vb.copy()
    if S_j.any():                                            # junta: al plano exacto de la junta
        P = V2[S_j]; P[:, 2] = G.joint_z(P, kind); V2[S_j] = proj_xy(f0, P)
    if S_b.any():                                            # fondo del canto: al plano exacto
        P = V2[S_b]; P[:, 2] = G.SLAB_B + G.SLAB_TILT * P[:, 0] / Lk; V2[S_b] = proj_xy(f0, P)
    if S_m.any():                                            # borde de la membrana: al círculo exacto
        P = V2[S_m]; dd = np.array([np.hypot(P[:, 0] - cx, P[:, 1]) for cx in pods]); cxs = np.array(pods)[dd.argmin(0)]
        sc_ = G.MEM_J / np.maximum(dd.min(0), 1e-9); P[:, 0] = cxs + (P[:, 0] - cxs) * sc_; P[:, 1] *= sc_
        V2[S_m] = proj_z(f0, P)
    # ¿alguna cara se dio vuelta?
    fn0 = np.array([np.cross(Vb[f_[1]] - Vb[f_[0]], Vb[f_[2]] - Vb[f_[0]]) for f_ in F])
    fn1 = np.array([np.cross(V2[f_[1]] - V2[f_[0]], V2[f_[2]] - V2[f_[0]]) for f_ in F])
    rep['costuras'] = dict(junta=int(S_j.sum()), fondo=int(S_b.sum()), membrana=int(S_m.sum()), vueltas=int(((fn0 * fn1).sum(1) <= 0).sum()))
    Vb = V2; Q.set_co(low.data, Vb)
    # canales UV: UV0 plano (por si se texturiza) · UV1 (jz, bz) · UV2 (mj, wj) · UV3 (m, cara)  — lineales: líneas nítidas
    jz, bz, m, mj, wj, face = G.band_attrs(Vb, kind, pods, [0.0] * len(pods))
    me = low.data
    li = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', li)
    W_ = (G.HUD_D + 1.0) * 2 if kind == 'hud' else 2.0
    chans = {'UV0': (Vb[:, 0] / W_ + 0.5, Vb[:, 1] / W_ + 0.5), 'UV1': (jz, bz), 'UV2': (mj, np.minimum(wj, 9.0)), 'UV3': (m, face)}
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    for nm, (a_, b_) in chans.items():
        uv = me.uv_layers.new(name=nm)
        uv.data.foreach_set('uv', np.column_stack([a_[li], b_[li]]).astype(np.float32).ravel())
    low.data.materials.clear(); low.data.materials.append(bpy.data.materials.new(f'M_{X}_SC'))
    Q.set_point_attr(low, 'OID', np.arange(len(me.vertices)).astype(float))
    vn = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('normal', vn); vn = vn.reshape(-1, 3)
    cent = np.array([Vb[list(p_.vertices)].mean(0) for p_ in me.polygons])
    RF = RF0
    # perfil de la cara (radial desde el centro del contenedor) para los pliegues
    pr = np.linspace(0, 1.4, 400)
    pc = pods[-1]
    pz = G.trace_front(f0, np.column_stack([pc + pr, np.zeros_like(pr)]))[0][:, 2]
    prof = (pr, pz)
    # peso: proyección EXACTA sobre la forma con peso (por contenedor)
    peso_V = {}
    peso_f = []
    for i, cx in enumerate(pods):
        ws = [0.0] * len(pods); ws[i] = 1.0
        peso_f.append((cx, body_smooth(kind, pods, ws)))

    def peso_of(i, V):
        # en 12 pasos: cada vértice sigue a SU superficie mientras cede (de un salto, los del borde caían a la cara o
        # al canto según un pelo de diferencia → borde arrugado). Función de la posición: las costuras quedan iguales.
        cx_ = pods[i]; ws_ = [0.0] * len(pods); ws_[i] = 1.0
        dd_ = np.array([np.hypot(V[:, 0] - c_, V[:, 1]) for c_ in pods])
        sel = (dd_.argmin(0) == i) & (dd_.min(0) < 1.6)
        return peso_map(f0, body_smooth(kind, pods, ws_), cx_, V, sel)
    for i in range(len(pods)):
        peso_V[i] = peso_of(i, Vb)
    # lámina (HUD)
    lam = None
    if kind == 'hud':
        fg = lambda q: np.maximum(G.window2d(q) + 0.012, np.abs(q[:, 2] - G.GLASS_Z) - 0.006)
        Vg, Qg = G.surface_nets(fg, (-2.4, -0.9, G.GLASS_Z - 0.04), (2.4, 0.9, G.GLASS_Z + 0.04), 0.02)
        lh = G.mesh_from('__lam', Vg, Qg, [])
        lam, _, _ = Q.decimate_copy(lh, f'SK_{X}_Lamina', 900)
        bpy.data.objects.remove(lh, do_unlink=True); bpy.context.view_layer.update()
        lam.data.materials.clear(); lam.data.materials.append(bpy.data.materials.new(f'M_{X}Lamina_SC'))
        Q.unwrap(lam)
    # gotas: trazadas sobre la MALLA (normal y con peso), un poco hundidas
    cx_d = pods[-1]
    G.NCU, G.NRA = 48, 6
    bvh0 = bvh_of(Vb, F)
    orig_trace = G.trace_front

    def drops_on(bvh, grow=None):
        G.trace_front = lambda f, xy, z0=0.6, it=120: trace_mesh(bvh, xy)
        try:
            out = []
            for k in range(5):
                g_, h_ = (1.0, 1.0) if grow is None else grow(k)
                out.append(G.drop_verts(k, f0, cx=cx_d, grow=max(g_, 1e-3), hgrow=max(h_, 0.02)))
            return out
        finally:
            G.trace_front = orig_trace
    D0 = drops_on(bvh0)
    dV = [d[0] for d in D0]; dF = []; dUV = []; n_acc = 0
    for k, (Vd, Fd, tt) in enumerate(D0):
        dF.append(Fd + n_acc); n_acc += len(Vd)
        fr = np.repeat(np.linspace(0.0, 1.0, G.NRA)[:, None], G.NCU, 1).ravel()
        dUV.append(np.column_stack([k + np.clip(tt, 0, 0.9999), fr]))
    DV0 = np.concatenate(dV)
    drops = G.mesh_from(f'SK_{X}_Gotas', DV0, np.concatenate(dF), [bpy.data.materials.new(f'M_{X}Carga_SC')])
    uv = drops.data.uv_layers.new(name='UV0')
    li2 = np.zeros(len(drops.data.loops), np.int32); drops.data.loops.foreach_get('vertex_index', li2)
    uv.data.foreach_set('uv', np.concatenate(dUV)[li2].astype(np.float32).ravel())
    # partir en parches
    parts = []
    for rg in [r_ for r_ in (MEM, ARO, MARCO, CANTO, ESP) if (RF == r_).any()]:
        ob = bpy.data.objects.new(f'SK_{X}_{NOMBRE[rg]}', me.copy()); Q.link(ob)
        bm = bmesh.new(); bm.from_mesh(ob.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(RF != rg)[0]], context='FACES')
        if rg == MARCO:
            # el diezmado deja triángulos grandes en lo plano: al plegarlos sobre la curva de la ventana forman cuerdas
            for _ in range(3):
                long_e = [e for e in bm.edges if e.calc_length() > 0.07 and not e.is_boundary]
                if not long_e:
                    break
                bmesh.ops.subdivide_edges(bm, edges=long_e, cuts=1, use_grid_fill=False)
                bmesh.ops.triangulate(bm, faces=[f_ for f_ in bm.faces if len(f_.verts) > 4])
        bm.to_mesh(ob.data); bm.free()
        Vp = Q.get_co(ob.data)
        if rg == MARCO:                                      # solo los vértices nuevos de la subdivisión
            Vp = project_safe(f0, Vp, it=3, cap=0.01)
        Q.set_co(ob.data, Vp)
        # normales = gradiente de la superficie exacta: iguales en las dos caras de cada costura (sin marca en reposo)
        gN = G.grad(f0, Vp, 1e-4); gN /= np.maximum(np.linalg.norm(gN, axis=1, keepdims=True), 1e-9)
        ob.data.normals_split_custom_set_from_vertices([tuple(v) for v in gN])
        # los canales UV de los vértices nuevos se recalculan desde la posición
        jz_, bz_, m_, mj_, wj_, fc_ = G.band_attrs(Vp, kind, pods, [0.0] * len(pods))
        liP = np.zeros(len(ob.data.loops), np.int32); ob.data.loops.foreach_get('vertex_index', liP)
        for nmc, (a_, b_) in {'UV0': (Vp[:, 0] / W_ + 0.5, Vp[:, 1] / W_ + 0.5), 'UV1': (jz_, bz_), 'UV2': (mj_, np.minimum(wj_, 9.0)), 'UV3': (m_, fc_)}.items():
            ob.data.uv_layers[nmc].data.foreach_set('uv', np.column_stack([a_[liP], b_[liP]]).astype(np.float32).ravel())
        parts.append((ob, rg, Vp))
    rep['parches'] = {NOMBRE[rg]: Q.tri_count(ob.data) for ob, rg, _ in parts}
    bpy.data.objects.remove(low, do_unlink=True); bpy.context.view_layer.update()
    # todo a metros
    objs = [ob for ob, _, _ in parts] + [drops] + ([lam] if lam else [])
    base = {ob.name: Vp_ for ob, rg, Vp_ in parts}; base[drops.name] = DV0
    if lam:
        base[lam.name] = Q.get_co(lam.data)
    for ob in objs:
        Q.set_co(ob.data, base[ob.name] * RC)
    # esqueleto (un hueso) + morphs
    # huesos INTERRUPTOR: canto y espalda en escala 0 (invisibles) hasta el cuadro en que empiezan a crecer; ahí ya los
    # tapan la cara / el marco. (Plegarlos sobre una curva dejaba caras grandes y visibles.)
    SW = {'canto': (CANTO, 0.50), 'espalda': (ESP, 0.60)}
    if kind == 'hud':
        SW['marco'] = (MARCO, 0.18)
    bones = [dict(name='root', matrix=Matrix.Identity(4), length=0.02)]
    bones += [dict(name=bn, matrix=Matrix.Identity(4), length=0.01, parent='root') for bn in SW]
    rig = Q.build_rig(f'SK_{X}_SC_Rig', bones)
    rg_of = {ob.name: rg for ob, rg, _ in parts}
    for ob in objs:
        bn_ = next((bn for bn, (r_, _) in SW.items() if rg_of.get(ob.name) == r_), 'root')
        Q.skin(ob, rig, {bn_: np.ones(len(ob.data.vertices))})
        ob.shape_key_add(name='Basis', from_mix=False)

    def add_key(name, per):
        for ob in objs:
            sk = ob.shape_key_add(name=name, from_mix=False)
            sk.data.foreach_set('co', (per.get(ob.name, base[ob.name]) * RC).astype(np.float32).ravel())
            sk.slider_min, sk.slider_max = 0.0, 1.5
            drv = sk.driver_add('value').driver; drv.type = 'AVERAGE'
            var = drv.variables.new(); var.name = 'w'; var.type = 'SINGLE_PROP'
            var.targets[0].id_type = 'OBJECT'; var.targets[0].id = rig; var.targets[0].data_path = f'["{name}"]'
        rig[name] = 0.0
    timeline = {}
    # cuerpo: UNA serie de cuadros clave para toda la aparición (las piezas están encadenadas)
    t_body = list(np.linspace(0.0, 1.0, 21))[:-1]
    timeline['cuerpo'] = (t_body, 1.0)
    for i, tk in enumerate(t_body):
        per = {ob.name: pose_patch(kind, rg, base[ob.name], tk, prof) for ob, rg, _ in parts}
        if lam:
            per[lam.name] = lamina_pose(base[lam.name], tk)
        add_key(f'cuerpo_{i}', per)
    # gotas: forma exacta con 'grow', sobre la malla
    for k in range(5):
        t0 = drop_t0(kind, k)
        times = list(np.linspace(t0, t0 + 0.36, 6))[:-1]
        timeline[f'gota{k}'] = (times, t0 + 0.36)
        n0k = sum(len(dV[j]) for j in range(k))
        for i, tk in enumerate(times):
            gg = float(ease((tk - t0) / 0.32)); hg = float(ease((tk - t0 - 0.06) / 0.30))
            Dk = drops_on(bvh0, lambda kk, gg=gg, hg=hg: (gg, hg) if kk == k else (1.0, 1.0))[k][0]
            W = DV0.copy(); W[n0k:n0k + len(Dk)] = Dk if gg > 1e-3 else Dk.mean(0)
            add_key(f'gota{k}_{i}', {drops.name: W})
    # el peso: cuerpo proyectado + gotas trazadas sobre el cuerpo con peso
    names = ['peso'] if kind == 'disc' else ['peso_izq', 'peso_der']
    for i, nm in enumerate(names):
        per = {ob.name: peso_of(i, Vp_) for ob, rg, Vp_ in parts}
        if i == len(pods) - 1:
            per[drops.name] = np.concatenate([d[0] for d in drops_on(bvh_of(peso_V[i], F))])
        add_key(nm, per)
    for ob in objs:
        ob.data.shape_keys.use_relative = True

    def props_at(t, peso=0.0):
        out = {}
        for nm, (times, tend) in timeline.items():
            ws = np.zeros(len(times))
            if t <= times[0]:
                ws[0] = 1.0
            elif t < tend:
                tt_ = list(times) + [tend]
                j = max(q for q in range(len(times)) if tt_[q] <= t)
                a_ = (t - tt_[j]) / (tt_[j + 1] - tt_[j]); ws[j] = 1 - a_
                if j + 1 < len(times):
                    ws[j + 1] = a_
            for q, wv in enumerate(ws):
                out[f'{nm}_{q}'] = float(wv)
        for nm in names:
            out[nm] = float(peso)
        return out
    bpy.context.scene.render.fps = FPS
    def pose(t):
        out = {'root': Matrix.Identity(4)}
        for bn, (_, t0) in SW.items():
            sc_ = 1.0 if t >= t0 - 1e-6 else 1e-4
            out[bn] = Matrix.Diagonal((sc_, sc_, sc_, 1.0))
        return out
    ident = lambda f: pose(99.0)
    order = [['root'], list(SW.keys())]
    nA, nD, nP = int(D_ARM * FPS), int(D_DES * FPS), int(D_PESO * FPS)
    Q.key_action(rig, f'A_{X}_Armado_SC', nA, lambda f: pose(f / FPS), order, lambda f: props_at(f / FPS))
    Q.key_action(rig, f'A_{X}_Desarmado_SC', nD, lambda f: pose(D_ARM * (1 - f / nD)), order, lambda f: props_at(D_ARM * (1 - f / nD)))

    def peso_curve(u):
        return float(ease(u / 0.55)) if u < 0.55 else 1.0 + 0.06 * math.sin(math.pi * min(1.0, (u - 0.55) / 0.45))
    Q.key_action(rig, f'A_{X}_Peso_SC', nP, ident, order, lambda f: props_at(99.0, peso_curve(f / nP)))
    for k_ in list(rig.keys()):
        if isinstance(rig[k_], float):
            rig[k_] = 0.0
    rep['morphs'] = len(objs[0].data.shape_keys.key_blocks) - 1
    rep['tris_total'] = sum(Q.tri_count(o.data) for o in objs)
    co = np.concatenate([Q.get_co(ob.data) for ob, _, _ in parts])
    rep['tamano_cm'] = [round(float(co[:, j].max() - co[:, j].min()) * 100, 2) for j in range(3)]
    # FBX
    for o in list(bpy.context.scene.objects):
        o.hide_set(o not in objs + [rig])
    Q.export_fbx(os.path.join(DST, f'SK_{X}_SC.fbx'), [rig] + objs, anim=True)
    statics = []
    for ob in objs:
        so = bpy.data.objects.new(ob.name.replace('SK_', 'SM_') + '_Est', ob.data.copy()); Q.link(so)
        so.shape_key_clear(); statics.append(so)
    Q.export_fbx(os.path.join(DST, f'SM_{X}_Piezas_SC.fbx'), statics, anim=False)
    rep['s'] = round(time.time() - T0, 1)
    return objs + [rig] + statics


try:
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    os.makedirs(DST, exist_ok=True)
    made = []
    for kind in (('disc', 'hud') if WHICH == 'ambos' else (('disc',) if WHICH == 'contenedor' else ('hud',))):
        made += build(kind)
        for o in made:
            o.hide_set(True)
    for o in bpy.data.objects:
        o.hide_set(False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(DST, 'ContenedorHUD_Quest.blend'))
    json.dump(REPORT, open(os.path.join(DST, 'piezas.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    REPORT['ok'] = True
except BaseException:
    REPORT['error'] = traceback.format_exc()
print('CE2_REPORT ' + json.dumps(REPORT)[:3000])
