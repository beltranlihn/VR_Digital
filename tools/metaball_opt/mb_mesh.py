"""mb_mesh.py - prototipo del formato MALLA: una icoesfera por gota, deformada en el vertex shader.

Las tres funciones con prefijo MB_ son las que pasan a Unreal tal cual (Custom en World Position Offset y en el PS):
  MB_ProjectVertex(j, d)  VS: desliza el vertice desde P[j] por la direccion d hasta la isosuperficie F = 0.
                          1) trazado desde ADENTRO: s += -F (seguro: |grad F| <= 1, nunca cruza la superficie)
                          2) dos pasos de Newton con la derivada analitica dot(grad F, d)
                          3) (variante 'cell') si el punto ya no es de la gota j (otra gota esta mas cerca),
                             se recorta a la frontera de su celda por biseccion: ese tramo queda ADENTRO del cuerpo
                             (pared interior, la tapa el z-buffer) y la gota vecina dibuja su lado.
  MB_KeepFragment(j, p)   PS: solo en la variante 'own' (la propuesta literal): descarta el pixel si otra gota aporta mas.
  MB_Normal(p)            PS: normal analitica = grad F en el punto interpolado.
El rasterizador de abajo es solo el banco de pruebas (z-buffer, perspectiva correcta), no va a Unreal.
"""
import math
import numpy as np
from numba import njit
from mb_field import BlobField, BlobFieldGrad, CellGap, BlobOwner


# ------------------------------------------------------------------ icoesfera
def icosphere(level):
    t = (1.0 + 5 ** 0.5) / 2.0
    v = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t),
         (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7),
         (9, 8, 1)]
    verts = [np.array(p, float) / np.linalg.norm(p) for p in v]
    for _ in range(level):
        cache = {}
        nf = []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                m = verts[a] + verts[b]
                verts.append(m / np.linalg.norm(m))
                cache[key] = len(verts) - 1
            return cache[key]
        for a, b, c in f:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            nf += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        f = nf
    return np.array(verts), np.array(f, dtype=np.int64)


# ------------------------------------------------------------------ VS
@njit(cache=True)
def MB_ProjectVertex(j, dx, dy, dz, P, R, k, iso, nTrace, nNewton, cellClamp, cellDelta=0.0):
    """Devuelve s (distancia desde P[j]) donde F = iso. iso = eps del march (Rad*0.02) para calcar su silueta."""
    cx = P[j, 0]; cy = P[j, 1]; cz = P[j, 2]
    s = 0.0
    tol = 0.01 * R[j]
    for i in range(nTrace):
        f = BlobField(cx + dx * s, cy + dy * s, cz + dz * s, P, R, k) - iso
        if f > -tol:
            break
        s += -f
    for i in range(nNewton):
        f, gx, gy, gz = BlobFieldGrad(cx + dx * s, cy + dy * s, cz + dz * s, P, R, k)
        f = f - iso
        dd = gx * dx + gy * dy + gz * dz
        st = -f / max(dd, 0.1)
        st = min(max(st, -4.0 * tol), 4.0 * tol)   # paso acotado: en rayos rasantes Newton saltaba a la gota de al lado
        s = max(s + st, 0.0)
    if cellClamp:
        # cellDelta > 0: la malla PASA el borde de su celda cellDelta unidades (solapa con la vecina, que la tapa)
        if CellGap(cx + dx * s, cy + dy * s, cz + dz * s, P, R, j) > cellDelta:
            lo = 0.0; hi = s
            for i in range(10):
                m = 0.5 * (lo + hi)
                if CellGap(cx + dx * m, cy + dy * m, cz + dz * m, P, R, j) > cellDelta:
                    hi = m
                else:
                    lo = m
            s = lo
    return s


@njit(cache=True)
def build_vertices(dirs, P, R, k, iso, nTrace, nNewton, cellClamp, out, cellDelta=0.0):
    nv = dirs.shape[0]
    for j in range(P.shape[0]):
        for i in range(nv):
            s = MB_ProjectVertex(j, dirs[i, 0], dirs[i, 1], dirs[i, 2], P, R, k, iso, nTrace, nNewton, cellClamp, cellDelta)
            out[j * nv + i, 0] = P[j, 0] + dirs[i, 0] * s
            out[j * nv + i, 1] = P[j, 1] + dirs[i, 1] * s
            out[j * nv + i, 2] = P[j, 2] + dirs[i, 2] * s


@njit(cache=True)
def exact_root(j, dx, dy, dz, P, R, k, iso):
    """Referencia: primera raiz por muestreo fino + biseccion (lo que el VS intenta aproximar)."""
    cx = P[j, 0]; cy = P[j, 1]; cz = P[j, 2]
    ds = 0.02
    s = 0.0
    while s < 400.0:
        s2 = s + ds
        f = BlobField(cx + dx * s2, cy + dy * s2, cz + dz * s2, P, R, k) - iso
        if f > 0.0:
            lo = s; hi = s2
            for i in range(30):
                m = 0.5 * (lo + hi)
                if BlobField(cx + dx * m, cy + dy * m, cz + dz * m, P, R, k) - iso > 0.0:
                    hi = m
                else:
                    lo = m
            return 0.5 * (lo + hi)
        s = s2
    return s


# ------------------------------------------------------------------ PS
@njit(cache=True)
def MB_KeepFragment(j, px, py, pz, P, R, delta):
    bj, best, second = BlobOwner(px, py, pz, P, R)
    if bj == j:
        return True
    # ds_j propio
    dx = px - P[j, 0]; dy = py - P[j, 1]; dz = pz - P[j, 2]
    dj = math.sqrt(dx * dx + dy * dy + dz * dz) - R[j]
    return dj <= best + delta


@njit(cache=True)
def MB_Normal(px, py, pz, P, R, k):
    f, gx, gy, gz = BlobFieldGrad(px, py, pz, P, R, k)
    l = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9
    return gx / l, gy / l, gz / l


# ------------------------------------------------------------------ banco de pruebas: rasterizador
@njit(cache=True)
def rasterize(V, F, nvPerBlob, cam, tanh, W, H, P, R, k, ownDiscard, delta, zbuf, pbuf, idbuf, cull=0):
    ex, ey, ez = cam[0], cam[1], cam[2]
    aspect = W / H
    for y in range(H):
        for x in range(W):
            zbuf[y, x] = 1e30; idbuf[y, x] = -1
    nb = V.shape[0] // nvPerBlob
    for b in range(nb):
        for ti in range(F.shape[0]):
            sx = np.empty(3); sy = np.empty(3); sz = np.empty(3)
            ok = True
            for c in range(3):
                vi = b * nvPerBlob + F[ti, c]
                qx = V[vi, 0] - ex; qy = V[vi, 1] - ey; qz = V[vi, 2] - ez
                zf = qx * cam[3] + qy * cam[4] + qz * cam[5]
                if zf < 1.0:
                    ok = False
                xr = qx * cam[6] + qy * cam[7] + qz * cam[8]
                yu = qx * cam[9] + qy * cam[10] + qz * cam[11]
                sx[c] = (xr / zf / (tanh * aspect) + 1.0) * 0.5 * W - 0.5
                sy[c] = (1.0 - yu / zf / tanh) * 0.5 * H - 0.5
                sz[c] = zf
            if not ok:
                continue
            area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
            if abs(area) < 1e-12:
                continue
            if cull != 0 and area * cull < 0.0:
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
                    iz = w0 / sz[0] + w1 / sz[1] + w2 / sz[2]
                    z = 1.0 / iz
                    if z >= zbuf[yy, xx]:
                        continue
                    a0 = w0 / sz[0] * z; a1 = w1 / sz[1] * z; a2 = w2 / sz[2] * z
                    i0 = b * nvPerBlob + F[ti, 0]; i1 = b * nvPerBlob + F[ti, 1]; i2 = b * nvPerBlob + F[ti, 2]
                    px = a0 * V[i0, 0] + a1 * V[i1, 0] + a2 * V[i2, 0]
                    py = a0 * V[i0, 1] + a1 * V[i1, 1] + a2 * V[i2, 1]
                    pz = a0 * V[i0, 2] + a1 * V[i1, 2] + a2 * V[i2, 2]
                    if ownDiscard:
                        if not MB_KeepFragment(b, px, py, pz, P, R, delta):
                            continue
                    zbuf[yy, xx] = z
                    pbuf[yy, xx, 0] = px; pbuf[yy, xx, 1] = py; pbuf[yy, xx, 2] = pz
                    idbuf[yy, xx] = b


@njit(cache=True)
def normals_from_pbuf(pbuf, idbuf, P, R, k, nbuf, fbuf):
    H, W = idbuf.shape
    for y in range(H):
        for x in range(W):
            if idbuf[y, x] >= 0:
                px = pbuf[y, x, 0]; py = pbuf[y, x, 1]; pz = pbuf[y, x, 2]
                f, gx, gy, gz = BlobFieldGrad(px, py, pz, P, R, k)
                l = math.sqrt(gx * gx + gy * gy + gz * gz) + 1e-9
                nbuf[y, x, 0] = gx / l; nbuf[y, x, 1] = gy / l; nbuf[y, x, 2] = gz / l
                fbuf[y, x] = f


_ICO = {}


def ico(level):
    if level not in _ICO:
        _ICO[level] = icosphere(level)
    return _ICO[level]


def render_mesh(P, R, k, cam, tanh, W, H, level=5, variant='cell', nTrace=24, nNewton=2, delta=0.0, iso=0.0):
    dirs, F = ico(level)
    V = np.zeros((P.shape[0] * dirs.shape[0], 3))
    build_vertices(dirs, P, R, k, iso, nTrace, nNewton, variant == 'cell', V)
    zb = np.zeros((H, W)); pb = np.zeros((H, W, 3)); ib = np.zeros((H, W), dtype=np.int64)
    rasterize(V, F, dirs.shape[0], cam, tanh, W, H, P, R, k, variant == 'own', delta, zb, pb, ib)
    nb = np.zeros((H, W, 3)); fb = np.zeros((H, W))
    normals_from_pbuf(pb, ib, P, R, k, nb, fb)
    return ib >= 0, nb, ib, fb, zb
