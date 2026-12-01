"""nr_mesh.py - las piezas de malla de la neurona, el banco de pruebas (rasterizador + raymarch de referencia) y el sombreado.

Piezas (lo que seria UN static mesh en Unreal, con el indice de pieza en UV1 y el origen/direccion en UV2/UV3 o en
el color de vertice):
  'ico'  icoesfera unitaria: origen = centro de la primitiva, direccion = la del vertice     (cuerpo, bulbos)
  'tube' tubo de M x K: origen = punto del esqueleto, direccion = perpendicular al esqueleto  (brazos, ramitas)
Los extremos de los tubos quedan DENTRO del cuerpo y del bulbo: su celda es de otro grupo, se colapsan al esqueleto
y no se ven (la misma regla de celda del metaball de Breath).
"""
import math
import numpy as np
from numba import njit, prange
from nr_field import build, field, prim_bounds


_ICO = {}


def icosphere(level):
    if level in _ICO:
        return _ICO[level]
    t = (1.0 + 5 ** 0.5) / 2.0
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7),
         (9, 8, 1)]
    verts = [np.array(p, float) / np.linalg.norm(p) for p in v]
    for _ in range(level):
        cache = {}; nf = []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                m = verts[a] + verts[b]; verts.append(m / np.linalg.norm(m)); cache[key] = len(verts) - 1
            return cache[key]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    _ICO[level] = (np.array(verts), np.array(f, np.int64))
    return _ICO[level]


def tube(spine, M, K, ref=None):
    """origenes y direcciones de un tubo M x K a lo largo de la polilinea (transporte paralelo, sin giro)."""
    sp = np.array(spine, float)
    seg = np.linalg.norm(np.diff(sp, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    ts = np.linspace(0, cum[-1], K)
    O = np.array([np.array([np.interp(t, cum, sp[:, c]) for c in range(3)]) for t in ts])
    # tangente suave: diferencias centrales sobre una version suavizada (en la junta del codo, la media)
    Tn = np.gradient(O, axis=0); Tn /= np.linalg.norm(Tn, axis=1, keepdims=True)
    # marco del anillo: contra una referencia PROPIA del brazo que gira con el (continua en el tiempo). Contra un eje fijo
    # del mundo, el marco salta 90-180 grados cuando el brazo cruza ese eje: el anillo gira de golpe y la luz parpadea.
    a = np.asarray(ref, float) if ref is not None else (np.array([0, 0, 1.0]) if abs(Tn[0, 2]) < 0.9 else np.array([0, 1.0, 0]))
    n0 = np.cross(Tn[0], a); n0 /= np.linalg.norm(n0)
    origins = []; dirs = []
    n = n0
    for i in range(K):
        n = n - Tn[i] * np.dot(n, Tn[i]); n /= np.linalg.norm(n)
        b = np.cross(Tn[i], n)
        for j in range(M):
            th = 2 * math.pi * j / M
            origins.append(O[i]); dirs.append(math.cos(th) * n + math.sin(th) * b)
    F = []
    for i in range(K - 1):
        for j in range(M):
            a0 = i * M + j; a1 = i * M + (j + 1) % M; b0 = a0 + M; b1 = a1 + M
            F += [(a0, b0, a1), (a1, b0, b1)]
    return np.array(origins), np.array(dirs), np.array(F, np.int64)


def trim_spine(Q, G, spine, g, ns=240, over=0.04, sbias=0.0):
    """El tramo del esqueleto que es de su grupo (fuera del cuerpo, antes del bulbo), +over de solape a cada lado.
    En Unreal: el BP lo calcula por cuadro (5-9 brazos x ~20 muestras) y pasa t0/t1 al material."""
    from nr_field import group_gap
    sp = np.array(spine, float)
    seg = np.linalg.norm(np.diff(sp, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    if cum[-1] < 1e-6:
        return sp
    flat = np.arange(len(Q), dtype=np.int64)
    ts = np.linspace(0, cum[-1], ns)
    pts = np.array([[np.interp(t, cum, sp[:, c]) for c in range(3)] for t in ts])
    own = np.array([group_gap(Q, G, flat, 0, len(Q), g, *p, sbias, Q) <= 0.0 for p in pts])
    if not own.any():
        return sp
    i0 = int(np.argmax(own)); i1 = ns - 1 - int(np.argmax(own[::-1]))
    t0 = max(ts[i0] - over * cum[-1], 0.0); t1 = min(ts[i1] + over * cum[-1], cum[-1])
    keep = [np.array([np.interp(t0, cum, sp[:, c]) for c in range(3)])]
    keep += [sp[i] for i in range(len(sp)) if t0 < cum[i] < t1]
    keep += [np.array([np.interp(t1, cum, sp[:, c]) for c in range(3)])]
    return keep


def assemble(Q, G, pieces, local=False, margin=0.15, trim=False):
    """Arma los arreglos de vertices/triangulos y la lista de primitivas que mira cada pieza."""
    pc, pr = prim_bounds(Q)
    kmax = Q[:, 9].max()
    vorig = []; vdir = []; vpiece = []; vgroup = []; F = []; tpiece = []
    flat = []; pstart = []; pcount = []; pmax = []
    nv = 0
    for pi, p in enumerate(pieces):
        if p['kind'] == 'ico':
            d, f = icosphere(p['level'])
            o = np.repeat(np.asarray(p['center'], float)[None], len(d), 0)
            bc = np.asarray(p['center'], float); br = p['radius'] * 1.3
        else:
            sp_ = trim_spine(Q, G, p['spine'], p['group'], sbias=0.6 * float(Q[1:, 9].max())) if trim else p['spine']
            o, d, f = tube(sp_, p['M'], p['K'], p.get('ref'))
            sp = np.array(p['spine']); bc = 0.5 * (sp.min(0) + sp.max(0))
            br = 0.5 * np.linalg.norm(sp.max(0) - sp.min(0)) + p['radius'] * 1.3
        vorig.append(o); vdir.append(d); vpiece += [pi] * len(d); vgroup += [p['group']] * len(d)
        F.append(f + nv); tpiece += [pi] * len(f); nv += len(d)
        if local == 'topo' and 'prims' in p:
            sel = p['prims']
        elif local == 'bounds':
            sel = [j for j in range(len(Q)) if G[j] == p['group'] or
                   np.linalg.norm(pc[j] - bc) <= br + pr[j] + Q[j, 9] + kmax + margin]
        else:
            sel = list(range(len(Q)))
        pstart.append(len(flat)); pcount.append(len(sel)); flat += sel
        pmax.append((p['radius'] * 1.3 if p['kind'] == 'ico' else p['radius'] * 1.3) + kmax)
    return dict(vorig=np.concatenate(vorig), vdir=np.concatenate(vdir), vpiece=np.array(vpiece, np.int64),
                vgroup=np.array(vgroup, np.int64), F=np.concatenate(F), tpiece=np.array(tpiece, np.int64),
                flat=np.array(flat, np.int64), pstart=np.array(pstart, np.int64), pcount=np.array(pcount, np.int64),
                pmax=np.array(pmax, float), bodyg=tuple(sorted({p['group'] for p in pieces if p.get('body')} or {0})))


def own_prims(Q, G, bodyg=(0,)):
    """Primitivas de PROPIEDAD: cada segmento cuenta como un eje fino (su radio menor) y, si nace dentro del cuerpo
    (cuerpo + lobulos = grupo 0), empieza donde sale del cuerpo. Asi el cuerpo (rayos desde el centro) se queda con la
    membrana y el tubo con el eje del brazo: ni bordes dentados ni puntas. La FORMA no cambia: solo quien dibuja cada trozo."""
    Qo = Q.copy()
    som = [j for j in range(len(Q)) if G[j] in bodyg and Q[j, 0] < 0.5]

    def dsoma(p):
        return min(np.linalg.norm(p - Q[j, 1:4]) - Q[j, 7] for j in som)
    for j in range(len(Q)):
        if Q[j, 0] > 0.5:
            r = min(Q[j, 7], Q[j, 8]); Qo[j, 7] = r; Qo[j, 8] = r
            a = Q[j, 1:4]; b = Q[j, 4:7]
            if som and dsoma(a) < 0 < dsoma(b):
                lo, hi = 0.0, 1.0
                for _ in range(30):
                    mid = 0.5 * (lo + hi)
                    if dsoma(a + (b - a) * mid) < 0: lo = mid
                    else: hi = mid
                Qo[j, 1:4] = a + (b - a) * hi
    return Qo


def soma_bias(Q, kf=0.6, rf=0.9):
    """prioridad del cuerpo sobre la membrana: ~ la suavidad brazo-cuerpo + el radio de la base del brazo mas grueso
    (lo que el tubo, con rayos perpendiculares, dibuja mal)."""
    if len(Q) < 2:
        return 0.0
    seg = Q[:, 0] > 0.5
    return kf * float(Q[1:, 9].max()) + rf * float(Q[seg, 7].max() if seg.any() else 0.0)


def project_all(Q, G, A, nTrace=10, nNewton=2, nBis=10, delta=0.015, tol=0.004, sbias=None, prefilter=True,
                start_own=False, cnt_out=None, own_shaft=True, oslack=0.3, thickD=0.0, th_out=None):
    """cnt_out (opcional, lista): recibe [evaluaciones de primitiva, pruebas de descarte]."""
    if sbias is None:
        sbias = 0.0 if own_shaft else soma_bias(Q)
    V = np.zeros_like(A['vorig']); N = np.zeros_like(A['vorig']); cnt = np.zeros(2, np.int64)
    TH = np.zeros(len(V))
    PC, PR = prim_bounds(Q)
    build(Q, G, A['flat'], A['pstart'], A['pcount'], A['vpiece'], A['vgroup'], A['vorig'], A['vdir'],
          nTrace, nNewton, nBis, delta, tol, sbias, V, N, cnt, PC, PR, A['pmax'], prefilter, start_own, own_prims(Q, G, tuple(A.get('bodyg', (0,)))) if own_shaft else Q, oslack, TH, thickD)
    if cnt_out is not None:
        cnt_out[:] = [int(cnt[0]), int(cnt[1])]
    if th_out is not None:
        th_out.append(TH)
    return V, N, int(cnt[0])


# ------------------------------------------------------------------ camara (convencion UE: mira +X, Z arriba)
def make_cam(eye, target, up=(0, 0, 1)):
    eye = np.asarray(eye, float); f = np.asarray(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(up, f); r /= np.linalg.norm(r)
    u = np.cross(f, r); u /= np.linalg.norm(u)
    return np.concatenate([eye, f, r, u])


@njit(cache=True)
def rasterize(V, N, F, tpiece, cam, tanh, W, H, zbuf, nbuf, pbuf, idbuf):
    ex, ey, ez = cam[0], cam[1], cam[2]
    for y in range(H):
        for x in range(W):
            zbuf[y, x] = 1e30; idbuf[y, x] = -1
    sx = np.empty(3); sy = np.empty(3); sz = np.empty(3)
    for ti in range(F.shape[0]):
        ok = True
        for c in range(3):
            vi = F[ti, c]
            qx = V[vi, 0] - ex; qy = V[vi, 1] - ey; qz = V[vi, 2] - ez
            zf = qx * cam[3] + qy * cam[4] + qz * cam[5]
            if zf < 0.1:
                ok = False
            xr = qx * cam[6] + qy * cam[7] + qz * cam[8]
            yu = qx * cam[9] + qy * cam[10] + qz * cam[11]
            sx[c] = (xr / zf / (tanh * W / H) + 1.0) * 0.5 * W - 0.5
            sy[c] = (1.0 - yu / zf / tanh) * 0.5 * H - 0.5
            sz[c] = zf
        if not ok:
            continue
        area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
        if abs(area) < 1e-12:
            continue
        x0 = max(int(math.floor(min(sx[0], min(sx[1], sx[2])))), 0)
        x1 = min(int(math.ceil(max(sx[0], max(sx[1], sx[2])))), W - 1)
        y0 = max(int(math.floor(min(sy[0], min(sy[1], sy[2])))), 0)
        y1 = min(int(math.ceil(max(sy[0], max(sy[1], sy[2])))), H - 1)
        for yy in range(y0, y1 + 1):
            for xx in range(x0, x1 + 1):
                w0 = ((sx[1] - xx) * (sy[2] - yy) - (sx[2] - xx) * (sy[1] - yy)) / area
                w1 = ((sx[2] - xx) * (sy[0] - yy) - (sx[0] - xx) * (sy[2] - yy)) / area
                w2 = 1.0 - w0 - w1
                if w0 < -1e-7 or w1 < -1e-7 or w2 < -1e-7:
                    continue
                z = 1.0 / (w0 / sz[0] + w1 / sz[1] + w2 / sz[2])
                if z >= zbuf[yy, xx]:
                    continue
                a0 = w0 / sz[0] * z; a1 = w1 / sz[1] * z; a2 = w2 / sz[2] * z
                i0 = F[ti, 0]; i1 = F[ti, 1]; i2 = F[ti, 2]
                zbuf[yy, xx] = z; idbuf[yy, xx] = tpiece[ti]
                for c in range(N.shape[1]):
                    nbuf[yy, xx, c] = a0 * N[i0, c] + a1 * N[i1, c] + a2 * N[i2, c]
                for c in range(3):
                    pbuf[yy, xx, c] = a0 * V[i0, c] + a1 * V[i1, c] + a2 * V[i2, c]


@njit(parallel=True, cache=True)
def raymarch(Q, flat, cam, tanh, W, H, hit, nbuf, thickD):
    """referencia: sphere tracing del campo COMPLETO, normal por diferencias centrales."""
    n = flat.shape[0]
    for y in prange(H):
        for x in range(W):
            u = ((x + 0.5) / W * 2.0 - 1.0) * tanh * W / H
            v = (1.0 - (y + 0.5) / H * 2.0) * tanh
            dx = cam[3] + u * cam[6] + v * cam[9]; dy = cam[4] + u * cam[7] + v * cam[10]
            dz = cam[5] + u * cam[8] + v * cam[11]
            l = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= l; dy /= l; dz /= l
            t = 0.0; hit[y, x] = 0
            for i in range(400):
                px = cam[0] + dx * t; py = cam[1] + dy * t; pz = cam[2] + dz * t
                f, a, b, c = field(Q, flat, 0, n, px, py, pz)
                if f < 0.0005:
                    hit[y, x] = 1
                    e = 0.002
                    fx1 = field(Q, flat, 0, n, px + e, py, pz)[0]; fx0 = field(Q, flat, 0, n, px - e, py, pz)[0]
                    fy1 = field(Q, flat, 0, n, px, py + e, pz)[0]; fy0 = field(Q, flat, 0, n, px, py - e, pz)[0]
                    fz1 = field(Q, flat, 0, n, px, py, pz + e)[0]; fz0 = field(Q, flat, 0, n, px, py, pz - e)[0]
                    gx = fx1 - fx0; gy = fy1 - fy0; gz = fz1 - fz0
                    gl = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-12
                    nbuf[y, x, 0] = gx / gl; nbuf[y, x, 1] = gy / gl; nbuf[y, x, 2] = gz / gl
                    nbuf[y, x, 3] = field(Q, flat, 0, n, px - gx / gl * thickD, py - gy / gl * thickD, pz - gz / gl * thickD)[0]
                    break
                t += f * 0.85
                if t > 60.0:
                    break


# ------------------------------------------------------------------ sombreado (unlit, todo ALU: va al PS tal cual)
# El color sigue al GROSOR (el campo en un punto hundido thickD, calculado en el VS e interpolado): lo grueso es violeta
# profundo, lo fino (cuellos, bulbos, puntas) lila-rosado claro, como si la luz lo atravesara. Encima, una luz suave de
# arriba a la izquierda y un borde de terciopelo palido. Nada brilla.
SH = dict(Thin=(0.47, 0.32, 0.70), Thick=(0.15, 0.11, 0.44), Rim=(0.66, 0.44, 0.78),
          L=(0.30, -0.55, 0.78), Wrap=0.35, LightLo=0.32, LightAmt=1.0, RimAmt=0.50, RimPow=1.8,
          ThickLo=0.25, ThickHi=-0.60, ThickGamma=1.0, ThickMax=0.85)


def shade(nrm, viewdir, th=None, sh=SH):
    n = nrm / (np.linalg.norm(nrm, axis=-1, keepdims=True) + 1e-12)
    L = np.array(sh['L']); L = L / np.linalg.norm(L)
    w = np.clip((n @ L + sh['Wrap']) / (1 + sh['Wrap']), 0, 1)[..., None]
    if th is None:
        t = np.full(w.shape, 0.6)
    else:
        t = np.clip((th - sh['ThickLo']) / (sh['ThickHi'] - sh['ThickLo']), 0, 1)[..., None]
        t = (t * t * (3 - 2 * t)) ** sh['ThickGamma'] * sh['ThickMax']
    base = np.array(sh['Thin']) * (1 - t) + np.array(sh['Thick']) * t
    base = base * (sh['LightLo'] + sh['LightAmt'] * w)
    ndv = np.abs(np.sum(n * viewdir, -1))[..., None]
    rim = (1 - ndv) ** sh['RimPow'] * sh['RimAmt']
    return base * (1 - rim) + np.array(sh['Rim']) * rim


def to_srgb(lin):
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - 0.055)


def view_dirs(cam, tanh, W, H):
    ys, xs = np.mgrid[0:H, 0:W]
    u = ((xs + 0.5) / W * 2 - 1) * tanh * W / H; v = (1 - (ys + 0.5) / H * 2) * tanh
    d = cam[3:6][None, None] + u[..., None] * cam[6:9] + v[..., None] * cam[9:12]
    return -d / np.linalg.norm(d, axis=-1, keepdims=True)


def render_mesh(V, N, A, cam, tanh, W, H, ss=2, bg=(0.0, 0.0, 0.0), TH=None):
    Ws, Hs = W * ss, H * ss
    NT = N if TH is None else np.concatenate([N, TH[:, None]], 1)
    zb = np.zeros((Hs, Ws)); nb = np.zeros((Hs, Ws, NT.shape[1])); pb = np.zeros((Hs, Ws, 3)); ib = np.zeros((Hs, Ws), np.int64)
    rasterize(V, NT, A['F'], A['tpiece'], cam, tanh, Ws, Hs, zb, nb, pb, ib)
    m = ib >= 0
    col = np.zeros((Hs, Ws, 3)); col[:] = bg
    vd = view_dirs(cam, tanh, Ws, Hs)
    col[m] = shade(nb[m][:, :3], vd[m], None if TH is None else nb[m][:, 3])
    img = col.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    return to_srgb(img), m, ib


def render_ref(Q, cam, tanh, W, H, ss=2, bg=(0.0, 0.0, 0.0), thickD=0.0):
    Ws, Hs = W * ss, H * ss
    hit = np.zeros((Hs, Ws), np.int64); nb = np.zeros((Hs, Ws, 4))
    raymarch(Q, np.arange(len(Q), dtype=np.int64), cam, tanh, Ws, Hs, hit, nb, thickD)
    m = hit > 0
    col = np.zeros((Hs, Ws, 3)); col[:] = bg
    vd = view_dirs(cam, tanh, Ws, Hs)
    col[m] = shade(nb[m][:, :3], vd[m], nb[m][:, 3] if thickD > 0 else None)
    img = col.reshape(H, ss, W, ss, 3).mean(axis=(1, 3))
    return to_srgb(img), m
